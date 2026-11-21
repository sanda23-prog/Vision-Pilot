"""Detects sudden movements using frame differences and body-point speed."""
import math

import cv2

import config

POINTS = [0, 15, 16]  # nose, left wrist, right wrist


class MotionDetector:
    def __init__(self):
        self.prev_gray = None
        self.prev_points = None
        self.prev_t = None
        self.alert_until = 0.0
        self.last_alert = 0.0
        self.warmup = 15

    def alert_active(self, now):
        return now < self.alert_until

    def update(self, frame, pose_lm, now):
        """Returns (sudden: bool, reason: str)."""
        small = cv2.resize(frame, (160, 90))
        gray = cv2.GaussianBlur(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), (7, 7), 0)

        diff_ratio = 0.0
        if self.prev_gray is not None:
            diff = cv2.absdiff(gray, self.prev_gray)
            _, th = cv2.threshold(diff, 25, 255, cv2.THRESH_BINARY)
            diff_ratio = cv2.countNonZero(th) / th.size
        self.prev_gray = gray

        speed = 0.0
        points = None
        if pose_lm is not None:
            L = pose_lm.landmark
            points = [(L[i].x, L[i].y, L[i].visibility) for i in POINTS]
            if self.prev_points and self.prev_t:
                dt = max(now - self.prev_t, 1e-3)
                for (x, y, v), (px, py, pv) in zip(points, self.prev_points):
                    if v > 0.5 and pv > 0.5:
                        speed = max(speed, math.hypot(x - px, y - py) / dt)
        self.prev_points = points
        self.prev_t = now

        if self.warmup > 0:  # let the camera settle
            self.warmup -= 1
            return False, ""

        reason = ""
        if diff_ratio > config.MOTION_DIFF_THRESHOLD:
            reason = f"frame change {diff_ratio:.0%}"
        elif speed > config.MOTION_SPEED_THRESHOLD:
            reason = f"body speed {speed:.1f}"

        if reason and now - self.last_alert > config.MOTION_ALERT_COOLDOWN:
            self.last_alert = now
            self.alert_until = now + 1.5
            return True, reason
        return False, ""
