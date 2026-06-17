# Continuous Rule Monitoring

AIRulesEngineO now includes a continuous rule monitoring framework for finding broken, stale, noisy, or weakly sourced rules before agents rely on them.

## What It Does

- Reviews every Universal Rule Format rule in the catalog.
- Scores rule health as `healthy`, `needs_review`, `stale`, or `broken`.
- Uses audit history to flag rules that never fire or receive repeated overrides.
- Tracks current research sources for OpenAITuning, SecurityTuning, agent, token, and enterprise automation domains.
- Creates reviewable improvement proposals with evidence links and expected impact.
- Records monitor runs in the audit log as `catalog_operation` events.
- Resolves older migrated rules against governed domain/provider evidence when a rule lacks a direct documentation URL, so `needs_review` only means actionable evidence is still missing.

## Research Sources

The initial monitor source set is intentionally authoritative and low-noise:

- OpenAI latest model and agent orchestration guidance: `https://developers.openai.com/api/docs/guides/latest-model.md`
- NIST AI RMF Generative AI Profile: `https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence`
- NIST Cybersecurity Framework 2.0: `https://www.nist.gov/cyberframework`
- OWASP Top 10 for LLM Applications 2025: `https://owasp.org/www-project-top-10-for-large-language-model-applications/`
- CSA AI Controls Matrix: `https://cloudsecurityalliance.org/artifacts/ai-controls-matrix`

Rules should still carry direct citations whenever possible. When legacy rules do not, the monitor uses a controlled fallback map by domain and provider:

- Token rules: official model documentation for the named provider, with OpenAI latest model guidance as the universal fallback.
- Agent and OpenAITuning rules: official OpenAI agent and model guidance.
- SecurityTuning rules: NIST AI RMF Generative AI Profile, NIST CSF 2.0, OWASP LLM Top 10, or CSA AI Controls Matrix based on rule category.
- Enterprise automation rules: NIST CSF 2.0 governance evidence.
- Workforce skill rules: NIST AI Risk Management Framework evidence.

## API Workflow

Run the monitor:

```bash
curl -X POST http://127.0.0.1:8061/rules/review/run
```

Review health:

```bash
curl http://127.0.0.1:8061/rules/health
```

Review current research:

```bash
curl http://127.0.0.1:8061/rules/research-updates
```

Review proposed fixes:

```bash
curl http://127.0.0.1:8061/rules/proposals
```

Approve or reject a proposal:

```bash
curl -X POST http://127.0.0.1:8061/rules/proposals/{proposal_id}/decision \
  -H "Content-Type: application/json" \
  -d '{"status":"approved","decided_by":"reviewer@example.com","reason":"Source verified."}'
```

## Operator Workflow

Use the Workbench `Rule Monitor` page for a nontechnical review loop:

1. Run the monitor.
2. Read the research updates.
3. Inspect health findings by domain and status.
4. Review proposals before changing production rules.
5. Use the audit log to confirm the monitor ran and captured evidence.

## Scheduled Report Workflow

Generate JSON, Markdown, and a dated Word report:

```bash
python3 scripts/continuous_rules_monitor.py
```

Reports are written under `reports/rule-monitor/`. Word reports use a dated name such as `AIRulesEngineO-Rule-Monitor-2026-06-14-0230.docx`. The script is safe for cron or another scheduler because it does not mutate the catalog.

Install the weekly schedule:

```bash
scripts/install_weekly_rules_review_cron.sh
```

The installer schedules the continuous monitor for every Sunday at 2:30 AM Central time, after the weekly rules review job.

## Improvement Loop

Use this cadence for continuous improvement:

- Daily or per-release: run `/rules/review/run` and inspect broken/stale findings.
- Weekly: run `scripts/weekly_rules_review.py` for AI-assisted source review and candidate catalog updates.
- Monthly: refresh research source mappings against new OpenAI, NIST, OWASP, CSA, ISO, SOC 2, and regulatory guidance.
- Before agent rollout: require zero broken, stale, and needs-review rules, plus approved proposals for high-impact OpenAITuning and SecurityTuning changes.
