from __future__ import annotations

import math
import threading
import time

from app.crane.crane_position import CranePosition


class EncoderSimulator:
    def __init__(self, crane_position: CranePosition, enabled: bool = True) -> None:
        self.crane_position = crane_position
        self.enabled = enabled
        self._running = False
        self._thread: threading.Thread | None = None
        self._start_time = time.time()

    def start(self) -> None:
        if not self.enabled or self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)

    def _loop(self) -> None:
        while self._running:
            t = time.time() - self._start_time
            crane_x = 2.0 * math.sin(t / 7.0)
            crane_y = 1.2 * math.cos(t / 5.5)
            self.crane_position.set(crane_x, crane_y)
            time.sleep(0.1)
