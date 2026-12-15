#!/usr/bin/env bash
set -e
echo "Menjalankan Backend FastAPI di http://127.0.0.1:8000 ..."
uvicorn src.api.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!
sleep 2
echo "Menjalankan Frontend Streamlit di http://127.0.0.1:8501 ..."
streamlit run src/ui/app.py --server.port 8501
kill $API_PID 2>/dev/null || true
