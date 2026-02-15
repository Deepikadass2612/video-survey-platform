@echo off
cd frontend
echo Starting frontend...
:: Ensure dependencies are installed
if not exist node_modules (
    echo Installing frontend dependencies...
    call npm install
)
if not exist .env.local (
    echo Creating .env.local with API URL...
    echo NEXT_PUBLIC_API_URL=http://localhost:8000/api > .env.local
)
call npm run dev
pause
