# AIRulesEngineO Architecture Direction

## Purpose

AIRulesEngineO will recreate the working AIRulesEngineA platform with an OpenAI-native architecture. The deterministic rule engine remains the trusted execution layer, while AI-assisted routing, explanation, remediation planning, and catalog maintenance move to OpenAI Responses API and Agents SDK patterns.

## Layered Target

1. Core rule engine
   Deterministic rule models, evaluators, scoring, result objects, registries, and overrides.

2. Catalog runtime
   Versioned Universal Rule Format schemas, executable JSON catalogs, validators, importers, and diff tooling.

3. Domain packages
   Token optimization, agent tuning, enterprise automation, workforce skill, governance, compliance, and future rule domains.

4. API service
   FastAPI contracts for catalog inspection, deterministic evaluation, URF evaluation, overrides, self-tests, benchmarks, audit access, and scoped API authentication.

5. OpenAI AI layer
   Responses API for model calls and tool use; Agents SDK for supervisor/specialist workflows, handoffs, guardrails, tracing, and state management.

6. Operator workbench
   Rule explorer, evaluation runner, override workflow, audit view, and agent report viewer.

## Design Constraints

- The executable JSON catalog is the runtime source of truth.
- Markdown and DOCX catalogs are import/source materials, not direct runtime inputs.
- Deterministic findings and AI-generated recommendations must remain distinguishable.
- Rule evaluation must be reproducible from stored facts, catalog version, overrides, and run metadata.
- Provider facts and model assumptions should be data packs so they can be updated without core engine rewrites.
- High-impact override and automation changes require audit records and future human approval gates.

## OpenAI Integration Direction

- Use `gpt-5.5` as the default high-capability model for complex agentic and tool-heavy workflows.
- Use the Responses API for reasoning, tool calling, structured outputs, and state handling.
- Use Structured Outputs for reports, remediation plans, catalog translation reports, and validation summaries.
- Use Agents SDK when workflows require multiple specialists, handoffs, guardrails, human review, durable state, or trace inspection.
- Keep tool descriptions explicit and narrow.
- Use prompt caching patterns by keeping stable policy/catalog instructions before dynamic request facts.

## Migration Stance

AIRulesEngineA is preserved as a baseline, not adopted as the final structure. Phase 1 should port only the deterministic core behavior needed for a clean foundation.

## Phase 1 Implemented Core

The Phase 1 root package now contains the deterministic foundation:

- `Rule`, `RuleAction`, `Severity`, and severity weights.
- `RuleViolation`, `RuleEvaluationError`, `RuleSetResult`, and `EngineReport`.
- `BaseRuleSet` with helper methods for rule lookup, enable/disable, severity, category, and tag filtering.
- `RuleSetRegistry` for class-level ruleset registration and discovery.
- `RulesEngine` for multi-ruleset evaluation and single-ruleset evaluation.

Compatibility behavior preserved:

- A rule condition returns `True` when violated.
- A rule condition exception does not crash evaluation.
- Ruleset-level exceptions do not crash the full engine.
- Empty engines and empty rulesets score `100.0`.
- Scores are weighted by severity and capped at `0.0`.

AIRulesEngineO improvement:

- Condition exceptions are now available as structured `RuleEvaluationError` records on `RuleSetResult`, while still counting as non-violations for compatibility with the source engine.

## Phase 2 Implemented URF Runtime

The Universal Rule Format is now a first-class runtime package under `rules_engine.catalogs.urf`.

Implemented modules:

- `schema.py`: strict Pydantic models for condition trees, actions, remediation, telemetry, governance, runtime metadata, rules, and catalogs.
- `catalog.py`: default catalog loading, validation helper, filterable `URFCatalog`, and catalog statistics.
- `evaluator.py`: declarative condition evaluation, rule evaluation, THEN/ELSE action interpretation, findings, and evaluation results.
- `diff.py`: catalog diff support for added, removed, and changed rules.

Executable catalog path:

- `catalogs/urf/universal_rules.json`

Phase 2 makes the JSON catalog the runtime source of truth. Markdown and DOCX source materials remain staged as migration/import references.

Validation rules currently enforced:

- `rule_count` must equal the number of rules.
- `universal_rule_id` must be unique.
- condition groups may use `all` or `any`, not both.
- severity must be one of `critical`, `warning`, `optimization`, or `info`.
- unsupported condition operators fail schema validation.

The default catalog currently validates with:

- `559` rules
- `559` enabled rules
- `14` supported operators
- `40` root tests passing

## Phase 3 Implemented OpenAI AI Layer

Phase 3 adds an OpenAI-native AI package under `rules_engine.ai`.

Implemented modules:

- `schemas.py`: Pydantic contracts for request input, structured report output, findings, summaries, and tool-call traces.
- `tools.py`: local function-tool registry for catalog evaluation, catalog search, rule explanation, catalog validation, catalog comparison, and remediation lookup.
- `openai_adapter.py`: Responses API adapter with lazy OpenAI SDK import, function-call dispatch, Structured Outputs schema wiring, reasoning effort, verbosity, prompt cache key, and trace capture.
- `agent.py`: `RuleEngineReportAgent`, a report agent that asks OpenAI to use local deterministic tools and return an `AgentReport`.
- `prompts.py`: stable report instructions, intentionally kept separate from dynamic request facts for prompt-cache-friendly request construction.

Phase 3 design boundaries:

- Deterministic evaluation remains the source of truth.
- AI reports must cite deterministic tool results separately from AI prioritization or wording.
- Tests use fake OpenAI clients; no API key or network call is required for verification.
- The OpenAI SDK is lazy-loaded only when a real adapter call needs a real client.
- Agents SDK integration is intentionally deferred until Phase 3 grows into multi-specialist handoffs, guardrails, human approvals, or durable state.

OpenAI guidance applied:

- Use Responses API for reasoning, tool calling, structured output, and stateful workflows.
- Use function tools when the model needs to call local application logic.
- Use Structured Outputs instead of prompt-only JSON instructions for final reports.
- Keep stable instructions separate from dynamic request data to support prompt caching.

Current verification:

- `45` root tests passing

## Phase 4 Implemented API Surface

Phase 4 adds a FastAPI package under `rules_engine.api`.

Implemented modules:

- `schemas.py`: versioned API request/response models and error envelopes.
- `app.py`: application factory, route handlers, dependency hooks, and OpenAPI metadata.

Implemented routes:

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

Design details:

- The API uses `v1` response envelopes.
- URF evaluation is deterministic and does not require an OpenAI key.
- Agent routes use `RuleEngineReportAgent` by default and can be dependency-overridden in tests.
- HTTP errors and unhandled exceptions return a consistent `ErrorEnvelope`.
- POST routes document optional `Idempotency-Key` header support.
- Override persistence, approval routing, and audit records exist in the local API surface; durable audit storage beyond the in-memory default remains a later operational step.

Current verification:

- `53` root tests passing

## Phase 5 Implemented Audit And Governance

Phase 5 adds governance primitives under `rules_engine.governance`.

Implemented modules:

- `audit.py`: `AuditRunRecord`, `AuditStore`, `InMemoryAuditStore`, run IDs, run kinds, and run statuses.
- `guardrails.py`: `GuardrailPolicy`, `GuardrailDecision`, and `GuardrailViolation`.

Implemented API additions:

- `run_id` on deterministic evaluation responses.
- `run_id` on agent report responses.
- `GET /audit/runs`
- `GET /audit/runs/{run_id}`
- `POST /governance/guardrails/check`

Audit records currently capture:

- run ID
- run kind
- status
- timestamps
- idempotency key
- request snapshot
- response snapshot
- selected rules
- skipped rules
- violations/findings
- tool calls for agent reports
- latency
- approval state for governance actions

Guardrail checks currently identify high-impact actions that require approval:

- rule severity changes
- rule disabling
- high-risk automation enablement
- workforce recommendations with HR impact

Storage note:

- Phase 5 uses `InMemoryAuditStore` as the first adapter.
- The `AuditStore` interface is ready for database-backed persistence in a later production-hardening phase.

Current verification:

- `59` root tests passing

## Local Ollama Cost-Control Rules

Use local Ollama first for eligible internal backend work before paid hosted models.

| Purpose | Local model |
| --- | --- |
| Extraction, code, reasoning, mapping | `phi4:14b` |
| Summarization and synthesis | `llama3.1:latest` |
| Classification and fast routing | `llama3.2:3b` |
| Embeddings and local retrieval | `nomic-embed-text` |

Required rules:

- Read model names from shared environment configuration instead of hard-coding paid model names.
- Log provider, model, task type, route reason, and fallback reason in run metadata.
- Use paid hosted models only for approved customer-facing work, hosted tools, web/file search, large-context needs, or eval-proven quality gaps.
- Do not silently fallback from local to paid models; require an approved fallback rule or return a blocked state.
