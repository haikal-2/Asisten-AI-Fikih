@echo off
echo Menyalakan Backend FastAPI V2 (Port 8000) dan Flagship Frontend React (Port 5173)...
start "FastAPI Fikih AI V2" cmd /k ".venv\Scripts\uvicorn.exe src.api.main:app --host 127.0.0.1 --port 8000"
timeout /t 4 /nobreak >nul
start "Frontend Fikih AI V2" cmd /k "cd frontend && npm run dev"
echo.
echo Aplikasi Flagship V2 berjalan di:
echo   - Frontend UI  : http://127.0.0.1:5173
echo   - FastAPI Docs : http://127.0.0.1:8000/docs
echo   - Admin HITL   : http://127.0.0.1:5173/admin/hitl (khusus audit/dosen)
