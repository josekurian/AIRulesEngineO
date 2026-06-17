# Phase 5 Audit And Governance

## Purpose

Phase 5 makes AIRulesEngineO decisions traceable. Deterministic evaluations, AI report runs, and governance guardrail checks now create audit records with reproducible request/response context.

## Audit Records

Audit records are represented by `AuditRunRecord`.

Captured fields include:

- `run_id`
- `kind`
- `status`
- `created_at`
- `completed_at`
- `idempotency_key`
- `request`
- `response`
- `selected_rules`
- `skipped_rules`
- `violations`
- `tool_calls`
- `model_usage`
- `latency_ms`
- `cost_estimate`
- `override_state`
- `approval_state`
- `error`

## Storage

Phase 5 includes:

- `AuditStore`: abstract persistence interface.
- `InMemoryAuditStore`: process-local implementation for local development and tests.

The interface is intentionally storage-swappable for future database-backed persistence.

## Guardrails

`GuardrailPolicy` currently checks high-impact actions:

- `change_rule_severity`
- `disable_rule`
- `enable_automation`
- `apply_enterprise_remediation`
- `workforce_hr_recommendation`

Critical guardrail violations mark an action as not allowed and approval-required.

## API

New or enhanced routes:

- `POST /evaluate`
- `POST /evaluate/urf`
- `POST /agents/evaluate`
- `POST /agents/{domain}/evaluate`
- `GET /audit/runs`
- `GET /audit/runs/{run_id}`
- `POST /governance/guardrails/check`

Evaluation and agent responses now include `run_id`.

## Verification

Run:

```bash
python3 -m pytest tests -q
```

Expected:

```text
121 passed
```
