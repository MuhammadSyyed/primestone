#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../backend"
echo "=== PrimeStone Backend ==="
pwd

# Load backend/.env (KEY=VALUE, ignore comments/blank lines)
if [[ -f .env ]]; then
  echo "Loading backend/.env ..."
  set -a
  # shellcheck disable=SC1091
  source <(grep -vE '^\s*(#|$)' .env | sed 's/\r$//')
  set +a
fi

if [[ ! -d .venv ]]; then
  echo "Creating Python virtualenv ..."
  if command -v python3.12 >/dev/null 2>&1; then
    python3.12 -m venv .venv
  elif command -v python3 >/dev/null 2>&1; then
    python3 -m venv .venv
  elif command -v py >/dev/null 2>&1; then
    py -3.12 -m venv .venv 2>/dev/null || py -3 -m venv .venv
  else
    python -m venv .venv
  fi
fi

if [[ -f .venv/bin/activate ]]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
elif [[ -f .venv/Scripts/activate ]]; then
  # Git Bash / Windows venv
  # shellcheck disable=SC1091
  source .venv/Scripts/activate
else
  echo "Could not find .venv activate script."
  exit 1
fi

if ! python -c "import uvicorn" 2>/dev/null; then
  echo "Installing backend dependencies ..."
  python -m pip install --upgrade pip
  pip install -r requirements.txt
fi

echo
echo "Starting FastAPI on http://127.0.0.1:8000  (docs: /docs)"
echo
exec uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
