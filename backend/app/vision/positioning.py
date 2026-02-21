from __future__ import annotations

import math
from app.models import StatusType


def resolve_status(dx: float, dy: float, threshold: float) -> StatusType:
    if abs(dx) <= threshold and abs(dy) <= threshold:
        return "STOP"
    if abs(dx) > abs(dy):
        return "MOVE_RIGHT" if dx < 0 else "MOVE_LEFT"
    return "MOVE_FORWARD" if dy < 0 else "MOVE_BACKWARD"


def compute_distance(dx: float, dy: float) -> float:
    return math.sqrt(dx * dx + dy * dy)
