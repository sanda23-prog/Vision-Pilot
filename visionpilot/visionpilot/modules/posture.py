"""Body pose tracking + a posture coach that tells you what you're doing wrong."""
import math

import mediapipe as mp

import config


class PoseTracker:
    def __init__(self):
        self.pose = mp.solutions.pose.Pose(
            model_complexity=0,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5,
        )

    def process(self, rgb):
        return self.pose.process(rgb).pose_landmarks


class PostureCoach:
    def __init__(self):
        self.recalibrate()
        self.session_start = None
        self.last_seen = None
        self.bad_since = {}

    def recalibrate(self):
        self.baseline = None
        self.samples = []
        self.status = "Calibrating - sit up straight"

    @staticmethod
    def _metrics(lm):
        L = lm.landmark
        nose, ls, rs = L[0], L[11], L[12]
        if min(nose.visibility, ls.visibility, rs.visibility) < 0.5:
            return None
        shoulder_w = math.hypot(ls.x - rs.x, ls.y - rs.y)
        if shoulder_w < 1e-3:
            return None
        mid_y = (ls.y + rs.y) / 2
        return {
            "neck": (mid_y - nose.y) / shoulder_w,   # shrinks when you slouch
            "width": shoulder_w,                     # grows when you lean in
            "tilt": abs(ls.y - rs.y) / shoulder_w,   # uneven shoulders
        }

    def update(self, lm, now):
        """Returns a list of (key, message) problems that have lasted long enough."""
        if self.session_start is None:
            self.session_start = self.last_seen = now

        if lm is None:
            away = now - self.last_seen
            self.status = f"Away ({int(away)}s)"
            if away > config.AWAY_RESET_SECONDS:
                self.session_start = now
            self.bad_since.clear()
            return []
        self.last_seen = now

        m = self._metrics(lm)
        if m is None:
            self.status = "Move back - shoulders not visible"
            return []

        if self.baseline is None:
            self.samples.append(m)
            n = len(self.samples)
            if n >= config.CALIBRATION_FRAMES:
                self.baseline = {k: sum(s[k] for s in self.samples) / n
                                 for k in m}
                self.status = "Calibrated - posture good"
            else:
                self.status = f"Calibrating {n}/{config.CALIBRATION_FRAMES} - sit straight"
            return []

        b = self.baseline
        current = {}
        if m["neck"] < b["neck"] * config.SLOUCH_RATIO:
            current["slouch"] = "Sit up straight, you're slouching"
        if m["width"] > b["width"] * config.TOO_CLOSE_RATIO:
            current["close"] = "You're too close to the screen"
        if m["tilt"] > config.TILT_LIMIT:
            current["tilt"] = "Level your shoulders"

        # Only report problems that persist
        for k in list(self.bad_since):
            if k not in current:
                del self.bad_since[k]
        issues = []
        for k, msg in current.items():
            self.bad_since.setdefault(k, now)
            if now - self.bad_since[k] >= config.ISSUE_HOLD_SECONDS:
                issues.append((k, msg))

        if (now - self.session_start) / 60 >= config.BREAK_MINUTES:
            issues.append(("break", "You've been sitting a while. Take a short break"))
            self.session_start = now

        mins = int((now - self.session_start) / 60)
        self.status = (f"Good posture ({mins} min)" if not current
                       else "Fix: " + next(iter(current.values())))
        return issues
