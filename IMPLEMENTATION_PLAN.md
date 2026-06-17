# AIRulesEngineO Implementation Plan

## Objective

Recreate `/Users/josekurian/AnthropicTemplate/AIRulesEngineA` as an OpenAI-first, extensible rule engine in `/Users/josekurian/AIRulesEngineO`, preserving the working deterministic rules foundation while modernizing the agent layer, schema contracts, observability, testing, and future expansion model.

## Source Evaluation Summary

The Claude-built source project is a working Python rules platform with:

- A deterministic `RulesEngine` core that evaluates registered rule sets against typed context objects.
- Four rule domains represented in the executable catalog:
  - `token`: 144 rules
  - `agent`: 215 rules
  - `enterprise-automation`: 100 rules
  - `workforce-skill`: 100 rules
- A generated `universal_rules.json` catalog with 559 executable Universal Rule Format rules.
- FastAPI endpoints for evaluation, catalog inspection, overrides, self-tests, URF evaluation, and agent reports.
- A Claude-specific supervisor/specialist layer under `rules_engine/agents`.
- A static browser UI and Docker/script helpers.
- A strong regression suite: 717 tests pass under Python 3.12.

The source is a good baseline, but it should not be copied blindly. It mixes deterministic evaluation, generated rule catalogs, provider-specific assumptions, API routes, static UI, and Claude orchestration in one repo. AIRulesEngineO should keep the deterministic rule engine as the trusted execution layer, then add OpenAI-native orchestration around it.

## Key Risks To Address

1. Claude-specific agent loop
   The current `BaseAgent` is built directly around Anthropic messages and tool-use blocks. AIRulesEngineO should replace this with OpenAI Responses API or Agents SDK patterns.

2. Catalog source-of-truth ambiguity
   The Markdown/DOCX catalog contains descriptive rule material, while the generated JSON catalog is executable and uses the normalized operator set. AIRulesEngineO should make the JSON catalog plus schema validation the runtime source of truth, with Markdown/DOCX treated as source documentation or import material.

3. Hard-coded provider and model facts
   Provider model names, cost thresholds, token rules, and routing guidance change over time. AIRulesEngineO should isolate provider facts into versioned data files and documented update workflows.

4. Large future tool surface
   As more rule domains and tools are added, loading every tool into every agent context will waste tokens and reduce reliability. AIRulesEngineO should support deferred tool loading, domain routing, and narrow specialist contracts.

5. Observability and audit depth
   The source stores nested tool-call traces, but AIRulesEngineO should formalize run IDs, rule decision traces, model usage, cost/latency metrics, approvals, and reproducible audit logs.

## OpenAI Design Principles

Use these as implementation constraints:

- Prefer the Responses API for model calls that need reasoning, tool calling, or multi-turn state.
- Use the Agents SDK when the server owns orchestration, tool execution, handoffs, approvals, state, and tracing.
- Use Structured Outputs instead of prompt-only JSON instructions for reports, rule translations, remediation plans, and import validation.
- Put stable prompt and policy content first and dynamic request context last to improve prompt caching.
- Use hosted tools where they fit, and custom function tools for local rule evaluation, catalog search, override management, and enterprise workflow side effects.
- Keep tool descriptions explicit: what the tool does, when to use it, required inputs, side effects, retry safety, and failure modes.
- Use guardrails and human review gates for risky changes such as approving automation, changing rule severities, or applying enterprise remediations.
- Add tracing and evals early, before expanding agent behavior.

## Target Architecture

AIRulesEngineO should be organized around six layers:

1. `rules_core`
   Deterministic rule models, result objects, evaluator, registry, rule scoring, and override application.

2. `catalogs`
   Versioned URF catalogs, importers, migration scripts, validation reports, and normalized provider facts.

3. `domains`
   Domain packages for token, agent, enterprise automation, workforce skill, governance, security, compliance, cost, and future vertical rules.

4. `api`
   FastAPI service with stable REST contracts, OpenAPI schemas, streaming endpoints where useful, and compatibility routes for migrated clients.

5. `ai`
   OpenAI-native orchestration using Responses API first, then Agents SDK for supervisor/specialist workflows, tracing, handoffs, guardrails, and structured reports.

6. `apps`
   Admin UI, rule explorer, testing dashboard, override workflow, evaluation reports, and future MCP/connector surfaces.

## Phase 0: Baseline Capture And Migration Inventory

Goal: preserve known-good behavior before rewriting.

Tasks:

- Copy the source project into a temporary migration branch or staging folder, excluding `.venv`, `__pycache__`, `.pytest_cache`, logs, and generated package metadata.
- Preserve the following as migration inputs:
  - `rules_engine/core`
  - `rules_engine/rulesets`
  - `docs/tuning/rules/latest/universal_rules.json`
  - `docs/tuning/rules/latest/translation_report.md`
  - `docs/tuning/rules/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.md`
  - `/Users/josekurian/AIRulesEngine/docs/tuning/rules/latest/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.docx`
  - tests and examples
- Record source metrics:
  - 559 URF rules
  - 14 normalized URF operators
  - 717 passing tests
- Create an initial `CHANGELOG.md`, `docs/architecture.md`, and `docs/migration/source-inventory.md`.

Exit criteria:

- AIRulesEngineO has a clean repository scaffold.
- Source behavior is documented and reproducible.
- No Claude-specific code is required to run deterministic rule tests.

## Phase 1: Clean Core Rebuild

Goal: rebuild the deterministic engine as a small, stable package.

Tasks:

- Implement typed core models:
  - `Rule`
  - `RuleAction`
  - `RuleViolation`
  - `RuleSetResult`
  - `EngineReport`
  - `BaseRuleSet`
  - `RulesEngine`
- Preserve non-crashing rule evaluation behavior, but add structured error records instead of silently hiding condition failures.
- Split runtime concerns:
  - pure evaluation
  - registry loading
  - overrides
  - reporting
  - serialization
- Add compatibility tests migrated from the existing test suite.
- Add benchmark tests for rule throughput and catalog loading.

Exit criteria:

- Core engine runs without FastAPI or AI dependencies.
- Existing deterministic rule behavior is preserved.
- Tests cover rule pass, violation, disabled rules, failed conditions, score calculation, and multi-ruleset evaluation.

## Phase 2: Universal Rule Format As First-Class Runtime

Goal: make URF the portable, versioned contract.

Tasks:

- Move URF schema to a dedicated package, for example `rules_engine/catalogs/urf`.
- Treat `universal_rules.json` as the executable source of truth.
- Add strict schema validation with Pydantic.
- Add catalog metadata:
  - catalog version
  - generated date
  - source documents
  - source commit/hash
  - rule count by domain
  - supported operator set
- Add import pipelines for Markdown/DOCX source material, but require normalization into JSON before execution.
- Add migration checks for unsupported operators found in source documents.
- Add catalog diff tooling:
  - added rules
  - removed rules
  - changed severity
  - changed condition
  - changed remediation
  - changed governance metadata

Exit criteria:

- URF validation fails fast on malformed catalogs.
- URF evaluation supports all current executable operators.
- Catalog import can distinguish draft/source rules from production executable rules.

## Phase 3: OpenAI-Native Agent Layer

Goal: replace Claude-specific orchestration with OpenAI-native agents.

Tasks:

- Create an OpenAI adapter around the Responses API for single-call and tool-calling flows.
- Define function tools for:
  - `evaluate_rules`
  - `evaluate_urf_catalog`
  - `list_rulesets`
  - `search_rules`
  - `explain_rule`
  - `recommend_remediation`
  - `compare_catalog_versions`
  - `validate_catalog`
- Use Structured Outputs for:
  - supervisor reports
  - specialist findings
  - remediation plans
  - catalog translation reports
  - risk summaries
- Introduce specialist roles:
  - Token Optimization Specialist
  - Agent Tuning Specialist
  - Enterprise Automation Governance Specialist
  - Workforce Skill Specialist
  - Rule Catalog Migration Specialist
  - Compliance/Audit Specialist
- Use the Agents SDK when multi-specialist handoffs, tracing, guardrails, or human approvals become necessary.
- Add model configuration:
  - default high-capability model: `gpt-5.5`
  - lower-cost classification/routing model option
  - configurable `reasoning.effort`
  - configurable `text.verbosity`
  - prompt cache keys for stable rule catalog instructions

Exit criteria:

- OpenAI agent reports can call the deterministic rule engine as tools.
- Agent outputs are schema-validated.
- Tool-call traces include run ID, inputs, outputs, model, token usage, and decision path.

## Phase 4: API Modernization

Goal: expose stable, future-proof service contracts.

Tasks:

- Rebuild FastAPI routes around explicit domain boundaries:
  - `/health`
  - `/catalogs`
  - `/catalogs/{id}/rules`
  - `/evaluate`
  - `/evaluate/urf`
  - `/agents/evaluate`
  - `/agents/{domain}/evaluate`
  - `/overrides`
  - `/self-tests`
  - `/benchmarks`
  - `/audit/runs`
- Add request/response schema versioning.
- Add consistent error envelopes.
- Add idempotency keys for mutation routes.
- Add authentication hooks, even if local development starts unauthenticated.
- Keep legacy-compatible routes only where needed for migration.

Exit criteria:

- OpenAPI schema is clean and generated from typed models.
- All routes have contract tests.
- Mutation routes are auditable and idempotent.

## Phase 5: Observability, Audit, And Governance

Goal: make every decision traceable.

Tasks:

- Add structured run records:
  - run ID
  - request facts
  - selected rules
  - skipped rules
  - violations
  - pass/fail counts
  - tool calls
  - model usage
  - latency
  - cost estimate
  - override state
  - approval state
- Add tracing for OpenAI agent workflows.
- Add audit log persistence using a replaceable storage interface.
- Add guardrails for:
  - rule override changes
  - severity changes
  - automation enablement
  - enterprise remediation actions
  - workforce recommendations with HR impact
- Add human approval checkpoints for high-impact actions.

Exit criteria:

- A user can reproduce why a rule fired.
- A reviewer can inspect who changed a rule, when, and why.
- Agent-generated recommendations are separated from deterministic findings.

## Phase 6: UI And Operator Workbench

Goal: provide a usable admin and evaluation interface.

Tasks:

- Build a rule explorer:
  - filters by domain, provider, severity, category, tags
  - rule detail view
  - condition tree view
  - remediation view
  - governance metadata view
- Build an evaluation workbench:
  - input facts editor
  - sample contexts
  - rule hit explanations
  - comparison across providers/models
- Build an override workflow:
  - propose patch
  - validate patch
  - preview affected rules
  - approve/reject
  - audit trail
- Build an agent report view:
  - deterministic findings
  - AI summary
  - tool-call trace
  - model usage
  - next actions

Exit criteria:

- Non-technical users can inspect rules and run evaluations.
- Technical users can validate catalog changes before promoting them.

## Phase 7: Expansion Framework

Goal: make new domains and providers easy to add.

Tasks:

- Create a domain plugin pattern:
  - context schema
  - facts extractor
  - rule catalog
  - evaluator adapter
  - self-test scenarios
  - report renderer
- Add provider data packs for changing model facts, pricing assumptions, routing capabilities, and feature support.
- Add catalog generation templates.
- Add CI checks for:
  - schema validity
  - duplicate rule IDs
  - unsupported operators
  - missing remediation
  - missing tests
  - changed high-severity rules
- Add eval datasets for agent report quality and remediation correctness.

Exit criteria:

- A new rule domain can be added without editing the core engine.
- Provider updates are data changes, not code rewrites.

## Phase 8: Production Hardening

Goal: prepare for hosted or enterprise deployment.

Tasks:

- Add Docker and deployment profiles.
- Add database-backed persistence for catalogs, overrides, audit logs, and evaluation runs.
- Add role-based access controls.
- Add secrets management.
- Add rate limits and request size limits.
- Add background jobs for long catalog validation or batch evaluation.
- Add backup/export tools.
- Add release process and migration scripts.

Exit criteria:

- AIRulesEngineO can run locally, in Docker, and in a server environment.
- Rule catalogs and overrides are durable.
- Production deployment has a clear operational checklist.

## Recommended Initial Build Order

1. Scaffold clean Python package, dependency management, linting, tests, and docs.
2. Port deterministic core and existing rule sets.
3. Port URF schema, executable catalog, and evaluator.
4. Restore FastAPI deterministic endpoints.
5. Add OpenAI Responses API agent adapter with structured reports.
6. Add Agents SDK supervisor/specialist orchestration.
7. Add observability and audit persistence.
8. Add UI workbench.
9. Add plugin/data-pack system for future rule domains.

## Do Not Carry Forward Unchanged

- Anthropic-specific `BaseAgent` implementation.
- Hard-coded Claude model defaults.
- Generated caches, `.venv`, logs, `__pycache__`, pytest cache, and package egg-info.
- Markdown catalog operators that are not normalized into the executable URF operator set.
- Static UI as the long-term admin interface.

## What To Preserve

- Deterministic rule evaluation semantics.
- Existing passing tests as regression coverage.
- Existing 559-rule executable URF catalog.
- Self-test and benchmark philosophy.
- Provider/domain separation.
- Override concept, with stronger audit and approval controls.
- Tool-call trace concept, upgraded into OpenAI tracing and structured audit records.

## OpenAI Reference Sources

- GPT-5.5 guidance: https://developers.openai.com/api/docs/guides/latest-model.md
- Agents SDK: https://developers.openai.com/api/docs/guides/agents
- Tools and function/tool orchestration: https://developers.openai.com/api/docs/guides/tools
- Structured Outputs: https://developers.openai.com/api/docs/guides/structured-outputs
