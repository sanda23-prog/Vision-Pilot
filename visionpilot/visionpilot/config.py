"""VisionPilot settings - tweak these to tune how the app behaves."""

# ---------- Camera ----------
CAMERA_INDEX = 0          # 0 = built-in webcam. Try 1 if you have an external one.
FRAME_WIDTH = 960
FRAME_HEIGHT = 540

# ---------- Features ON/OFF at startup (toggle live with keys) ----------
START_GESTURES = True     # G
START_POSTURE = True      # P
START_OBJECTS = False     # O  (heaviest feature - off by default)
START_MOTION = True       # M
START_FACES = True        # F

# ---------- Voice ----------
VOICE_ENABLED = True      # V toggles live

# ---------- Gesture control ----------
CAMERA_MARGIN = 120       # px border of the camera frame mapped to screen edges
SMOOTHING = 5             # higher = smoother but slower cursor
PINCH_RATIO = 0.28        # thumb-index distance / hand size that counts as a pinch
DRAG_HOLD_SECONDS = 0.6   # hold a pinch this long to start dragging
PALM_HOLD_SECONDS = 1.0   # hold open palm this long to pause/resume control
SCROLL_SPEED = 3000       # Windows scroll units per normalised movement
SCROLL_DEADZONE = 0.005
VOLUME_STEP_SECONDS = 0.15

# ---------- Posture coach ----------
CALIBRATION_FRAMES = 45   # frames of "good posture" captured at start (press C to redo)
SLOUCH_RATIO = 0.80       # neck height below 80% of calibrated = slouching
TOO_CLOSE_RATIO = 1.30    # shoulders 30% wider than calibrated = too close
TILT_LIMIT = 0.15         # shoulder tilt limit
ISSUE_HOLD_SECONDS = 3.0  # problem must last this long before you're told
BREAK_MINUTES = 45        # remind you to take a break
AWAY_RESET_SECONDS = 60   # away this long = sitting timer resets
COACH_COOLDOWN = 20       # seconds between repeating the same tip

# ---------- Object detection ----------
YOLO_MODEL = "yolo11n.pt" # downloads automatically on first use (~6 MB)
OBJECT_EVERY_N_FRAMES = 3
OBJECT_CONFIDENCE = 0.5
PHONE_ALERT = True        # "Phone detected - stay focused"

# ---------- Sudden movement ----------
MOTION_DIFF_THRESHOLD = 0.22   # fraction of the image that changed in one frame
MOTION_SPEED_THRESHOLD = 2.2   # body-point speed (frame widths per second)
MOTION_ALERT_COOLDOWN = 4

# ---------- Faces ----------
FACE_EVERY_N_FRAMES = 5
FACE_DETECT_CONF = 0.8
FACE_MATCH_THRESHOLD = 0.40    # cosine similarity; higher = stricter
REQUIRE_OWNER_FOR_CONTROL = True  # only an "owner" face can use gestures
UNKNOWN_ALERT_COOLDOWN = 20
