@echo off
setlocal EnableExtensions
cd /d "%~dp0..\frontend"

title PrimeStone Frontend

REM Load frontend/.env into this process (Vite also reads it automatically)
if exist ".env" (
  echo Loading frontend\.env ...
  for /f "usebackq eol=# tokens=1,* delims==" %%A in (".env") do (
    if not "%%A"=="" set "%%A=%%B"
  )
)

where npm >nul 2>&1
if errorlevel 1 (
  echo npm not found. Install Node.js and retry.
  pause
  exit /b 1
)

if not exist "node_modules\" (
  echo Installing frontend dependencies ...
  call npm install
  if errorlevel 1 (
    echo npm install failed.
    pause
    exit /b 1
  )
)

echo.
echo Starting Vite on http://localhost:5173
echo API base: %VITE_API_BASE%
if "%VITE_API_BASE%"=="" echo API base: http://127.0.0.1:8000 (default)
echo.
call npm run dev

pause
endlocal
