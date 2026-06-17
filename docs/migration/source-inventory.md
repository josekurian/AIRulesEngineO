# Phase 0 Source Inventory

## Source Locations

Primary source project:

- `/Users/josekurian/AnthropicTemplate/AIRulesEngineA`

Additional user-referenced source catalog files:

- `/Users/josekurian/AIRulesEngine/docs/tuning/rules/latest/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.docx`
- `/Users/josekurian/AIRulesEngine/docs/tuning/rules/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.md`

Staged copies in AIRulesEngineO:

- `_migration/source/AIRulesEngineA`
- `_migration/source/AIRulesEngine_docs/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.docx`
- `_migration/source/AIRulesEngine_docs/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.md`

## Excluded From Staging

The migration copy excludes runtime and generated artifacts:

- `.venv`
- `__pycache__`
- `.pytest_cache`
- `.run`
- `logs`
- `*.egg-info`
- `.DS_Store`

## Preserved Source Areas

Core deterministic engine:

- `rules_engine/core/rule.py`
- `rules_engine/core/ruleset.py`
- `rules_engine/core/engine.py`
- `rules_engine/core/result.py`
- `rules_engine/core/registry.py`
- `rules_engine/core/selftest.py`
- `rules_engine/core/urf.py`
- `rules_engine/core/urf_evaluator.py`
- `rules_engine/core/facts.py`

Rule domains:

- `rules_engine/rulesets/token`
- `rules_engine/rulesets/agent`
- `rules_engine/rulesets/enterprise`
- `rules_engine/rulesets/workforce`

API and UI:

- `api`
- `static/index.html`

Tests and examples:

- `tests`
- `examples`

Catalog and conversion material:

- `docs/tuning/rules/latest/universal_rules.json`
- `docs/tuning/rules/latest/translation_report.md`
- `docs/tuning/rules/Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.md`
- `docs/UNIVERSAL_FORMAT.md`
- `docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`

Claude-specific agent source preserved only for migration reference:

- `rules_engine/agents`
- `docs/AGENTS.md`

## Baseline Metrics

Existing source test result:

- `717 passed`
- Python version used for verification: `3.12.0`
- Test command: `python3 -m pytest tests -q`
- Verification location: `_migration/source/AIRulesEngineA`
- Verification result after staging: `717 passed`

Executable URF catalog:

- Catalog path: `_migration/source/AIRulesEngineA/docs/tuning/rules/latest/universal_rules.json`
- Declared rule count: `559`
- Actual rule count: `559`

Rule counts by type:

- `token`: `144`
- `agent`: `215`
- `enterprise-automation`: `100`
- `workforce-skill`: `100`

Provider/family count:

- `11`

Supported executable operators:

- `contains`
- `contains_any`
- `equals`
- `greater_than`
- `greater_than_or_equal`
- `in`
- `is_false_or_missing`
- `is_true`
- `less_than`
- `less_than_or_equal`
- `not_contains`
- `not_contains_any`
- `not_equals`
- `not_in`

## Important Migration Notes

- The existing deterministic rule engine is stable and should be preserved behaviorally.
- The Claude-specific `rules_engine/agents` implementation should not become the AIRulesEngineO agent foundation.
- The executable JSON catalog should be treated as the runtime source of truth.
- Markdown/DOCX catalogs may contain draft or descriptive operators that are not executable until normalized.
- The staged source copy is read-only reference material for future phases unless a migration task explicitly needs to inspect or compare it.

## Phase 0 Exit Criteria

- Clean AIRulesEngineO workspace scaffold exists.
- Source project is staged with generated/runtime artifacts excluded.
- User-referenced Enterprise AI Governance DOCX/Markdown files are staged.
- Baseline metrics and rule catalog facts are documented.
- Phase 1 can begin with a clean deterministic core rebuild.

## Phase 2 Runtime Catalog

The executable catalog copied from the staged source now lives at:

- `catalogs/urf/universal_rules.json`

This root catalog, not the staged migration copy, is the Phase 2 runtime source of truth.

The staged Markdown and DOCX files remain source/import references and are not directly executable until normalized into URF JSON.
