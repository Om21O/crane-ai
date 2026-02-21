from __future__ import annotations

from dataclasses import dataclass
from threading import Lock


@dataclass
class CranePosition:
    crane_x: float = 0.0
    crane_y: float = 0.0

    def __post_init__(self) -> None:
        self._lock = Lock()

    def set(self, crane_x: float, crane_y: float) -> None:
        with self._lock:
            self.crane_x = crane_x
            self.crane_y = crane_y

    def get(self) -> tuple[float, float]:
        with self._lock:
            return self.crane_x, self.crane_y
