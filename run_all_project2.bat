@echo off
echo ===================================================
echo     SkillGap AI - Project 2 Setup
echo ===================================================
echo.
echo Starting backend and frontend in separate windows...
echo Optional: Install and start Redis for caching
echo.

echo Starting Python Backend (Port 8000)...
start "SkillGap Backend" cmd /k "cd backend && .\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

echo Starting Next.js Frontend (Port 3000)...
start "SkillGap Frontend" cmd /k "cd frontend && npm run dev"

echo All services are spinning up!
pause
