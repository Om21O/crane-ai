from __future__ import annotations

from typing import Optional

import cv2
import numpy as np


def pixel_to_world(px: float, py: float, matrix: Optional[np.ndarray]) -> tuple[float, float]:
    if matrix is None:
        # Fallback rough conversion for demo without calibration.
        return px / 100.0, py / 100.0
    point = np.array([[[px, py]]], dtype=np.float32)
    transformed = cv2.perspectiveTransform(point, matrix)
    xw, yw = transformed[0][0]
    return float(xw), float(yw)
