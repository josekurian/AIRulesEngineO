#!/bin/bash
# Starts the AIRulesEngineA combined API + frontend server on http://localhost:8000
set -e
cd "$(dirname "${BASH_SOURCE[0]}")"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi
source .venv/bin/activate

pip install -q -e .

echo "Starting server at http://localhost:8000 (Ctrl+C to stop)"
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
