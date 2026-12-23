#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo
echo "  PrimeStone Property Solutions"
echo "  Building UI and starting one FastAPI server"
echo

if [[ -f backend/.env ]]; then
  echo "Loading backend/.env ..."
  set -a
  # shellcheck disable=SC1091
  source <(grep -vE '^\s*(#|$)' backend/.env | sed 's/\r$//')
  set +a
fi

if [[ ! -d backend/.venv ]]; then
  echo "Creating Python virtualenv ..."
  if command -v python3.12 >/dev/null 2>&1; then
    python3.12 -m venv backend/.venv
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m venv backend/.venv
  elif command -v py >/dev/null 2>&1; then
    py -3.12 -m venv backend/.venv 2>/dev/null || py -3 -m venv backend/.venv
  else
    python -m venv backend/.venv
  fi
fi

if [[ -f backend/.venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source backend/.venv/bin/activate
elif [[ -f backend/.venv/Scripts/activate ]]; then
  # Git Bash / Windows venv
  # shellcheck disable=SC1091
  source backend/.venv/Scripts/activate
else
  echo "Could not find .venv activate script."
  exit 1
fi

if ! python -c "import uvicorn" 2>/dev/null; then
  echo "Installing backend dependencies ..."
  python -m pip install --upgrade pip
  pip install -r backend/requirements.txt
fi

if command -v npm >/dev/null 2>&1; then
  if [[ ! -d frontend/node_modules ]]; then
    echo "Installing frontend dependencies ..."
    (cd frontend && npm install)
  fi
  echo "Building frontend ..."
  (cd frontend && VITE_API_BASE= npm run build)
elif [[ -f frontend/dist/index.html ]]; then
  echo "npm not found. Serving the existing frontend build."
else
  echo "npm not found. Install Node.js so the UI can be built."
  exit 1
fi

echo
echo "Starting app on http://127.0.0.1:8000"
echo "API docs: http://127.0.0.1:8000/docs"
echo

cd "$ROOT/backend"
exec uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
