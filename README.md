# Crane AI System (Industrial PoC, Open Source Only)

Complete Proof-of-Concept crane vehicle alignment system with:

- **Phase 1:** Fixed crane camera, only vehicle moves.
- **Phase 2:** Crane moves on rails and trolley; camera moves with crane; global alignment uses crane position.

This project uses only open-source tools and runs locally with zero paid services.

---

## 1) Project Structure

```text
crane-ai-system/
│
├── docker-compose.yml
├── setup.sh
├── setup.bat
├── README.md
│
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py
│   │   ├── websocket_manager.py
│   │   ├── config.py
│   │   ├── models.py
│   │   ├── state.py
│   │   ├── storage/
│   │   │   └── history.py
│   │   ├── vision/
│   │   │   ├── camera.py
│   │   │   ├── detector.py
│   │   │   ├── calibration.py
│   │   │   ├── coordinate_transform.py
│   │   │   └── positioning.py
│   │   └── crane/
│   │       ├── encoder_simulator.py
│   │       └── crane_position.py
│
└── frontend/
    ├── Dockerfile
    ├── package.json
    ├── index.html
    └── src/
        ├── App.jsx
        ├── api.js
        ├── websocket.js
        └── components/
            ├── DirectionIndicator.jsx
            ├── StatusPanel.jsx
            ├── CranePositionPanel.jsx
            ├── DebugPanel.jsx
            ├── CalibrationPanel.jsx
            └── HistoryPanel.jsx
```

---

## 2) Requirements

- Python **3.11+**
- Node.js **18+**
- Docker + Docker Compose (optional but recommended for one-command run)
- Webcam or RTSP stream (optional for demo mode)

---

## 3) Installation

### Option A: Native setup

#### Windows

```bat
setup.bat
```

#### Linux/macOS

```bash
chmod +x setup.sh
./setup.sh
```

### Option B: Docker one-command setup

```bash
docker compose up --build
```

Open:
- UI: `http://localhost:5173`
- API docs: `http://localhost:8000/docs`

---

## 4) Run Instructions (Native)

Open two terminals.

### Terminal A: Backend

```bash
cd backend
# Windows:
cranenv\Scripts\activate
# Linux/macOS:
source cranenv/bin/activate
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### Terminal B: Frontend

```bash
cd frontend
npm run dev -- --host 0.0.0.0 --port 5173
```

---

## 5) System Data Flow

Camera (RTSP/webcam/demo)  
-> Vision engine (YOLO + fallback detector)  
-> Local coordinates (pixel -> meters)  
-> Crane position offset (Phase 2)  
-> Positioning logic (`dx`, `dy`, `distance`, `status`)  
-> SQLite persistence  
-> WebSocket broadcast (`/ws`) at 10 FPS  
-> Driver Tablet UI

---

## 6) API Endpoints

- `GET /health`
- `GET /phase`
- `POST /phase` with body `{ "phase": 1 }` or `{ "phase": 2 }`
- `GET /alignment/latest`
- `GET /alignment/history?limit=100` (persistent SQLite history)
- `GET /camera/frame` (latest frame for calibration helper UI)
- `GET /crane/position`
- `POST /crane/position` with body `{ "crane_x": 1.2, "crane_y": -0.4 }`
- `POST /calibration`:
  ```json
  {
    "pixel_points": [[100,100],[500,100],[500,400],[100,400]],
    "world_points": [[0,0],[4,0],[4,3],[0,3]]
  }
  ```
- `GET /future/extensions`
- `WS /ws`

---

## 7) Calibration from Browser (New)

UI now includes a **Calibration Helper** panel:

1. Open `http://localhost:5173`.
2. In Calibration Helper, click **Refresh Frame**.
3. Click **4 points** on image in clockwise order.
4. Edit world meter points (defaults provided).
5. Click **Submit Calibration**.

Calibration matrix is saved automatically to:
- `backend/app/vision/calibration_matrix.npy`

If calibration is not provided, system uses fallback conversion (`pixel/100`) for PoC.

---

## 8) Phase Control

### Switch to Phase 1

```bash
curl -X POST http://localhost:8000/phase -H "Content-Type: application/json" -d "{\"phase\":1}"
```

### Switch to Phase 2

```bash
curl -X POST http://localhost:8000/phase -H "Content-Type: application/json" -d "{\"phase\":2}"
```

---

## 9) Crane Simulation and Manual Override

- Encoder simulator runs by default and updates `crane_x`, `crane_y`.
- Manual override:

```bash
curl -X POST http://localhost:8000/crane/position -H "Content-Type: application/json" -d "{\"crane_x\":2.0,\"crane_y\":0.5}"
```

---

## 10) Persistent History (New)

- Every processed alignment payload is stored in SQLite.
- DB path defaults to:
  - `backend/app/data/alignment_history.db`
- UI includes a **Persistent History** panel (auto refresh every 4s).

Environment override:
- `HISTORY_DB_FILE=/custom/path/alignment_history.db`

---

## 11) Demo Mode

If no camera is available:

- Backend auto uses synthetic demo frames.
- Detection falls back to color-based synthetic target detection.
- End-to-end testing remains available.

Useful env vars:

- `CAMERA_SOURCE=0` (webcam index) or RTSP URL
- `DEMO_VIDEO_PATH=/path/to/video.mp4`
- `USE_DEMO_MODE=true`
- `PHASE=1` or `PHASE=2`
- `TARGET_GLOBAL_X=0.0`
- `TARGET_GLOBAL_Y=0.0`
- `ALIGN_THRESHOLD_M=0.25`
- `PROCESS_FPS=10`

---

## 12) Alignment Logic

### Phase 1

- `dx = vehicle_local_x - target_x`
- `dy = vehicle_local_y - target_y`
- `distance = sqrt(dx^2 + dy^2)`
- If both `|dx|` and `|dy| <= threshold` -> `STOP`
- Else direction output -> one of `MOVE_FORWARD`, `MOVE_BACKWARD`, `MOVE_LEFT`, `MOVE_RIGHT`

### Phase 2

- `vehicle_global_x = vehicle_local_x + crane_x`
- `vehicle_global_y = vehicle_local_y + crane_y`
- Compare global vehicle position against global target.

---

## 13) Performance Notes

- Camera processing runs in background thread.
- FastAPI remains responsive (async loop).
- Processing capped at 10 FPS.
- Graceful shutdown on `CTRL+C`.
- Multi-client websocket broadcast.
- CORS enabled for local web UI integration.

---

## 14) Industrial Extension Placeholders

Available placeholders via `/future/extensions`:

- GPS integration
- IMU stabilization
- Real encoder hardware input
- Multi-camera fusion
- Depth camera integration

---

## 15) Quick Test Checklist

1. Start stack (native or Docker).
2. Verify UI websocket status is `connected`.
3. Check live `status`, `distance`, `dx`, `dy`.
4. Switch phase and verify phase indicator changes.
5. In Phase 2, manually set crane values and verify global coords change.
6. Use Calibration Helper to save homography.
7. Confirm history panel shows persisted rows from SQLite.
