# Gesture Studio

A Streamlit app by Aldrin Jaison that counts raised fingers and recognises ten hand poses. It combines the finger counter from demo.ipynb with the rules from 10_gestures.ipynb.

## Run on Windows

Install Python 3.11 with the Python launcher. Extract the ZIP and double-click Start-Windows.bat. The first run downloads dependencies into a local virtual environment. Keep the terminal open while using the app.

Alternatively, open PowerShell in the project folder and run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_local.py
```

On macOS or Linux use Python 3.11 or 3.12, create a virtual environment with python3 -m venv .venv and use .venv/bin/python for the installation and launch commands.

## Try it

- Playground simulates the rules. Start with Victory, then lower the middle finger to see Pointing.
- Live webcam uses OpenCV on the local computer. Select Start camera and hold one hand upright. Stop the camera before changing settings. If unavailable, close other camera apps or try camera index 1.
- Take photo captures a single browser camera frame.
- Upload accepts PNG and JPEG. Toggle landmarks and save the displayed image.

## How detection works

MediaPipe Hands locates 21 points on one hand. The thumb rule compares horizontal positions and the other fingers use fingertip height relative to the middle joint. The resulting five bits map to Thumbs up, Victory, Call me, Finger gun, Rock on, I love you, Fist, Pointing, Hi / Stop or Pinky promise. Other combinations return Unknown and still show a count.

Use good lighting with the palm facing the lens. Rotated hands, overlapping fingers and partially visible wrists can cause errors. The app uses rules for labels and does not infer thumb direction or interpret sign language.

## Development and hosting

Run `python -m unittest` in the environment to test synthetic finger positions in both orientations.

For GitHub, upload the extracted project contents including the hidden .streamlit folder and .gitignore. Exclude .venv and any personal photos. For Streamlit Community Cloud select app.py at the repository root and Python 3.11 or 3.12. Use the included packages.txt for Linux dependencies. Hosted deployment has not been verified.

The local launcher binds to loopback and enables live capture. Keep GESTURE_LOCAL unset on a server. Browser snapshots and uploads are sent to the running Streamlit server for processing. The app does not intentionally write them to disk. Use only images you have permission to process.
