#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEFAULT_PYTHON_BIN="/Library/Frameworks/Python.framework/Versions/3.12/bin/python3"
if [ ! -x "$DEFAULT_PYTHON_BIN" ]; then
  DEFAULT_PYTHON_BIN="python3"
fi
PYTHON_BIN="${PYTHON_BIN:-$DEFAULT_PYTHON_BIN}"
LOG_DIR="$PROJECT_DIR/reports/weekly-rule-review"
MONITOR_LOG_DIR="$PROJECT_DIR/reports/rule-monitor"
CRON_TAG="AIRulesEngineO weekly rules review"
MONITOR_CRON_TAG="AIRulesEngineO weekly continuous rule monitor"
CRON_LINE="0 2 * * 0 cd \"$PROJECT_DIR\" && if [ -f \"\$HOME/.airulesengineo.env\" ]; then . \"\$HOME/.airulesengineo.env\"; fi; $PYTHON_BIN scripts/weekly_rules_review.py >> \"$LOG_DIR/cron.log\" 2>&1 # $CRON_TAG"
MONITOR_CRON_LINE="30 2 * * 0 cd \"$PROJECT_DIR\" && if [ -f \"\$HOME/.airulesengineo.env\" ]; then . \"\$HOME/.airulesengineo.env\"; fi; $PYTHON_BIN scripts/continuous_rules_monitor.py >> \"$MONITOR_LOG_DIR/cron.log\" 2>&1 # $MONITOR_CRON_TAG"

mkdir -p "$LOG_DIR"
mkdir -p "$MONITOR_LOG_DIR"

tmp_existing="$(mktemp)"
tmp_new="$(mktemp)"
trap 'rm -f "$tmp_existing" "$tmp_new"' EXIT

crontab -l > "$tmp_existing" 2>/dev/null || true
grep -v "$CRON_TAG" "$tmp_existing" > "$tmp_new" || true
grep -v "$MONITOR_CRON_TAG" "$tmp_new" > "$tmp_existing" || true
grep -v '^CRON_TZ=America/Chicago$' "$tmp_existing" > "$tmp_new" || true

{
  cat "$tmp_new"
  printf '\nCRON_TZ=America/Chicago\n'
  printf '%s\n' "$CRON_LINE"
  printf '%s\n' "$MONITOR_CRON_LINE"
} | crontab -

echo "Installed AIRulesEngineO weekly rules review cron job."
echo "Schedule: every Sunday at 2:00 AM America/Chicago."
echo "Log: $LOG_DIR/cron.log"
echo "Installed AIRulesEngineO weekly continuous rule monitor cron job."
echo "Schedule: every Sunday at 2:30 AM America/Chicago."
echo "Word reports: $MONITOR_LOG_DIR"
echo "Log: $MONITOR_LOG_DIR/cron.log"
