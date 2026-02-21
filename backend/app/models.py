from __future__ import annotations

from typing import Literal, Optional
from pydantic import BaseModel, Field


StatusType = Literal["STOP", "MOVE_FORWARD", "MOVE_BACKWARD", "MOVE_LEFT", "MOVE_RIGHT", "SEARCHING"]


class CalibrationRequest(BaseModel):
    pixel_points: list[list[float]] = Field(..., min_length=4, max_length=4)
    world_points: list[list[float]] = Field(..., min_length=4, max_length=4)


class CranePositionUpdate(BaseModel):
    crane_x: float
    crane_y: float


class PhaseUpdate(BaseModel):
    phase: Literal[1, 2]


class AlignmentPayload(BaseModel):
    vehicle_local_x: Optional[float] = None
    vehicle_local_y: Optional[float] = None
    vehicle_global_x: Optional[float] = None
    vehicle_global_y: Optional[float] = None
    crane_x: float = 0.0
    crane_y: float = 0.0
    dx: float = 0.0
    dy: float = 0.0
    distance: float = 0.0
    status: StatusType = "SEARCHING"
    phase: Literal[1, 2] = 1
    confidence: float = 0.0
    timestamp: float
