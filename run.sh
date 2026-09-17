#!/usr/bin/env bash
# PrimeStone Property Solutions — start backend + frontend in two terminals
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_CMD="cd \"$ROOT/backend\" && bash \"$ROOT/scripts/_run-backend.sh\""
FRONTEND_CMD="cd \"$ROOT/frontend\" && bash \"$ROOT/scripts/_run-frontend.sh\""

echo
echo "  PrimeStone Property Solutions — starting API + frontend"
echo "  Backend:  http://127.0.0.1:8000"
echo "  Frontend: http://localhost:5173"
echo

open_two_terminals() {
  if command -v wt >/dev/null 2>&1; then
    # Windows Terminal (Git Bash / WSL host)
    wt -w 0 new-tab --title "PrimeStone Backend" bash -lc "$BACKEND_CMD; exec bash" \; \
      new-tab --title "PrimeStone Frontend" bash -lc "$FRONTEND_CMD; exec bash"
    return 0
  fi

  if [[ "${OSTYPE:-}" == darwin* ]] && command -v osascript >/dev/null 2>&1; then
    osascript <<EOF
tell application "Terminal"
  do script "bash -lc $(printf %q "$BACKEND_CMD")"
  do script "bash -lc $(printf %q "$FRONTEND_CMD")"
  activate
end tell
EOF
    return 0
  fi

  if command -v gnome-terminal >/dev/null 2>&1; then
    gnome-terminal --title="PrimeStone Backend" -- bash -lc "$BACKEND_CMD; exec bash" &
    gnome-terminal --title="PrimeStone Frontend" -- bash -lc "$FRONTEND_CMD; exec bash" &
    return 0
  fi

  if command -v konsole >/dev/null 2>&1; then
    konsole -e bash -lc "$BACKEND_CMD; exec bash" &
    konsole -e bash -lc "$FRONTEND_CMD; exec bash" &
    return 0
  fi

  if command -v x-terminal-emulator >/dev/null 2>&1; then
    x-terminal-emulator -T "PrimeStone Backend" -e bash -lc "$BACKEND_CMD; exec bash" &
    x-terminal-emulator -T "PrimeStone Frontend" -e bash -lc "$FRONTEND_CMD; exec bash" &
    return 0
  fi

  if command -v cmd.exe >/dev/null 2>&1; then
    # Git Bash on Windows without Windows Terminal
    cmd.exe //c start "PrimeStone Backend" cmd //k "cd /d \"$ROOT\\backend\" && call \"$ROOT\\scripts\\_run-backend.bat\""
    sleep 1
    cmd.exe //c start "PrimeStone Frontend" cmd //k "cd /d \"$ROOT\\frontend\" && call \"$ROOT\\scripts\\_run-frontend.bat\""
    return 0
  fi

  return 1
}

if open_two_terminals; then
  echo "  Launched two terminals. Close those windows to stop the servers."
  echo
  exit 0
fi

echo "  No GUI terminal launcher found — running both in this shell (Ctrl+C stops both)."
echo
bash -lc "$BACKEND_CMD" &
BACKEND_PID=$!
sleep 1
bash -lc "$FRONTEND_CMD" &
FRONTEND_PID=$!

cleanup() {
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

wait
