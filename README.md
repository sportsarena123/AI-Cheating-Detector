# AI Cheating Detector

A Python webcam prototype that tracks one face and estimates head direction to display:
- `STATUS: NORMAL` when the face is generally facing the camera
- Yellow warnings for looking left/right or head down
- A red alert when the movement remains beyond the configured threshold
- A warning when no face is detected

**Important:** This is a demonstration of face tracking and head-pose estimation. Looking away is not proof of cheating. Camera angle, lighting, glasses, and individual differences can affect results. Do not use it to make disciplinary decisions.

## 1. Requirements
- Windows 10/11
- Python 3.10 or 3.11 (recommended)
- VS Code
- A working webcam

## 2. Setup in VS Code
Open this folder in VS Code. Open Terminal → New Terminal and run:

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this once in the terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 3. Run
```powershell
python main.py
```
Allow camera access if Windows asks. Press **Q** while the camera window is active to close it.

## 4. Adjust sensitivity
Open `main.py` and change:
- `YAW_WARNING = 22` — lower means more sensitive left/right detection.
- `PITCH_DOWN_WARNING = 18` — lower means more sensitive head-down detection.
- `ALERT_SECONDS = 1.0` — how long the movement must persist before a red alert.

## Troubleshooting
- **Camera unavailable:** close Zoom/Teams/Camera app and try again; change `CAMERA_INDEX = 0` to `1`.
- **No module named mediapipe:** activate `.venv` and run `pip install -r requirements.txt`.
- **PowerShell activation blocked:** use the command shown in Setup.
- **Install errors:** confirm Python 3.10/3.11 is installed, then recreate the virtual environment.

The first launch may take a little longer while MediaPipe initializes.
