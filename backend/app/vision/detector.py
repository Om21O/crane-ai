from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

try:
    from ultralytics import YOLO
except Exception:  # pragma: no cover
    YOLO = None


@dataclass
class DetectionResult:
    center_px: tuple[float, float]
    confidence: float
    bbox: tuple[float, float, float, float]


class VehicleDetector:
    def __init__(self, model_path: str = "yolov8n.pt", conf_threshold: float = 0.35) -> None:
        self.conf_threshold = conf_threshold
        self._model = None
        self._allowed_classes = {"car", "truck", "bus"}
        if YOLO is not None:
            try:
                self._model = YOLO(model_path)
            except Exception:
                self._model = None

    def detect(self, frame: np.ndarray) -> Optional[DetectionResult]:
        if self._model is not None:
            result = self._detect_with_yolo(frame)
            if result is not None:
                return result
        return self._detect_demo(frame)

    def _detect_with_yolo(self, frame: np.ndarray) -> Optional[DetectionResult]:
        results = self._model.predict(source=frame, verbose=False, conf=self.conf_threshold)
        if not results:
            return None
        boxes = results[0].boxes
        if boxes is None or len(boxes) == 0:
            return None
        best = None
        best_score = 0.0
        for box in boxes:
            cls_idx = int(box.cls.item())
            class_name = results[0].names.get(cls_idx, "")
            conf = float(box.conf.item())
            if class_name not in self._allowed_classes:
                continue
            if conf > best_score:
                x1, y1, x2, y2 = box.xyxy[0].tolist()
                best = DetectionResult(
                    center_px=((x1 + x2) / 2.0, (y1 + y2) / 2.0),
                    confidence=conf,
                    bbox=(x1, y1, x2, y2),
                )
                best_score = conf
        return best

    def _detect_demo(self, frame: np.ndarray) -> Optional[DetectionResult]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        lower = np.array([10, 80, 80], dtype=np.uint8)
        upper = np.array([30, 255, 255], dtype=np.uint8)
        mask = cv2.inRange(hsv, lower, upper)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        if not contours:
            return None
        contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(contour)
        cx = x + w / 2.0
        cy = y + h / 2.0
        return DetectionResult(center_px=(cx, cy), confidence=0.65, bbox=(x, y, x + w, y + h))
