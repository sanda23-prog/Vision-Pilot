# Vision Pilot

**Control your laptop with your hands. No mouse, no touchpad, no extra hardware, just your webcam.**

Vision Pilot is a computer-vision desktop app that turns an ordinary laptop webcam into a smart input device. It tracks your hands in real time so you can move the cursor, click and scroll with gestures, and it also watches the scene around you: it detects objects, spots sudden movement, recognises faces, and gives you live feedback when a gesture isn't being read correctly.

> 🎥 **Demo:** [Add a GIF or link to your demo video here]

---

## Table of Contents
1. [Why Vision Pilot?](#why-vision-pilot)
2. [Features](#features)
3. [How It Works](#how-it-works)
4. [Tech Stack](#tech-stack)
5. [System Requirements](#system-requirements)
6. [Installation](#installation)
7. [Running the App](#running-the-app)
8. [Gesture Guide](#gesture-guide)
9. [Project Structure](#project-structure)
10. [Configuration](#configuration)
11. [Troubleshooting](#troubleshooting)
12. [Privacy](#privacy)
13. [Use Cases](#use-cases)
14. [Roadmap](#roadmap)
15. [Contributing](#contributing)
16. [License](#license)
17. [Author](#author)

---

## Why Vision Pilot?

Most people interact with their computer through a keyboard and mouse. That works, until it doesn't: when your hands are dirty, when you're presenting across a room, when a physical disability makes a mouse hard to use, or when you simply want a more natural way to interact.

Vision Pilot explores **touchless human-computer interaction** using nothing but the camera already built into your laptop. It's a practical demo of real-time computer vision: reading video frames, finding hands and faces, interpreting movement, and turning all of that into actions on the screen.

---

## Features

### 🖐️ Hand Gesture Control
- Move the mouse cursor by moving your hand
- Left-click, right-click and double-click with finger gestures
- Scroll pages up and down
- Smoothing so the cursor doesn't jitter

### 💬 Live Feedback
- On-screen overlay shows what the app "sees" (hand landmarks, detected gestures)
- Tells you when something is wrong, e.g. hand out of frame, too far from the camera, poor lighting, or a gesture that wasn't recognised

### 📦 Object Detection
- Identifies everyday objects in the camera view (phone, cup, book, etc.) and labels them on screen

### ⚡ Sudden Movement Detection
- Compares frames to spot quick or unexpected motion in the scene and flags it

### 🙂 Face Detection & Recognition
- Detects faces in the frame
- Can tell the owner's face apart from other people's faces

### 💻 Runs Locally
- Everything is processed on your own machine. No cloud, no account, no internet needed after setup.

---

## How It Works

Vision Pilot runs a continuous loop, many times per second:

```
 Webcam frame
      │
      ▼
 ┌──────────────┐
 │  Capture     │  OpenCV grabs a frame from the webcam
 └──────┬───────┘
        ▼
 ┌──────────────┐
 │  Detect      │  MediaPipe finds hand landmarks (21 points per hand)
 │              │  and faces; the object model labels items in view
 └──────┬───────┘
        ▼
 ┌──────────────┐
 │  Interpret   │  Finger positions and distances are turned into
 │              │  gestures (pinch = click, two fingers = scroll...)
 └──────┬───────┘
        ▼
 ┌──────────────┐
 │  Act         │  PyAutoGUI moves the mouse, clicks or scrolls
 └──────┬───────┘
        ▼
 ┌──────────────┐
 │  Feedback    │  Overlay is drawn on the video window so you can
 │              │  see what was detected and what went wrong
 └──────────────┘
```

**Hand tracking:** MediaPipe returns 21 landmark points for each hand (fingertips, knuckles, wrist). Vision Pilot checks which fingers are raised and how far apart certain fingertips are. For example, when the thumb tip and index fingertip come close together, that's read as a "pinch", which triggers a click.

**Cursor mapping:** The position of your index fingertip inside the camera frame is mapped to your screen resolution, then smoothed over several frames so the cursor glides instead of shaking.

**Movement detection:** Consecutive frames are compared. A large change in pixels over a short time is flagged as sudden movement.

**Face recognition:** Faces are detected in each frame and compared against a stored reference of the owner's face to decide "me" vs "someone else".

---

## Tech Stack

| Tool | What it's used for |
|---|---|
| **Python 3.11** | Main language |
| **OpenCV** | Webcam capture, image processing, drawing the overlay |
| **MediaPipe** | Hand landmark and face detection |
| **PyAutoGUI** | Controlling the mouse and keyboard |
| **NumPy** | Fast maths on coordinates and image data |
| [Object detection model, e.g. YOLO] | Labelling objects in the frame |

---

## System Requirements

- **OS:** Windows 10 / 11 [update if other platforms are supported]
- **Webcam:** Any built-in or USB webcam
- **RAM:** 4 GB minimum, 8 GB recommended
- **Disk space:** ~1 GB for Python and libraries
- **Lighting:** A reasonably well-lit room makes tracking much more accurate

---

## Installation

### Option 1: One-click setup (recommended)

1. Download or clone this repository:
   ```bash
   git clone https://github.com/[your-username]/vision-pilot.git
   cd vision-pilot
   ```
2. Run the setup script:
   ```bash
   [setup command, e.g. setup.bat]
   ```
3. **Leave it running for 10–20 minutes.** The installer goes through four steps:

   | Step | What happens |
   |---|---|
   | 1/4 | Installs Python 3.11 for your user account (no admin rights needed) |
   | 2/4 | [e.g. Creates a virtual environment] |
   | 3/4 | [e.g. Installs the libraries: OpenCV, MediaPipe, PyAutoGUI...] |
   | 4/4 | [e.g. Verifies the install and creates a launcher] |

   Progress is written to **`setup_log.txt`**. If the setup seems stuck, open that file to see the last thing it did.

### Option 2: Manual setup

If you already have Python 3.11 installed:

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
```

---

## Running the App

```bash
python main.py
```

A window opens showing your webcam feed with the tracking overlay. Raise your hand in front of the camera and start using the gestures below.

**To quit:** press `Q` with the video window selected. [update if different]

---

## Gesture Guide

| Gesture | Action |
|---|---|
| ☝️ Index finger up | Move the cursor |
| 🤏 Thumb + index pinch | Left click |
| [gesture] | Right click |
| [gesture] | Double click |
| ✌️ Index + middle finger up, move up/down | Scroll |
| ✊ Closed fist | Pause control |

> **Tip:** Keep your hand roughly 40–70 cm from the camera, with your palm facing it, for the best tracking.

---

## Project Structure

```
vision-pilot/
├── main.py               # Entry point, runs the main loop
├── [hand_tracker.py]     # Hand landmark detection
├── [gestures.py]         # Turns landmarks into gestures
├── [controller.py]       # Mouse / keyboard actions
├── [object_detector.py]  # Object detection
├── [motion_detector.py]  # Sudden movement detection
├── [face_recognizer.py]  # Face detection and recognition
├── requirements.txt      # Python dependencies
├── setup.[bat]           # One-click installer
└── README.md
```
*(Update this to match your actual files.)*

---

## Configuration

Settings you can tweak [update with your actual config file or variables]:

| Setting | What it does | Default |
|---|---|---|
| `SMOOTHING` | Higher = smoother but slower cursor | [value] |
| `CLICK_DISTANCE` | How close fingers must be to count as a pinch | [value] |
| `CAMERA_INDEX` | Which webcam to use (0 = built-in) | 0 |
| `DETECTION_CONFIDENCE` | How sure the model must be before acting | [value] |

---

## Troubleshooting

| Problem | Fix |
|---|---|
| Setup is stuck | Open `setup_log.txt` and check the last line |
| Webcam window is black | Close other apps using the camera (Zoom, Teams, browser tabs) or try `CAMERA_INDEX = 1` |
| Cursor is shaky | Increase `SMOOTHING` and improve the lighting |
| Clicks fire by accident | Lower `CLICK_DISTANCE` |
| Hand not detected | Move into better light, keep your palm facing the camera, stay within frame |
| `ModuleNotFoundError` | Make sure the virtual environment is activated, then run `pip install -r requirements.txt` |

---

## Privacy

- All video is processed **locally** on your computer.
- Nothing is uploaded, recorded or sent anywhere.
- Face data used for recognition stays on your machine. [update if you store it somewhere specific]

---

## Use Cases

- **Accessibility:** an alternative input for people who struggle to use a mouse
- **Presentations:** control slides from across the room
- **Hygienic environments:** touchless control in kitchens, labs or hospitals
- **Public kiosks:** interaction without touching shared screens
- **Learning:** a hands-on example of real-time computer vision

---

## Roadmap

- [ ] Custom gesture recording (teach the app your own gestures)
- [ ] Keyboard shortcuts via gestures (e.g. swipe to switch apps)
- [ ] Settings screen instead of editing config values
- [ ] macOS and Linux support
- [ ] Voice + gesture combined control

---

## Contributing

Ideas and improvements are welcome.

1. Fork the repo
2. Create a branch: `git checkout -b feature/my-idea`
3. Commit your changes: `git commit -m "Add my idea"`
4. Push: `git push origin feature/my-idea`
5. Open a Pull Request

---

## License

[MIT License, or your choice] See `LICENSE` for details.

---

## Author

**Lusanda**
Software Engineering student.
📍 Durban, South Africa

- LinkedIn: [your LinkedIn link]
- GitHub: [your GitHub link]

If you found this project interesting, give it a ⭐ on GitHub!
