#!/bin/bash
# stopAll.sh — stop the AIRulesEngineA API server started by startAll.sh.

set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

RUN_DIR="$ROOT_DIR/.run"
PID_FILE="$RUN_DIR/api.pid"

STOPPED_ANY=0

if [ -f "$PID_FILE" ]; then
  PID="$(cat "$PID_FILE")"
  if kill -0 "$PID" 2>/dev/null; then
    echo "Stopping API server (PID $PID)..."
    kill "$PID" 2>/dev/null || true
    for _ in $(seq 1 10); do
      kill -0 "$PID" 2>/dev/null || break
      sleep 0.5
    done
    if kill -0 "$PID" 2>/dev/null; then
      echo "Process $PID did not exit, sending SIGKILL."
      kill -9 "$PID" 2>/dev/null || true
    fi
    STOPPED_ANY=1
  else
    echo "PID file present but process $PID is not running."
  fi
  rm -f "$PID_FILE" || true
else
  echo "No PID file found ($PID_FILE)."
fi

# Fallback: catch any stray uvicorn processes for this app that weren't
# tracked by the PID file (e.g. started manually via start.sh).
STRAY_PIDS="$(pgrep -f "uvicorn api.main:app" 2>/dev/null || true)"
if [ -n "$STRAY_PIDS" ]; then
  echo "Stopping stray uvicorn process(es): $STRAY_PIDS"
  # shellcheck disable=SC2086
  kill $STRAY_PIDS 2>/dev/null || true
  STOPPED_ANY=1
fi

if [ "$STOPPED_ANY" -eq 1 ]; then
  echo "API server stopped."
else
  echo "API server was not running."
fi
