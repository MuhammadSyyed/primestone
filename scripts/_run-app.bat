@echo off
setlocal EnableExtensions
cd /d "%~dp0.."

title PrimeStone

echo.
echo  PrimeStone Property Solutions
echo  Building UI and starting one FastAPI server
echo.

REM Load backend/.env into this process (skip blank lines and comments)
if exist "backend\.env" (
  echo Loading backend\.env ...
  for /f "usebackq eol=# tokens=1,* delims==" %%A in ("backend\.env") do (
    if not "%%A"=="" set "%%A=%%B"
  )
)

if not exist "backend\.venv\Scripts\activate.bat" (
  echo Creating Python virtualenv ...
  where py >nul 2>&1 && (
    py -3.12 -m venv backend\.venv 2>nul || py -3 -m venv backend\.venv
  ) || (
    python -m venv backend\.venv
  )
  if errorlevel 1 (
    echo Failed to create .venv. Install Python 3.12+ and retry.
    pause
    exit /b 1
  )
)

call "backend\.venv\Scripts\activate.bat"

python -c "import uvicorn" 2>nul
if errorlevel 1 (
  echo Installing backend dependencies ...
  python -m pip install --upgrade pip
  pip install -r backend\requirements.txt
)

where npm >nul 2>&1
if errorlevel 1 (
  if exist "frontend\dist\index.html" (
    echo npm not found. Serving the existing frontend build.
  ) else (
    echo npm not found. Install Node.js so the UI can be built.
    pause
    exit /b 1
  )
) else (
  if not exist "frontend\node_modules\" (
    echo Installing frontend dependencies ...
    pushd frontend
    call npm install
    if errorlevel 1 (
      echo npm install failed.
      popd
      pause
      exit /b 1
    )
    popd
  )

  echo Building frontend ...
  pushd frontend
  set "VITE_API_BASE="
  call npm run build
  if errorlevel 1 (
    echo Frontend build failed.
    popd
    pause
    exit /b 1
  )
  popd
)

echo.
echo Starting app on http://127.0.0.1:8000
echo API docs: http://127.0.0.1:8000/docs
echo.

cd /d "%~dp0..\backend"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

pause
endlocal
