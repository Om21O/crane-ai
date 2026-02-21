from __future__ import annotations

import os
from pathlib import Path
from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = "Crane Vehicle Alignment System"
    host: str = os.getenv("HOST", "0.0.0.0")
    port: int = int(os.getenv("PORT", "8000"))
    fps: int = int(os.getenv("PROCESS_FPS", "10"))
    phase: int = int(os.getenv("PHASE", "1"))
    camera_source: str = os.getenv("CAMERA_SOURCE", "0")
    demo_video_path: str = os.getenv("DEMO_VIDEO_PATH", "")
    use_demo_mode: bool = os.getenv("USE_DEMO_MODE", "true").lower() == "true"
    calibration_file: str = os.getenv(
        "CALIBRATION_FILE",
        str(Path(__file__).resolve().parent / "vision" / "calibration_matrix.npy"),
    )
    target_global_x: float = float(os.getenv("TARGET_GLOBAL_X", "0.0"))
    target_global_y: float = float(os.getenv("TARGET_GLOBAL_Y", "0.0"))
    align_threshold_m: float = float(os.getenv("ALIGN_THRESHOLD_M", "0.25"))
    history_db_file: str = os.getenv(
        "HISTORY_DB_FILE",
        str(Path(__file__).resolve().parent / "data" / "alignment_history.db"),
    )


settings = Settings()
