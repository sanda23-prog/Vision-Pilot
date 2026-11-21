"""Object detection with Ultralytics YOLO (80 everyday object types)."""
import cv2

import config


class ObjectDetector:
    def __init__(self):
        self.model = None  # loaded the first time it's switched on
        self.count = 0
        self.dets = []

    def _load(self):
        from ultralytics import YOLO
        print("Loading YOLO model...")
        self.model = YOLO(config.YOLO_MODEL)

    def update(self, frame):
        """Returns list of (name, confidence, (x1, y1, x2, y2))."""
        if self.model is None:
            self._load()
        self.count += 1
        if self.count % config.OBJECT_EVERY_N_FRAMES != 0 and self.count > 1:
            return self.dets
        result = self.model(frame, imgsz=416, conf=config.OBJECT_CONFIDENCE,
                            verbose=False)[0]
        dets = []
        for box in result.boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            name = self.model.names[int(box.cls[0])]
            dets.append((name, float(box.conf[0]), (x1, y1, x2, y2)))
        self.dets = dets
        return dets

    @staticmethod
    def draw(frame, dets):
        for name, conf, (x1, y1, x2, y2) in dets:
            cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 160, 0), 2)
            cv2.putText(frame, f"{name} {conf:.0%}", (x1, max(20, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 160, 0), 2)
