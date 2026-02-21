from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Optional

import cv2
import numpy as np


class CameraStream:
    def __init__(self, source: str = "0", demo_video_path: str = "", use_demo_mode: bool = True) -> None:
        self.source = source
        self.demo_video_path = demo_video_path
        self.use_demo_mode = use_demo_mode
        self._capture: Optional[cv2.VideoCapture] = None
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._lock = threading.Lock()
        self._frame: Optional[np.ndarray] = None
        self._sim_x = 60
        self._sim_y = 60
        self._sim_dx = 5
        self._sim_dy = 3

    def _open_capture(self) -> Optional[cv2.VideoCapture]:
        source = self.source
        cap = None
        try:
            if source.isdigit():
                cap = cv2.VideoCapture(int(source))
            else:
                cap = cv2.VideoCapture(source)
            if cap.isOpened():
                return cap
        except Exception:
            pass
        if self.demo_video_path and Path(self.demo_video_path).exists():
            cap = cv2.VideoCapture(self.demo_video_path)
            if cap.isOpened():
                return cap
        return None

    def start(self) -> None:
        if self._running:
            return
        self._running = True
        self._capture = self._open_capture()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2.0)
        if self._capture:
            self._capture.release()

    def _loop(self) -> None:
        while self._running:
            frame = None
            if self._capture:
                ok, grabbed = self._capture.read()
                if ok:
                    frame = grabbed
                else:
                    # Loop demo video when it ends.
                    self._capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
            if frame is None and self.use_demo_mode:
                frame = self._generate_simulated_frame()
            if frame is not None:
                with self._lock:
                    self._frame = frame
            time.sleep(0.01)

    def _generate_simulated_frame(self) -> np.ndarray:
        canvas = np.zeros((720, 1280, 3), dtype=np.uint8)
        canvas[:] = (18, 18, 18)
        cv2.rectangle(canvas, (420, 250), (860, 510), (40, 40, 40), 2)
        cv2.putText(canvas, "DEMO MODE", (40, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 180, 255), 2)
        self._sim_x += self._sim_dx
        self._sim_y += self._sim_dy
        if self._sim_x < 40 or self._sim_x > 1180:
            self._sim_dx *= -1
        if self._sim_y < 40 or self._sim_y > 640:
            self._sim_dy *= -1
        cv2.rectangle(canvas, (self._sim_x, self._sim_y), (self._sim_x + 90, self._sim_y + 50), (0, 160, 255), -1)
        return canvas

    def latest_frame(self) -> Optional[np.ndarray]:
        with self._lock:
            if self._frame is None:
                return None
            return self._frame.copy()
