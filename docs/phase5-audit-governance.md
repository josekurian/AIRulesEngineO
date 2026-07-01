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
- `SQLiteAuditStore`: durable local persistence option for deployments that need on-disk audit retention.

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
- `GET /overrides`
- `GET /overrides/{override_id}`
- `POST /overrides`
- `DELETE /overrides/{override_id}`
- `GET /approvals`
- `POST /approvals`
- `POST /approvals/{approval_id}/decision`
- `POST /governance/approvals/{approval_id}/approve`
- `POST /governance/approvals/{approval_id}/reject`

Evaluation and agent responses now include `run_id`.
Governance routes also emit audit records for override creation/revocation and approval creation/decision.

## Verification

Run:

```bash
python3 -m pytest tests -q
```

Expected:

```text
130 passed
```
