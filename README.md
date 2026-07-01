# AIRulesEngineO

OpenAI-first rebuild of the AIRulesEngine rule evaluation platform.

This workspace has completed the foundational rebuild and the full optimization phase plan through Phase 11. The Claude-built source project is preserved under `_migration/source/AIRulesEngineA` for reference only. The new implementation lives at the repository root.

## Current Status

Core platform currently provides:

- Clean Python package metadata.
- Deterministic rule primitives.
- Ruleset evaluation.
- Engine orchestration.
- Registry lookup and filtering.
- Focused regression tests.

Catalog/runtime layer currently provides:

- First-class Universal Rule Format schema models.
- Executable catalog loading from `catalogs/urf/universal_rules.json`.
- Strict catalog validation.
- Catalog statistics.
- Declarative URF evaluation.
- Catalog diff utilities.

OpenAI integration layer currently provides:

- OpenAI Responses API adapter.
- Local function tools for deterministic catalog operations.
- Structured report schemas.
- AI report agent wrapper.
- Fake-client tests that require no API key.

API surface currently provides:

- FastAPI application factory.
- Versioned API schemas.
- Health, catalog, evaluation, agent, operations, override, approval, and audit routes.
- Authentication strategy comparison and caller introspection routes.
- Consistent error envelopes.
- Idempotency header documentation for POST routes.
- Request ID propagation through `X-Request-ID` response headers and error envelopes.
- API key, JWT bearer, and OAuth-style bearer authentication for governed write routes.
- Contract tests with dependency-injected fake AI agent.

Governance and audit layer currently provides:

- Audit run records for deterministic evaluations, agent reports, and governance checks.
- Process-local audit store with a storage-swappable interface.
- Guardrail policy checks for high-impact actions.
- `run_id` values on evaluation and agent responses.
- Audit run listing and detail routes.
- Governance guardrail check route.

Operational automation currently provides:

- Weekly AI rule maintenance agent for security, compliance, enterprise automation, OpenAITuning, and SecurityTuning rule review.
- Continuous weekly rule monitoring with health scoring, current research sources, improvement proposals, auditable monitor runs, and dated Word reports.
- Sunday 2:00 AM Central cron installer.
- Report-only default mode with optional validated catalog updates.

OpenAITuning domain currently provides:

- 45 deterministic OpenAI/Codex coding optimization rules.
- Checks for GPT-5.5 model baselines, Responses API state handling, reasoning budgets, Structured Outputs, prompt caching, tool/MCP policy, `AGENTS.md`, sandbox/approval posture, hooks, verification, observability, evals, rollout, and compaction.
- Additional cost controls for conversation summarization, response caching, RAG relevance filtering, batch-processing candidates, and query classification.
- Scanner-neutral `OpenAITuningContext` for config, prompt, trace, MCP, and enterprise rollout audits.
- A `recommend_codex_tuning_parameters` agent tool that returns model, reasoning, verbosity, token budget, prompt cache, tool search, compaction, and telemetry settings before Codex coding starts.

SecurityTuning domain currently provides:

- 40 deterministic AI automation security and GRC rules.
- Checks for prompt injection, untrusted content isolation, sensitive data redaction, external-agent trust, tool side effects, tenant isolation, evidence handling, audit trails, risk/control mapping, ISO 42001, NIST AI RMF, NIST CSF 2.0, SOC 2, EU AI Act readiness, AI supply chain, red-team testing, incident response, and continuous monitoring.
- Scanner-neutral `SecurityTuningContext` for AI SecurityEngine, GRC console, security automation, and external-agent audits.

Phase 0 preserved:

- Existing deterministic engine source and tests.
- The executable 639-rule Universal Rule Format catalog.
- External Enterprise AI Governance source DOCX/Markdown files.
- Baseline metrics and architecture notes for the OpenAI-native rebuild.

## Key Documents

- [Implementation Plan](/Users/josekurian/AIRulesEngineO/IMPLEMENTATION_PLAN.md)
- [Source Inventory](/Users/josekurian/AIRulesEngineO/docs/migration/source-inventory.md)
- [Architecture Direction](/Users/josekurian/AIRulesEngineO/docs/architecture.md)
- [Gap Analysis](/Users/josekurian/AIRulesEngineO/docs/gap-analysis.md)
- [OpenAITuning Domain](/Users/josekurian/AIRulesEngineO/docs/openai-tuning-domain.md)
- [SecurityTuning Domain](/Users/josekurian/AIRulesEngineO/docs/security-tuning-domain.md)
- [Codex Agent Tuning Integration](/Users/josekurian/AIRulesEngineO/docs/codex-agent-tuning-integration.md)
- [Continuous Rule Monitoring](/Users/josekurian/AIRulesEngineO/docs/continuous-rule-monitoring.md)
- [Weekly Rule Maintenance Agent](/Users/josekurian/AIRulesEngineO/docs/operations/weekly-rule-maintenance-agent.md)
- [Changelog](/Users/josekurian/AIRulesEngineO/CHANGELOG.md)

## Verification

Current root implementation:

```bash
python3 -m pytest tests -q
```

Run the weekly maintenance review manually:

```bash
python3 scripts/weekly_rules_review.py
```

Generate a continuous rule monitor report:

```bash
python3 scripts/continuous_rules_monitor.py
```

The monitor writes JSON, Markdown, and a dated `.docx` report under `reports/rule-monitor/`.

Install the Sunday 2:00 AM Central cron job:

```bash
scripts/install_weekly_rules_review_cron.sh
```

Expected result:

```text
131 passed
```

## API

Create the app from Python:

```python
from rules_engine.api import create_app

app = create_app()
```

Run locally with an ASGI server:

```bash
uvicorn rules_engine.api.app:app --reload
```

Phase 0 staged baseline:

```text
717 passed
```

## Optimization Status

Optimization service currently provides:

- Compatibility baseline generation for candidate prompt/ruleset upgrades.
- Optimization, validation, simulation, certification, and async job orchestration.
- Provider/model policy summaries, cache metadata, guardrail stages, memory metadata, and cost metadata.
- Final ruleset digests, prompt diffs, shadow comparison reports, and promotion readiness summaries.
- Capability registry generation for MCP/tool discovery.
- Runtime identity and enforcement views for scoped agent execution.
- Operations dashboard and rollout governance summaries for release control.
- Additive API endpoints for optimization capabilities, runtime identity, operations dashboards, and rollout governance.
- Phase-by-phase regression coverage through `tests/test_optimization_phase11.py`.

## Phase 0 Status

The source baseline from `/Users/josekurian/AnthropicTemplate/AIRulesEngineA` has been staged with caches, virtual environments, logs, and generated package metadata excluded.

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
