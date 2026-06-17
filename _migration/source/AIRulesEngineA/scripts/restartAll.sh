#!/bin/bash
# restartAll.sh — stop (if running) and start the AIRulesEngineA API server.
#
# Usage: ./scripts/restartAll.sh [port]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

"$SCRIPT_DIR/stopAll.sh"
sleep 1
"$SCRIPT_DIR/startAll.sh" "$@"
