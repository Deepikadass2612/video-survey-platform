@echo off
cd backend
:: Ensure venv exists
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)
:: Install/Update dependencies
echo Installing/Updating dependencies...
venv\Scripts\python -m pip install -r requirements.txt

:: Set environment variables
set DATABASE_URL=sqlite:///./sql_app.db

:: Seed data
echo Seeding demo data...
venv\Scripts\python seed.py

:: Start uvicorn
echo Starting backend...
venv\Scripts\python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
pause
