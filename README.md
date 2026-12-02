# Vision Pilot

Control your laptop and let it understand the world through your webcam, using only Python.

## Features
- **Hand-gesture control**: move the cursor, click and scroll with your hand
- **Live coaching**: tells you when your hand is too far, too close, leaving the frame, or the room is too dark
- **Object detection**: YOLOv8 labels everyday objects in real time
- **Face recognition**: enrol yourself and others; strangers show as *Unknown*
- **Sudden-movement alerts**: flashes a red warning on fast motion

## Gestures
| Gesture | Action |
|---|---|
| Index finger up | Move cursor |
| Pinch thumb + index | Left click |
| Index + middle up, move up/down | Scroll |
| Open palm | Pause control |
| Fist | Resume control |

## Install
**Windows:** double-click `install.bat`, then `run.bat`
**macOS/Linux:** `bash install.sh`, then `source .venv/bin/activate && python main.py`

Needs Python 3.9 to 3.12 and a webcam.

## Usage
```bash
python main.py                  # run everything
python main.py --no-objects     # faster on low-end laptops
python main.py --enroll Lusanda # teach it your face (repeat for others)
python main.py --train          # retrain from faces/
```
In-app keys: `g` gestures, `o` objects, `f` faces, `m` motion, `q` quit.

## Project structure
```
main.py               entry point / CLI
visionpilot/
  app.py              main loop + HUD
  gestures.py         hand tracking, mouse control, coaching
  objects.py          YOLOv8 detection
  faces.py            face enrol / train / recognise
  motion.py           sudden-movement detection
  config.py           all tunable settings
```

## Tech
OpenCV · MediaPipe · Ultralytics YOLOv8 · PyAutoGUI

## Author
Lusanda: software engineering student, Durban
