import cv2
import mediapipe as mp
import numpy as np
import time
from datetime import datetime

# AI CHEATING DETECTOR - webcam head-pose demo
# This is a visual attention-monitoring prototype, not proof of cheating.

CAMERA_INDEX = 0
YAW_WARNING = 22       # degrees left/right
PITCH_DOWN_WARNING = 18
ALERT_SECONDS = 1.0    # movement must persist this long to trigger alert

mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5
)

# FaceMesh landmark IDs used for approximate head-pose estimation
LANDMARK_IDS = [1, 152, 33, 263, 61, 291]
MODEL_POINTS = np.array([
    (0.0, 0.0, 0.0),          # nose
    (0.0, -63.6, -12.5),      # chin
    (-43.3, 32.7, -26.0),     # left eye outer
    (43.3, 32.7, -26.0),      # right eye outer
    (-28.9, -28.9, -24.1),    # left mouth
    (28.9, -28.9, -24.1),     # right mouth
], dtype=np.float64)

def estimate_head_pose(landmarks, width, height):
    image_points = np.array([
        (landmarks[i].x * width, landmarks[i].y * height)
        for i in LANDMARK_IDS
    ], dtype=np.float64)

    focal_length = width
    camera_matrix = np.array([
        [focal_length, 0, width / 2],
        [0, focal_length, height / 2],
        [0, 0, 1]
    ], dtype=np.float64)
    distortion = np.zeros((4, 1))

    ok, rotation_vector, _ = cv2.solvePnP(
        MODEL_POINTS, image_points, camera_matrix, distortion,
        flags=cv2.SOLVEPNP_ITERATIVE
    )
    if not ok:
        return 0.0, 0.0

    rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
    angles = cv2.RQDecomp3x3(rotation_matrix)[0]
    pitch, yaw, roll = angles
    return float(yaw), float(pitch)

def draw_text(img, text, pos, scale=0.65, color=(230, 235, 240), thickness=2):
    cv2.putText(img, text, pos, cv2.FONT_HERSHEY_SIMPLEX,
                scale, color, thickness, cv2.LINE_AA)

cap = cv2.VideoCapture(CAMERA_INDEX)
if not cap.isOpened():
    raise SystemExit("Camera could not be opened. Check camera permission or CAMERA_INDEX.")

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

suspicious_since = None
last_status = "INITIALIZING"
fps_time = time.time()
fps = 0

print("AI Cheating Detector started. Press Q to quit.")

while True:
    ok, frame = cap.read()
    if not ok:
        print("Could not read from webcam.")
        break

    frame = cv2.flip(frame, 1)
    h, w = frame.shape[:2]
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = face_mesh.process(rgb)

    status = "STATUS: NORMAL"
    detail = "FACE CENTERED"
    color = (70, 220, 110)
    face_count = 0

    if result.multi_face_landmarks:
        face_count = len(result.multi_face_landmarks)
        face = result.multi_face_landmarks[0]
        yaw, pitch = estimate_head_pose(face.landmark, w, h)

        xs = [p.x * w for p in face.landmark]
        ys = [p.y * h for p in face.landmark]
        x1, y1 = max(0, int(min(xs))), max(0, int(min(ys)))
        x2, y2 = min(w, int(max(xs))), min(h, int(max(ys)))

        # Approximate head direction. Thresholds can be adjusted for each camera.
        direction = None
        if yaw > YAW_WARNING:
            direction = "LOOKING LEFT"
        elif yaw < -YAW_WARNING:
            direction = "LOOKING RIGHT"
        elif pitch > PITCH_DOWN_WARNING:
            direction = "HEAD DOWN"

        if direction:
            if suspicious_since is None:
                suspicious_since = time.time()
            elapsed = time.time() - suspicious_since
            if elapsed >= ALERT_SECONDS:
                status = f"CHEATING ALERT: {direction}"
                detail = f"SUSPICIOUS MOVEMENT | {elapsed:.1f}s"
                color = (40, 40, 245)
            else:
                status = f"WARNING: {direction}"
                detail = "MONITORING MOVEMENT"
                color = (0, 190, 255)
        else:
            suspicious_since = None

        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        # Corner accents
        corner = 22
        for x, y, sx, sy in [(x1,y1,1,1),(x2,y1,-1,1),(x1,y2,1,-1),(x2,y2,-1,-1)]:
            cv2.line(frame, (x,y), (x+sx*corner,y), color, 4)
            cv2.line(frame, (x,y), (x,y+sy*corner), color, 4)

        draw_text(frame, f"YAW: {yaw:.1f}  PITCH: {pitch:.1f}", (x1, max(25, y1-12)), 0.5, color, 1)
    else:
        suspicious_since = None
        status = "WARNING: NO FACE DETECTED"
        detail = "PLEASE FACE THE CAMERA"
        color = (0, 190, 255)

    # HUD panels
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (w, 58), (12, 18, 28), -1)
    cv2.rectangle(overlay, (0, h-100), (w, h), (12, 18, 28), -1)
    cv2.addWeighted(overlay, 0.78, frame, 0.22, 0, frame)

    draw_text(frame, "AI CHEATING DETECTOR", (22, 38), 0.85, (235, 245, 255), 2)
    draw_text(frame, f"FACES: {face_count}", (w-220, 36), 0.58, (170, 210, 230), 1)

    draw_text(frame, status, (24, h-58), 0.85, color, 2)
    draw_text(frame, detail, (24, h-25), 0.48, (210, 215, 225), 1)

    now = time.time()
    fps = 1 / max(now - fps_time, 1e-6)
    fps_time = now
    draw_text(frame, f"FPS {fps:.0f}", (w-125, h-28), 0.5, (170, 210, 230), 1)

    # Right-side activity meter
    meter_x = w - 34
    cv2.rectangle(frame, (meter_x, 85), (meter_x+12, h-125), (65, 70, 80), 1)
    fill_height = int((h-210) * min(1.0, abs(yaw)/55 if face_count else 0))
    cv2.rectangle(frame, (meter_x+2, h-127-fill_height), (meter_x+10, h-127), color, -1)

    cv2.imshow("AI CHEATING DETECTOR | Press Q to quit", frame)
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        break

cap.release()
face_mesh.close()
cv2.destroyAllWindows()
