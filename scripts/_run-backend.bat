@echo off
setlocal EnableExtensions
cd /d "%~dp0..\backend"

title PrimeStone Backend

REM Load backend/.env into this process (skip blank lines and comments)
if exist ".env" (
  echo Loading backend\.env ...
  for /f "usebackq eol=# tokens=1,* delims==" %%A in (".env") do (
    if not "%%A"=="" set "%%A=%%B"
  )
)

if not exist ".venv\Scripts\activate.bat" (
  echo Creating Python virtualenv ...
  where py >nul 2>&1 && (
    py -3.12 -m venv .venv 2>nul || py -3 -m venv .venv
  ) || (
    python -m venv .venv
  )
  if errorlevel 1 (
    echo Failed to create .venv. Install Python 3.12+ and retry.
    pause
    exit /b 1
  )
)

call ".venv\Scripts\activate.bat"

python -c "import uvicorn" 2>nul
if errorlevel 1 (
  echo Installing backend dependencies ...
  python -m pip install --upgrade pip
  pip install -r requirements.txt
)

echo.
echo Starting FastAPI on http://127.0.0.1:8000  (docs: /docs)
echo.
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

pause
endlocal
