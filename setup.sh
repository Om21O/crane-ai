#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "[1/4] Setting up Python virtual environment..."
cd "$ROOT_DIR/backend"
python3 -m venv cranenv
source cranenv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "[2/4] Installing frontend dependencies..."
cd "$ROOT_DIR/frontend"
npm install

echo "[3/4] Setup complete."
echo "[4/4] Start commands:"
echo "Backend: cd backend && source cranenv/bin/activate && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
echo "Frontend: cd frontend && npm run dev -- --host 0.0.0.0 --port 5173"
