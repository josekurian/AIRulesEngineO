# Weekly Rule Maintenance Agent

AIRulesEngineO includes a weekly maintenance agent that reviews the Universal Rule Format catalog for AI security, compliance, and enterprise AI automation updates.

## What It Does

- Loads and validates `catalogs/urf/universal_rules.json`.
- Reviews coverage for security guardrails, compliance controls, auditability, approvals, and agentic automation safety.
- Writes JSON and Markdown reports under `reports/weekly-rule-review/`.
- Runs the continuous rule monitor weekly and writes JSON, Markdown, and dated Word reports under `reports/rule-monitor/`.
- Optionally appends AI-proposed rules only after each rule validates against the URF schema.

By default the runner is report-only. Catalog changes require `--apply`.

## Manual Run

```bash
python3 scripts/weekly_rules_review.py
```

Apply validated proposed rules:

```bash
python3 scripts/weekly_rules_review.py --apply
```

For AI-assisted recommendations, make `OPENAI_API_KEY` available in the environment. If the API is unavailable, the runner produces a deterministic fallback report instead of failing the scheduled job.

## Cron Schedule

Install the weekly cron entry:

```bash
scripts/install_weekly_rules_review_cron.sh
```

The installer schedules the review for every Sunday at 2:00 AM Central time:

```cron
CRON_TZ=America/Chicago
0 2 * * 0 cd "/Users/josekurian/AIRulesEngineO" && if [ -f "$HOME/.airulesengineo.env" ]; then . "$HOME/.airulesengineo.env"; fi; python3 scripts/weekly_rules_review.py >> "/Users/josekurian/AIRulesEngineO/reports/weekly-rule-review/cron.log" 2>&1
30 2 * * 0 cd "/Users/josekurian/AIRulesEngineO" && if [ -f "$HOME/.airulesengineo.env" ]; then . "$HOME/.airulesengineo.env"; fi; python3 scripts/continuous_rules_monitor.py >> "/Users/josekurian/AIRulesEngineO/reports/rule-monitor/cron.log" 2>&1
```

Optional cron environment file:

```bash
printf 'OPENAI_API_KEY=your_key_here\n' > "$HOME/.airulesengineo.env"
chmod 600 "$HOME/.airulesengineo.env"
```

## Operating Model

Use the default report-only cron jobs for continuous review. The continuous monitor creates a dated `.docx` executive report each week. After reviewing a weekly maintenance report, run the maintenance command with `--apply` when proposed additions are acceptable for the catalog.
