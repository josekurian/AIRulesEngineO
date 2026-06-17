# Changelog

## 0.6.0-weekly-maintenance - 2026-06-13

- Added weekly AI rule maintenance agent:
  - `rules_engine.ai.maintenance`
  - `WeeklyRuleMaintenanceAgent`
  - `MaintenanceReview`
- Added report-only weekly runner:
  - `scripts/weekly_rules_review.py`
- Added cron installer for Sunday 2:00 AM Central:
  - `scripts/install_weekly_rules_review_cron.sh`
- Added operations runbook:
  - `docs/operations/weekly-rule-maintenance-agent.md`
- Added regression tests for report-only and validated apply modes.
- Verification: `70 passed` from AIRulesEngineO root.

## 0.5.0-phase5 - 2026-06-12

- Added governance package:
  - `rules_engine.governance.audit`
  - `rules_engine.governance.guardrails`
- Added storage-swappable audit primitives:
  - `AuditRunRecord`
  - `AuditStore`
  - `InMemoryAuditStore`
- Added guardrail primitives:
  - `GuardrailPolicy`
  - `GuardrailDecision`
  - `GuardrailViolation`
- Added audit recording for:
  - `POST /evaluate`
  - `POST /evaluate/urf`
  - `POST /agents/evaluate`
  - `POST /agents/{domain}/evaluate`
  - `POST /governance/guardrails/check`
- Added `run_id` to deterministic evaluation and agent report responses.
- Added audit APIs:
  - `GET /audit/runs`
  - `GET /audit/runs/{run_id}`
- Added governance API:
  - `POST /governance/guardrails/check`
- Added Phase 5 tests in `tests/test_governance_phase5.py`.
- Verification: `59 passed` from AIRulesEngineO root.

## 0.4.0-phase4 - 2026-06-12

- Added FastAPI service package:
  - `rules_engine.api.app`
  - `rules_engine.api.schemas`
- Added `fastapi` runtime dependency.
- Added stable API version marker: `v1`.
- Added route surface:
  - `GET /health`
  - `GET /catalogs`
  - `GET /catalogs/{catalog_id}/rules`
  - `POST /evaluate`
  - `POST /evaluate/urf`
  - `POST /agents/evaluate`
  - `POST /agents/{domain}/evaluate`
  - `GET /overrides`
  - `GET /self-tests`
  - `GET /benchmarks`
  - `GET /audit/runs`
- Added consistent error envelope for HTTP and unhandled exceptions.
- Added idempotency header documentation for POST routes.
- Added dependency injection hooks for runtime catalog and report agent.
- Added API contract tests with fake AI-agent injection.
- Verification: `53 passed` from AIRulesEngineO root.

## 0.3.0-phase3 - 2026-06-12

- Added OpenAI-native AI orchestration package:
  - `rules_engine.ai.schemas`
  - `rules_engine.ai.tools`
  - `rules_engine.ai.openai_adapter`
  - `rules_engine.ai.agent`
  - `rules_engine.ai.prompts`
- Added `openai` runtime dependency.
- Added structured output schemas for AI-assisted reports:
  - `AgentReportRequest`
  - `AgentReport`
  - `AgentFinding`
  - `AgentReportSummary`
  - `ToolCallTrace`
- Added local function-tool registry for:
  - `evaluate_urf_catalog`
  - `list_rulesets`
  - `search_rules`
  - `explain_rule`
  - `validate_catalog`
  - `compare_catalog_versions`
  - `recommend_remediation`
- Added `OpenAIResponsesAdapter` with lazy OpenAI SDK import, function-call dispatch, structured output schema wiring, reasoning effort, verbosity, prompt cache key, and tool-call traces.
- Added `RuleEngineReportAgent` that produces schema-validated reports from OpenAI Structured Outputs.
- Added fake-client tests for Phase 3 so verification does not require an API key or network call.
- Verification: `45 passed` from AIRulesEngineO root.

## 0.2.0-phase2 - 2026-06-12

- Added Universal Rule Format runtime as a first-class package:
  - `rules_engine.catalogs.urf.schema`
  - `rules_engine.catalogs.urf.catalog`
  - `rules_engine.catalogs.urf.evaluator`
  - `rules_engine.catalogs.urf.diff`
- Added `pydantic` runtime dependency for strict catalog validation.
- Copied the executable 559-rule catalog to `catalogs/urf/universal_rules.json`.
- Added strict catalog integrity checks:
  - `rule_count` must match actual rules.
  - `universal_rule_id` values must be unique.
  - condition groups cannot contain both `all` and `any`.
  - severity values must be from the supported set.
- Added catalog statistics for rule count, enabled/disabled counts, type, provider, severity, and operator usage.
- Added declarative URF condition and rule evaluation.
- Added URF catalog filtering by provider, rule type, enabled state, severity, category, and tags.
- Added catalog diff utilities for added, removed, and changed rules.
- Added Phase 2 tests in `tests/test_urf_runtime.py`.
- Verification: `40 passed` from AIRulesEngineO root.

## 0.1.0-phase1 - 2026-06-12

- Created clean Python package scaffold for AIRulesEngineO.
- Added deterministic core modules:
  - `rules_engine.core.rule`
  - `rules_engine.core.result`
  - `rules_engine.core.ruleset`
  - `rules_engine.core.registry`
  - `rules_engine.core.engine`
- Preserved baseline deterministic behavior for:
  - rule evaluation
  - ruleset evaluation
  - engine orchestration
  - ruleset registry lookup and filtering
  - score calculation
  - disabled rules
  - non-crashing condition errors
- Added explicit `RuleEvaluationError` records so swallowed rule-condition failures are auditable.
- Added focused Phase 1 regression tests in `tests/test_core_engine.py`.
- Verification: `15 passed` from AIRulesEngineO root.

## 0.0.0-phase0 - 2026-06-12

- Created AIRulesEngineO Phase 0 implementation workspace.
- Added phased implementation plan.
- Staged Claude-built AIRulesEngineA source under `_migration/source/AIRulesEngineA`.
- Excluded runtime/generated artifacts from the staged source copy:
  - `.venv`
  - `__pycache__`
  - `.pytest_cache`
  - `.run`
  - `logs`
  - `*.egg-info`
  - `.DS_Store`
- Staged external Enterprise AI Governance catalog source files under `_migration/source/AIRulesEngine_docs`.
- Recorded baseline catalog metrics and OpenAI-first architecture direction.
- Verified the staged baseline with `717 passed` from `_migration/source/AIRulesEngineA`.
