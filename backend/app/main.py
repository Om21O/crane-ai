from __future__ import annotations

import asyncio
import contextlib
import time

import cv2
from fastapi import FastAPI, Query, Response, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.crane.encoder_simulator import EncoderSimulator
from app.models import AlignmentPayload, CalibrationRequest, CranePositionUpdate, PhaseUpdate
from app.storage.history import AlignmentHistoryStore
from app.state import RuntimeState
from app.vision.calibration import CalibrationManager
from app.vision.camera import CameraStream
from app.vision.coordinate_transform import pixel_to_world
from app.vision.detector import VehicleDetector
from app.vision.positioning import compute_distance, resolve_status
from app.websocket_manager import WebSocketManager

app = FastAPI(title=settings.app_name, version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

state = RuntimeState()
ws_manager = WebSocketManager()
camera = CameraStream(
    source=settings.camera_source,
    demo_video_path=settings.demo_video_path,
    use_demo_mode=settings.use_demo_mode,
)
detector = VehicleDetector()
calibration = CalibrationManager(settings.calibration_file)
encoder_simulator = EncoderSimulator(state.crane_position, enabled=True)
history_store = AlignmentHistoryStore(settings.history_db_file)
_processing_task: asyncio.Task | None = None


@app.on_event("startup")
async def on_startup() -> None:
    history_store.init()
    camera.start()
    encoder_simulator.start()
    global _processing_task
    _processing_task = asyncio.create_task(processing_loop(), name="processing_loop")


@app.on_event("shutdown")
async def on_shutdown() -> None:
    camera.stop()
    encoder_simulator.stop()
    history_store.close()
    global _processing_task
    if _processing_task:
        _processing_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await _processing_task


async def processing_loop() -> None:
    frame_sleep = 1.0 / max(settings.fps, 1)
    while True:
        start = time.perf_counter()
        payload = build_alignment_payload()
        state.set_alignment(payload)
        history_store.insert(payload)
        await ws_manager.broadcast_json(payload.model_dump())
        elapsed = time.perf_counter() - start
        await asyncio.sleep(max(0.0, frame_sleep - elapsed))


def build_alignment_payload() -> AlignmentPayload:
    frame = camera.latest_frame()
    now = time.time()
    phase = state.get_phase()
    crane_x, crane_y = state.crane_position.get()
    if frame is None:
        return AlignmentPayload(
            crane_x=crane_x,
            crane_y=crane_y,
            status="SEARCHING",
            phase=phase,
            timestamp=now,
        )

    detection = detector.detect(frame)
    if detection is None:
        return AlignmentPayload(
            crane_x=crane_x,
            crane_y=crane_y,
            status="SEARCHING",
            phase=phase,
            timestamp=now,
        )

    local_x, local_y = pixel_to_world(*detection.center_px, calibration.matrix())
    target_x = settings.target_global_x
    target_y = settings.target_global_y

    if phase == 1:
        dx = local_x - target_x
        dy = local_y - target_y
        distance = compute_distance(dx, dy)
        status = resolve_status(dx, dy, settings.align_threshold_m)
        return AlignmentPayload(
            vehicle_local_x=local_x,
            vehicle_local_y=local_y,
            crane_x=crane_x,
            crane_y=crane_y,
            dx=dx,
            dy=dy,
            distance=distance,
            status=status,
            phase=1,
            confidence=detection.confidence,
            timestamp=now,
        )

    global_x = local_x + crane_x
    global_y = local_y + crane_y
    dx = global_x - target_x
    dy = global_y - target_y
    distance = compute_distance(dx, dy)
    status = resolve_status(dx, dy, settings.align_threshold_m)
    return AlignmentPayload(
        vehicle_local_x=local_x,
        vehicle_local_y=local_y,
        vehicle_global_x=global_x,
        vehicle_global_y=global_y,
        crane_x=crane_x,
        crane_y=crane_y,
        dx=dx,
        dy=dy,
        distance=distance,
        status=status,
        phase=2,
        confidence=detection.confidence,
        timestamp=now,
    )


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "phase": state.get_phase()}


@app.get("/phase")
async def get_phase() -> dict:
    return {"phase": state.get_phase()}


@app.post("/phase")
async def update_phase(request: PhaseUpdate) -> dict:
    state.set_phase(request.phase)
    return {"phase": state.get_phase()}


@app.get("/alignment/latest")
async def latest_alignment() -> dict:
    return state.get_alignment().model_dump()


@app.get("/alignment/history")
async def alignment_history(limit: int = Query(default=100, ge=1, le=5000)) -> dict:
    return {"count": limit, "items": history_store.fetch_recent(limit=limit)}


@app.get("/crane/position")
async def get_crane_position() -> dict:
    cx, cy = state.crane_position.get()
    return {"crane_x": cx, "crane_y": cy}


@app.post("/crane/position")
async def set_crane_position(request: CranePositionUpdate) -> dict:
    state.crane_position.set(request.crane_x, request.crane_y)
    cx, cy = state.crane_position.get()
    return {"crane_x": cx, "crane_y": cy}


@app.post("/calibration")
async def calibrate(request: CalibrationRequest) -> dict:
    matrix = calibration.compute(request.pixel_points, request.world_points)
    return {"calibrated": True, "matrix": matrix.tolist()}


@app.get("/camera/frame")
async def camera_frame() -> Response:
    frame = camera.latest_frame()
    if frame is None:
        return Response(status_code=404, content=b"No frame available")
    ok, encoded = cv2.imencode(".jpg", frame)
    if not ok:
        return Response(status_code=500, content=b"Failed to encode frame")
    return Response(content=encoded.tobytes(), media_type="image/jpeg")


@app.get("/future/extensions")
async def future_extensions() -> dict:
    return {
        "gps_integration": "placeholder",
        "imu_stabilization": "placeholder",
        "real_encoder_input": "placeholder",
        "multi_camera_fusion": "placeholder",
        "depth_camera_integration": "placeholder",
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await ws_manager.connect(websocket)
    try:
        await websocket.send_json(state.get_alignment().model_dump())
        while True:
            # Keep socket open and allow client ping/messages.
            await websocket.receive_text()
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)
    except Exception:
        await ws_manager.disconnect(websocket)
