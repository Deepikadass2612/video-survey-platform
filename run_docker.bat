@echo off
echo Starting services with Docker Compose...
docker-compose up --build -d
echo.
echo Services should be up soon.
echo Seeding demo data...
timeout /t 5 /nobreak >nul
docker-compose exec -T backend python seed.py
echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:3000
pause
