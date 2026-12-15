#!/usr/bin/env bash
set -e

echo "Menyalakan Backend FastAPI V2 (Port 8000) dan Flagship Frontend React (Port 5173)..."
.venv/bin/uvicorn src.api.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

trap "kill $API_PID 2>/dev/null || true" EXIT

sleep 3
echo "Frontend UI  : http://127.0.0.1:5173"
echo "FastAPI Docs : http://127.0.0.1:8000/docs"
echo "Admin HITL   : http://127.0.0.1:5173/admin/hitl"

cd frontend && npm run dev
