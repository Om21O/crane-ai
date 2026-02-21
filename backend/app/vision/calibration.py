from __future__ import annotations

from pathlib import Path
from typing import Optional

import cv2
import numpy as np


class CalibrationManager:
    def __init__(self, calibration_file: str) -> None:
        self.calibration_file = Path(calibration_file)
        self._matrix: Optional[np.ndarray] = None
        self._load()

    def compute(self, pixel_points: list[list[float]], world_points: list[list[float]]) -> np.ndarray:
        src = np.array(pixel_points, dtype=np.float32)
        dst = np.array(world_points, dtype=np.float32)
        matrix = cv2.getPerspectiveTransform(src, dst)
        self._matrix = matrix
        self.save()
        return matrix

    def matrix(self) -> Optional[np.ndarray]:
        return self._matrix

    def save(self) -> None:
        if self._matrix is None:
            return
        self.calibration_file.parent.mkdir(parents=True, exist_ok=True)
        np.save(str(self.calibration_file), self._matrix)

    def _load(self) -> None:
        if self.calibration_file.exists():
            self._matrix = np.load(str(self.calibration_file))
