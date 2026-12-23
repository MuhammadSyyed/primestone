#!/usr/bin/env bash
# PrimeStone Property Solutions — start UI + API from one FastAPI server
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo
echo "  PrimeStone Property Solutions — starting one app"
echo "  Open: http://127.0.0.1:8000"
echo

exec bash "$ROOT/scripts/_run-app.sh"
