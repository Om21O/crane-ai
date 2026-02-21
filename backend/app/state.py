from __future__ import annotations

import time
from dataclasses import dataclass, field
from threading import Lock

from app.config import settings
from app.crane.crane_position import CranePosition
from app.models import AlignmentPayload


@dataclass
class RuntimeState:
    phase: int = settings.phase
    crane_position: CranePosition = field(default_factory=CranePosition)
    latest_alignment: AlignmentPayload = field(
        default_factory=lambda: AlignmentPayload(timestamp=time.time())
    )

    def __post_init__(self) -> None:
        self._lock = Lock()

    def set_phase(self, phase: int) -> None:
        with self._lock:
            self.phase = phase

    def get_phase(self) -> int:
        with self._lock:
            return self.phase

    def set_alignment(self, payload: AlignmentPayload) -> None:
        with self._lock:
            self.latest_alignment = payload

    def get_alignment(self) -> AlignmentPayload:
        with self._lock:
            return self.latest_alignment
