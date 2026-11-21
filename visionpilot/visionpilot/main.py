"""VisionPilot - control your laptop and get coached through your webcam.

Keys (click the video window first):
  Q quit | G gestures | P posture | O objects | M motion | F faces
  V voice | C recalibrate posture | R register a face
"""
import os
import platform
import time

import cv2

import config
from modules.faces import FaceManager
from modules.gestures import GestureController
from modules.hands import HandTracker
from modules.motion import MotionDetector
from modules.objects import ObjectDetector
from modules.posture import PoseTracker, PostureCoach
from utils.logger import log_event
from utils.overlay import draw_alerts, draw_hud
from utils.voice import Voice

WINDOW = "VisionPilot"


def open_camera():
    if platform.system() == "Windows":
        cap = cv2.VideoCapture(config.CAMERA_INDEX, cv2.CAP_DSHOW)
    else:
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)
    if not cap.isOpened():
        raise SystemExit("Could not open the webcam. Close other apps using it "
                         "or change CAMERA_INDEX in config.py.")
    return cap


def register_face(cap, faces):
    print("\n=== Register a face ===")
    name = input("Name (e.g. Lusanda): ").strip()
    if not name:
        print("Cancelled.")
        return
    role = input("Role - owner or guest? [owner]: ").strip().lower() or "owner"
    if role not in ("owner", "guest"):
        role = "guest"
    print("Look at the camera... capturing 10 samples.")
    frames = []
    for _ in range(10):
        ok, frame = cap.read()
        if ok:
            frames.append(cv2.flip(frame, 1))
        time.sleep(0.1)
    count = faces.register(name, role, frames)
    if count:
        print(f"Saved {count} samples for {name} ({role}).\n")
        log_event(f"Registered face: {name} ({role})")
    else:
        print("No face found - try again with better lighting.\n")


def main():
    os.makedirs("logs", exist_ok=True)
    print("Starting VisionPilot... (first run downloads AI models, give it a minute)")

    voice = Voice(config.VOICE_ENABLED)
    cap = open_camera()

    hands = HandTracker()
    gestures = GestureController()
    pose = PoseTracker()
    coach = PostureCoach()
    motion = MotionDetector()
    objects = ObjectDetector()
    faces = FaceManager()

    on = {
        "gestures": config.START_GESTURES,
        "posture": config.START_POSTURE,
        "objects": config.START_OBJECTS,
        "motion": config.START_MOTION,
        "faces": config.START_FACES,
    }

    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    prev_t = time.time()
    fps = 0.0
    voice.say("Vision Pilot online", key="start")
    log_event("Session started")

    while True:
        ok, frame = cap.read()
        if not ok:
            print("Camera frame failed - retrying...")
            time.sleep(0.1)
            continue
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        now = time.time()
        alerts = []

        # ---- Faces ----
        owner_present = True
        face_text = "off"
        if on["faces"]:
            results = faces.update(frame)
            faces.draw(frame, results)
            owner_present = faces.owner_present(results)
            face_text = faces.summary(results)
            if faces.unknown_present(results):
                alerts.append("Unknown person")
                if voice.say("Unknown person detected", key="unknown",
                             cooldown=config.UNKNOWN_ALERT_COOLDOWN):
                    log_event("Unknown person detected")

        # ---- Gestures ----
        gesture_text = "off"
        if on["gestures"]:
            lm = hands.process(rgb)
            if lm is not None:
                hands.draw(frame, lm)
                if (on["faces"] and config.REQUIRE_OWNER_FOR_CONTROL
                        and not owner_present):
                    gestures.idle()
                    gesture_text = "LOCKED - owner not seen"
                else:
                    gesture_text = gestures.update(lm, w, h)
            else:
                gesture_text = gestures.idle()

        # ---- Pose (shared by posture + motion) ----
        pose_lm = None
        if on["posture"] or on["motion"]:
            pose_lm = pose.process(rgb)

        posture_text = "off"
        if on["posture"]:
            for key, msg in coach.update(pose_lm, now):
                alerts.append(msg)
                if voice.say(msg, key=key, cooldown=config.COACH_COOLDOWN):
                    log_event(f"Posture: {msg}")
            posture_text = coach.status

        # ---- Sudden movement ----
        if on["motion"]:
            sudden, reason = motion.update(frame, pose_lm, now)
            if motion.alert_active(now):
                alerts.append("SUDDEN MOVEMENT")
            if sudden:
                voice.say("Whoa, sudden movement", key="motion",
                          cooldown=config.MOTION_ALERT_COOLDOWN)
                log_event(f"Sudden movement ({reason})")

        # ---- Objects ----
        if on["objects"]:
            dets = objects.update(frame)
            objects.draw(frame, dets)
            if config.PHONE_ALERT and any(d[0] == "cell phone" for d in dets):
                alerts.append("Phone detected")
                if voice.say("Phone detected. Stay focused.", key="phone",
                             cooldown=30):
                    log_event("Phone detected")

        # ---- HUD ----
        dt = now - prev_t
        prev_t = now
        if dt > 0:
            fps = 0.9 * fps + 0.1 * (1.0 / dt)
        draw_hud(frame, fps, on, voice.enabled, gesture_text, posture_text,
                 face_text, faces.has_owners())
        draw_alerts(frame, alerts)
        cv2.imshow(WINDOW, frame)

        # ---- Keys ----
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break
        toggles = {ord("g"): "gestures", ord("p"): "posture",
                   ord("o"): "objects", ord("m"): "motion", ord("f"): "faces"}
        if key in toggles:
            name = toggles[key]
            on[name] = not on[name]
            if name == "gestures" and not on[name]:
                gestures.idle()
            print(f"{name}: {'ON' if on[name] else 'OFF'}")
        elif key == ord("v"):
            voice.enabled = not voice.enabled
        elif key == ord("c"):
            coach.recalibrate()
        elif key == ord("r"):
            gestures.idle()
            register_face(cap, faces)

    gestures.idle()
    log_event("Session ended")
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
