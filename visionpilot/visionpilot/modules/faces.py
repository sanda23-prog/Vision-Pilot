"""Face detection (YuNet) + recognition (SFace) using OpenCV's built-in models.

Registered people are saved in faces/<name>.npy with roles in faces/roles.json.
Roles: owner = can use gestures, guest = recognised but no control.
"""
import json
import os
import re

import cv2
import numpy as np

import config
from utils.downloader import ensure_file

YUNET_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/"
             "face_detection_yunet/face_detection_yunet_2023mar.onnx")
SFACE_URL = ("https://github.com/opencv/opencv_zoo/raw/main/models/"
             "face_recognition_sface/face_recognition_sface_2021dec.onnx")

COLORS = {"owner": (0, 200, 0), "guest": (0, 200, 255), "unknown": (0, 0, 255)}


class FaceManager:
    def __init__(self, folder="faces", model_dir="models"):
        yunet = ensure_file(YUNET_URL, os.path.join(model_dir, "yunet.onnx"))
        sface = ensure_file(SFACE_URL, os.path.join(model_dir, "sface.onnx"))
        self.detector = cv2.FaceDetectorYN.create(
            yunet, "", (320, 320), config.FACE_DETECT_CONF, 0.3, 5000)
        self.recognizer = cv2.FaceRecognizerSF.create(sface, "")
        self.folder = folder
        os.makedirs(folder, exist_ok=True)
        self.db = {}
        self.results = []
        self.count = 0
        self._load()

    # ---------- storage ----------
    def _roles_path(self):
        return os.path.join(self.folder, "roles.json")

    def _load(self):
        roles = {}
        if os.path.exists(self._roles_path()):
            with open(self._roles_path()) as f:
                roles = json.load(f)
        for file in os.listdir(self.folder):
            if file.endswith(".npy"):
                name = file[:-4]
                feats = np.load(os.path.join(self.folder, file)).astype(np.float32)
                self.db[name] = {"role": roles.get(name, "guest"), "feats": feats}
        if self.db:
            print("Known faces:", ", ".join(f"{n} ({e['role']})"
                                            for n, e in self.db.items()))

    def register(self, name, role, frames):
        name = re.sub(r"[^A-Za-z0-9_-]", "_", name)
        feats = []
        for frame in frames:
            faces = self._detect(frame)
            if len(faces):
                biggest = max(faces, key=lambda f: f[2] * f[3])
                feats.append(self._feature(frame, biggest))
        if not feats:
            return 0
        arr = np.vstack(feats).astype(np.float32)
        if name in self.db:
            arr = np.vstack([self.db[name]["feats"], arr])
        np.save(os.path.join(self.folder, f"{name}.npy"), arr)
        self.db[name] = {"role": role, "feats": arr}
        roles = {n: e["role"] for n, e in self.db.items()}
        with open(self._roles_path(), "w") as f:
            json.dump(roles, f, indent=2)
        self.results = []
        return len(feats)

    # ---------- recognition ----------
    def _detect(self, frame):
        h, w = frame.shape[:2]
        self.detector.setInputSize((w, h))
        _, faces = self.detector.detect(frame)
        return faces if faces is not None else []

    def _feature(self, frame, face):
        aligned = self.recognizer.alignCrop(frame, face)
        return self.recognizer.feature(aligned)

    def _identify(self, frame, face):
        feat = self._feature(frame, face)
        best_name, best_score = "Unknown", 0.0
        for name, entry in self.db.items():
            for f in entry["feats"]:
                s = self.recognizer.match(feat, f.reshape(1, -1),
                                          cv2.FaceRecognizerSF_FR_COSINE)
                if s > best_score:
                    best_name, best_score = name, s
        if best_score < config.FACE_MATCH_THRESHOLD:
            return "Unknown", "unknown", best_score
        return best_name, self.db[best_name]["role"], best_score

    def update(self, frame):
        """Returns list of (box, name, role, score)."""
        self.count += 1
        if self.count % config.FACE_EVERY_N_FRAMES == 0 or self.count == 1:
            self.results = []
            for face in self._detect(frame):
                box = tuple(int(v) for v in face[:4])
                name, role, score = self._identify(frame, face)
                self.results.append((box, name, role, score))
        return self.results

    # ---------- helpers ----------
    def has_owners(self):
        return any(e["role"] == "owner" for e in self.db.values())

    def owner_present(self, results):
        if not self.has_owners():
            return True  # nobody registered yet -> don't lock you out
        return any(r[2] == "owner" for r in results)

    @staticmethod
    def unknown_present(results):
        return any(r[1] == "Unknown" for r in results)

    @staticmethod
    def summary(results):
        if not results:
            return "no faces"
        return ", ".join(r[1] for r in results)

    @staticmethod
    def draw(frame, results):
        for (x, y, w, h), name, role, score in results:
            color = COLORS.get(role, (255, 255, 255))
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
            label = f"{name} ({role})" if name != "Unknown" else "Unknown"
            cv2.putText(frame, label, (x, max(20, y - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
