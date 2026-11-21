# VisionPilot

Control your laptop with hand gestures and get coached through your webcam.

**Features**
- Hand-gesture mouse control: move, click, drag, scroll, volume, pause
- Posture coach that tells you out loud when you slouch, lean in too close or need a break
- Object detection (YOLO), including a "phone detected, stay focused" alert
- Sudden-movement detection, logged with timestamps
- Face recognition with roles: only the owner can control the laptop, guests are recognised, unknown faces trigger an alert

**Tech:** Python, OpenCV, MediaPipe, Ultralytics YOLO, OpenCV YuNet/SFace, pyttsx3

## Setup (Windows)
1. Unzip the folder, then open it in VS Code (File > Open Folder).
2. Double-click `setup.bat`, or in VS Code: Terminal > Run Task > Setup VisionPilot.
3. Press **F5** in VS Code, or double-click `run.bat`.

## Gestures
| Gesture | Action |
|---|---|
| Index finger up | Move cursor |
| Quick pinch (thumb + index) | Click |
| Hold pinch | Drag |
| Index + middle up, move hand | Scroll |
| Index + middle + ring up | Volume (hand high = up, low = down) |
| Open palm held 1 second | Pause / resume |

## Keys (click the video window first)
`Q` quit · `G` gestures · `P` posture · `O` objects · `M` motion · `F` faces · `V` voice · `C` recalibrate posture · `R` register a face

## Project structure
```
main.py            main loop
config.py          all settings
modules/           hands, gestures, posture, motion, objects, faces
utils/             voice, overlay, logger, downloader
```
