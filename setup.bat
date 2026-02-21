@echo off
setlocal

set ROOT_DIR=%~dp0

echo [1/4] Setting up Python virtual environment...
cd /d "%ROOT_DIR%backend"
python -m venv cranenv
call cranenv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

echo [2/4] Installing frontend dependencies...
cd /d "%ROOT_DIR%frontend"
npm install

echo [3/4] Setup complete.
echo [4/4] Start commands:
echo Backend: cd backend ^&^& cranenv\Scripts\activate ^&^& uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
echo Frontend: cd frontend ^&^& npm run dev -- --host 0.0.0.0 --port 5173

endlocal
