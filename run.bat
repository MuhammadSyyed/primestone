@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo.
echo  PrimeStone Property Solutions — starting API + frontend
echo  Backend:  http://127.0.0.1:8000
echo  Frontend: http://localhost:5173
echo.

start "PrimeStone Backend" cmd /k call "%~dp0scripts\_run-backend.bat"
timeout /t 1 /nobreak >nul
start "PrimeStone Frontend" cmd /k call "%~dp0scripts\_run-frontend.bat"

echo  Launched two terminals. Close those windows to stop the servers.
echo.
endlocal
