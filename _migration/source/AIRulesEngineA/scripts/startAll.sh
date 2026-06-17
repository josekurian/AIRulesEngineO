#!/bin/bash
# startAll.sh — start the AIRulesEngineA API + frontend server in the background.
#
# Usage: ./scripts/startAll.sh [port]
#   port defaults to 8000.
#
# Logs:    logs/api.log
# PID file: .run/api.pid

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

PORT="${1:-8000}"
RUN_DIR="$ROOT_DIR/.run"
LOG_DIR="$ROOT_DIR/logs"
PID_FILE="$RUN_DIR/api.pid"
LOG_FILE="$LOG_DIR/api.log"

mkdir -p "$RUN_DIR" "$LOG_DIR"

# If already running, don't start a second copy.
if [ -f "$PID_FILE" ]; then
  EXISTING_PID="$(cat "$PID_FILE")"
  if kill -0 "$EXISTING_PID" 2>/dev/null; then
    echo "API server already running (PID $EXISTING_PID) at http://localhost:$PORT"
    exit 0
  else
    echo "Stale PID file found, removing."
    rm -f "$PID_FILE" || true
  fi
fi

# Set up the virtualenv if needed.
if [ ! -d ".venv" ]; then
  echo "Creating virtualenv..."
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

echo "Installing/updating dependencies..."
pip install -q -e .

echo "Starting API server on http://localhost:$PORT (logs: $LOG_FILE)"
nohup python3 -m uvicorn api.main:app --host 0.0.0.0 --port "$PORT" \
  > "$LOG_FILE" 2>&1 &

NEW_PID=$!
echo "$NEW_PID" > "$PID_FILE"

# Give it a moment to come up and report whether it succeeded.
sleep 2
if kill -0 "$NEW_PID" 2>/dev/null; then
  echo "API server started (PID $NEW_PID)."
else
  echo "API server failed to start — check $LOG_FILE for details." >&2
  rm -f "$PID_FILE" || true
  exit 1
fi
