#!/bin/bash
# testAll.sh — run the full AIRulesEngineA test suite.
#
# Usage: ./scripts/testAll.sh [pytest-args...]
#   e.g. ./scripts/testAll.sh -k urf -v

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -d ".venv" ]; then
  echo "Creating virtualenv..."
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source .venv/bin/activate

pip install -q -e .
pip install -q -r requirements-dev.txt 2>/dev/null || true

if [ "$#" -gt 0 ]; then
  python -m pytest "$@"
else
  python -m pytest -q
fi
