# AIRulesEngineO Compatibility and Conflict Register

## Purpose

This register implements Phase 0 from the final optimization plan. It freezes the compatibility rules AIRulesEngineO must preserve while adding shared optimization APIs for AIAgentFactory and future governed runtimes.

## Source Documents

- `/Users/josekurian/AIAgentFactory/docs/AIRulesEngineO_Optimization_Implementation_Plan.docx`
- `/Users/josekurian/AIAgentFactory/optimization/Claude_Validated_AIAgentFactory_Shared_Optimization_Implementation_Plan.docx`

## Stable Interfaces

| Interface | Artifact | Compatibility rule |
| --- | --- | --- |
| URF catalog runtime | `rules_engine.catalogs.urf` | `universal_rules.json` remains the executable source of truth. Markdown and DOCX inputs are import or documentation sources only. |
| Deterministic evaluation | `/evaluate/urf` | Optimization routes call the existing evaluator instead of replacing it. |
| Catalog browsing | `/catalogs`, `/catalogs/{catalog_id}/rules`, `/api/urf/catalog` | Catalog IDs, rule IDs, filters, and URF rule fields remain stable and additive. |
| Claude-compatible migration routes | `/api/*` | Compatibility routes remain available while new optimization contracts are introduced under `/optimization/*`. |
| Audit and idempotency | `rules_engine.governance.audit` | Mutating or evidence-producing operations use audit records and `Idempotency-Key` where applicable. |
| Governance | `/overrides`, `/approvals`, `/governance/guardrails/check` | Prompt text cannot bypass overrides, approvals, guardrails, or required human review. |

## Conflict Register

| Conflict area | Risk | Required control | Phase |
| --- | --- | --- | --- |
| Prompt enforcement | Prompt instructions may claim approval, tool, memory, deployment, or security access that runtime policy has not granted. | Emit obligations, approval requirements, and required tests as machine-readable metadata outside prompt text. | 1, 4 |
| Cache reuse | Optimization output may be reused across tenants or stale policy hashes. | Cache scope must include tenant, app, ruleset hash, security policy hash, memory policy hash, tool surface, data classes, and TTL. | 1, 2 |
| API compatibility | Existing callers may break if route behavior or response fields are replaced. | Use additive `/optimization/*` routes and preserve existing evaluation/catalog contracts. | 0, 1 |
| Production promotion | A prompt package may be promoted without eval, simulation, approval, or rollback evidence. | Return required tests and certification metadata in every optimization response. | 1, 6.5, 7 |
| Agent identity | Prompt text may ask for tools or memory scopes not granted by runtime identity. | Future signed identity tokens must be enforced by MCP/runtime layers independently of prompt content. | 9 |
| Feedback learning | Raw production feedback may leak into memory or fine-tuning data. | Require redaction, consent, tenant isolation, review status, lineage, and approval before learning use. | 11 |

## Migration Gates

- No existing evaluator or compatibility route is replaced by optimization routes.
- Every optimization response includes `catalog_version` and `ruleset_hash`.
- Every optimization operation emits `trace_id`, `telemetry_refs`, `validation_result`, and `audit_report`.
- Critical matched rules produce required tests and approval requirements.
- Certification blocks when selected rules still produce findings.
- Future cache, memory, feedback, and identity records must include tenant/app and policy-hash boundaries.

## Phase 0 Runtime Endpoint

The runtime exposes this baseline through:

- `GET /optimization/compatibility-baseline`

Downstream systems should use the endpoint to verify the current stable interface list, conflict controls, source documents, and migration gates before integrating with Phase 1 optimization operations.
