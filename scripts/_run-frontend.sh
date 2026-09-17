#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/../frontend"
echo "=== PrimeStone Frontend ==="
pwd

# Load frontend/.env (Vite also reads it automatically)
if [[ -f .env ]]; then
  echo "Loading frontend/.env ..."
  set -a
  # shellcheck disable=SC1091
  source <(grep -vE '^\s*(#|$)' .env | sed 's/\r$//')
  set +a
fi

if ! command -v npm >/dev/null 2>&1; then
  echo "npm not found. Install Node.js and retry."
  exit 1
fi

if [[ ! -d node_modules ]]; then
  echo "Installing frontend dependencies ..."
  npm install
fi

echo
echo "Starting Vite on http://localhost:5173"
if [[ -n "${VITE_API_BASE:-}" ]]; then
  echo "API base: $VITE_API_BASE"
else
  echo "API base: http://127.0.0.1:8000 (default)"
fi
echo
exec npm run dev
