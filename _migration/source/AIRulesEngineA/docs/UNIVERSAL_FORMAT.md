# Universal Rule Format (URF)

The Universal Rule Format is a portable, declarative JSON representation of
every rule in AIRulesEngineA's token-usage, agent-tuning, enterprise-automation,
and workforce-skill rule sets. It sits **alongside** the existing Python-lambda
engine (`rules_engine/core/engine.py`, `BaseRuleSet`, `Rule`) — that engine
remains the source of truth. URF exists so that external tools, services,
or non-Python consumers can evaluate the same 559 rules from a single JSON
file (`docs/tuning/rules/latest/universal_rules.json`) without embedding the
Python rules engine.

- **Catalog file**: `docs/tuning/rules/latest/universal_rules.json`
- **Translation report**: `docs/tuning/rules/latest/translation_report.md`
- **Schema module**: `rules_engine/core/urf.py` (Pydantic v2 models)
- **Facts layer**: `rules_engine/core/facts.py`
- **Evaluator**: `rules_engine/core/urf_evaluator.py`
- **Generator**: `rules_engine/tools/generate_urf_catalog.py`
- **Cross-validation tests**: `tests/test_urf_catalog.py`

Total: **559 rules** = 144 token rules (90 universal across 9 providers + 54
provider-specific) + 215 agent rules (150 universal across 10 providers + 65
provider-specific) + 100 enterprise-automation rules (EAUTO-001..100,
provider `universal`) + 100 workforce-skill rules (WRK-001..100, provider
`universal`).

---

## 1. Catalog shape

`universal_rules.json` validates against `UniversalRuleCatalog`:

```json
{
  "version": "1.0",
  "generated_from": "AIRulesEngineA rules_engine",
  "rule_count": 559,
  "rules": [ /* UniversalRule objects */ ]
}
```

### UniversalRule fields

| Field | Type | Notes |
|---|---|---|
| `universal_rule_id` | string | URF-assigned ID, e.g. `URF-0001`..`URF-0559` |
| `source_catalog` | string | e.g. `"Token RuleEngine Catalog"`, `"100 Enterprise Agentic Automation Rules"`, `"AI Roles Skills Matrix 2026"` |
| `source_rule_id` | string | original `Rule.id`, e.g. `TOK-U-001`, `EAUTO-001`, `WRK-001` |
| `name` | string | short rule name |
| `rule_type` | `"token"` \| `"agent"` \| `"enterprise-automation"` \| `"workforce-skill"` | |
| `provider` | string | e.g. `anthropic`, `openai`, `google`, ... or `universal` for enterprise-automation/workforce-skill |
| `enabled` | bool | mirrors `Rule.enabled` |
| `priority` | int | higher = more important |
| `severity` | string | `critical`, `warning`, `optimization`, `info` |
| `category` | string | e.g. `output-control`, `cost`, `architecture`, `governance`, `agent-orchestration` |
| `description` | string | human-readable explanation |
| `condition` | `ConditionGroup` | `if` — see §2 |
| `then_actions` | `Action[]` | run when condition is true (violation) |
| `else_actions` | `Action[]` | run when condition is false (pass) |
| `remediation` | `RemediationItem[]` | optional fix guidance |
| `telemetry` | `Telemetry` | flags for downstream logging/audit |
| `tags` | string[] | free-form labels |
| `business_impact` | `BusinessImpact` \| null | optional — present on enterprise-automation/workforce-skill rules; see §3 |
| `governance` | `Governance` \| null | optional — present on enterprise-automation/workforce-skill rules; see §3 |
| `agent_scope` | string[] \| null | optional — which agents/services a rule applies to (enterprise-automation/workforce-skill) |
| `runtime` | `Runtime` \| null | optional — evaluation mode + compatible engines; see §3 |

### SEVERITY_PRIORITY

```python
SEVERITY_PRIORITY = {"critical": 100, "warning": 70, "optimization": 40, "info": 10}
```

---

## 2. Conditions (`if` / `else if` / `else`)

A `condition` is a `ConditionGroup`, recursively composed of `ConditionLeaf`
and nested `ConditionGroup` nodes:

```python
ConditionLeaf  = {"fact": str, "operator": <one of 14 operators>, "value": Any}
ConditionGroup = {"all": [ConditionItem, ...]} | {"any": [ConditionItem, ...]} | {}
```

- `"all"` → logical AND (Python's `if cond1 and cond2 and ...`)
- `"any"` → logical OR (Python's `if cond1 or cond2 or ...`)
- Nested groups give you `if / elif / else`-style precedence — e.g. `any: [A, {all: [B, C]}]` means "A, or (B and C)".
- An empty group `{}` is vacuously true (mirrors Python's `all([]) is True`).

A rule "fires" (is a **violation**) when `evaluate_condition(rule.condition, facts)`
is `True`. `then_actions` describe what happens on violation; `else_actions`
describe what happens when the rule passes (this is the `else` branch).

### The 14 URF operators

| Operator | Semantics (matches `_eval_leaf` in `urf_evaluator.py`) |
|---|---|
| `equals` | `value == expected` |
| `not_equals` | `value != expected` |
| `greater_than` | fact present and `value > expected` |
| `greater_than_or_equal` | fact present and `value >= expected` |
| `less_than` | fact present and `value < expected` |
| `less_than_or_equal` | fact present and `value <= expected` |
| `in` | fact present and `value in expected` (expected is a list) |
| `not_in` | fact missing, or `value not in expected` |
| `is_true` | fact present and `bool(value) is True` |
| `is_false_or_missing` | fact missing, or `not bool(value)` |
| `contains` | fact present and `expected in value` (substring/membership) |
| `not_contains` | fact missing, or `expected not in value` |
| `contains_any` | fact present and any item of `expected` is `in value` |
| `not_contains_any` | fact missing, or no item of `expected` is `in value` |

A "fact missing" means the key is absent from the flat facts dict (sentinel
`_MISSING`), as distinct from a present-but-falsy value (`0`, `""`, `False`,
`None`).

Any exception during evaluation (missing/mistyped fact, etc.) is swallowed
and treated as **not violated** — matching `Rule.evaluate`'s
`except Exception: return False`. A disabled rule (`enabled: false`) always
evaluates to **not violated**.

### Always-true / always-false rules (preserved fidelity)

A handful of source rules had Python lambdas that are unconditionally `True`
or `False`. These are preserved as-is in URF for fidelity with the legacy
engine, using two synthetic facts that are always present:

- `_const_true = True`
- `_const_false = False`

```json
// Always false (e.g. GOOG-AGT-005, META-AGT-002 — bug in original lambda)
{"all": [{"fact": "_const_false", "operator": "is_true", "value": true}]}

// Always true (e.g. MSFT-AGT-002, AWS-AGT-002, MIST-AGT-004)
{"all": [{"fact": "_const_true", "operator": "is_true", "value": true}]}
```

### Nested `any`/`all` example (COH-002)

Preserves operator precedence from `(model contains "r+") or (model contains
"command-r-plus" and application_type == "rag")`:

```json
{
  "any": [
    {"fact": "model_lower", "operator": "contains", "value": "r+"},
    {
      "all": [
        {"fact": "model_lower", "operator": "contains", "value": "command-r-plus"},
        {"fact": "application_type", "operator": "equals", "value": "rag"}
      ]
    }
  ]
}
```

---

## 3. Actions

### Action

```python
Action = {"type": str, "severity"?: str, "message"?: str, "action"?: str, "tags"?: list[str], ...extra allowed}
```

Common `type` values, as interpreted by `_interpret_action`:

| Type | Effect |
|---|---|
| `emit_finding` | Produces a finding with `severity` (defaults to `rule.severity`), `message` (defaults to `rule.description`), `category`, `source_rule_id` |
| `recommend_remediation` | Attaches `action` plus the first entry of `rule.remediation` (if any) |
| `tag_run` | Attaches `tags` (defaults to `rule.tags`) |
| `continue` | Pass-through `message` — typically used in `else_actions` to mean "no violation, keep monitoring" |
| *(other)* | Forward-compatible: all extra fields passed through verbatim |

### RemediationItem

```python
RemediationItem = {
  "recommendation": str,
  "estimated_savings": str = "",
  "implementation_hint": str = "",
  "documentation_url": str = "",
}
```

### Telemetry

```python
Telemetry = {
  "emit_finding": bool = True,
  "log_decision": bool = True,
  "track_cost": bool = True,
  "track_latency": bool = True,
  "audit_required": bool = True,
  "metrics": list[str] | null = None,  # workforce-skill rules only — see below
}
```

`metrics` is an optional list of named metrics emitted by a rule. It is
populated only on workforce-skill rules (WRK-001..100), e.g.
`["skill_gap_count", "training_completion_rate", "certification_pass_rate",
"assignment_restriction_count"]`.

### BusinessImpact, Governance, Runtime (enterprise-automation & workforce-skill)

These three optional models carry extra fidelity from the 559-rule source
catalog for the EAUTO-001..100 and WRK-001..100 rules. All fields are
required when the model is present (`extra="forbid"`).

```python
BusinessImpact = {
  "cost": str,         # e.g. "low", "medium", "high"
  "latency": str,
  "reliability": str,
  "security": str,
}

Governance = {
  "approval_required": bool,
  "audit_required": bool,
  "compliance_domain": list[str],  # e.g. ["NIST_AI_RMF", "ISO_42001"]
}

Runtime = {
  "evaluation_mode": str,             # "real_time" | "real_time_or_scheduled"
  "compatible_engines": list[str],    # 9 supported rule-engine targets
}
```

`agent_scope` (a plain `list[str]`) records which agents/services a rule
applies to — e.g. `["runtime", "gateway"]` for enterprise-automation rules,
or `["workforce_planner", "certification_agent", "training_recommender",
"project_staffing_agent"]` for workforce-skill rules.

---

## 4. Facts catalog

Facts are produced from a context object (`TokenUsageContext`,
`AgentTuningContext`, `EnterpriseAutomationContext`, or
`WorkforceSkillContext`) via `rules_engine.core.facts.facts_for(ctx)`, which
dispatches to `token_facts(ctx)`, `agent_facts(ctx)`, `automation_facts(ctx)`,
or `workforce_facts(ctx)` based on the context's type. All four also include
the synthetic constants `_const_true = True` and `_const_false = False`.

### Token facts (`token_facts`)

| Fact | Description |
|---|---|
| `provider`, `provider_lower` | provider name, raw and lowercased |
| `model`, `model_lower` | model name, raw and lowercased |
| `input_tokens`, `output_tokens`, `system_prompt_tokens` | token counts |
| `conversation_turns` | turns in the conversation |
| `context_window_size` | model's context window size |
| `prompt_caching_enabled`, `cache_hit_rate` | prompt-caching config |
| `batch_processing` | whether batch APIs are used |
| `extended_thinking` | whether extended thinking is enabled |
| `rag_enabled`, `full_document_in_context` | retrieval/context config |
| `max_tokens_set`, `max_tokens_value` | output cap config |
| `structured_output`, `streaming` | output mode flags |
| `model_routing_enabled` | whether requests are routed across models |
| `application_type` | e.g. `chatbot`, `rag`, `custom` |
| `daily_requests`, `monthly_budget_usd` | volume / cost |
| `retry_rate`, `error_rate` | reliability metrics |
| `fine_tuning_available` | whether fine-tuning is an option for this model |
| `total_tokens` | derived: `input_tokens + output_tokens` |
| `output_input_ratio` | derived: `output_tokens / input_tokens` |
| `context_utilization` | derived: tokens used / `context_window_size` |
| `metadata.<key>` | flattened from `ctx.metadata` |
| `metadata.tool_count` | from `ctx.metadata`, default `0` |
| `_const_true`, `_const_false` | always `True` / `False` |

### Agent facts (`agent_facts`)

| Fact | Description |
|---|---|
| `provider`, `provider_lower`, `model`, `model_lower` | model identity |
| `framework` | e.g. `langgraph`, `custom` |
| `agent_type` | e.g. `single`, `multi`, `supervisor` |
| `application_type` | e.g. `chatbot`, `rag`, `custom` |
| `tool_count`, `avg_tool_calls_per_run` | tool-usage volume |
| `parallel_tool_calls`, `dynamic_tool_selection`, `structured_tool_output` | tool-call config |
| `tool_timeout_ms`, `retry_on_tool_failure` | tool reliability config |
| `max_iterations` | agent loop bound |
| `memory_type`, `memory_compression_enabled`, `checkpoint_enabled`, `agent_state_tokens` | memory/state config |
| `planning_enabled`, `reflection_enabled`, `goal_decomposition`, `extended_thinking` | reasoning config |
| `token_budget_per_run`, `avg_input_tokens_per_run`, `avg_output_tokens_per_run`, `avg_tool_response_tokens` | per-run token economics |
| `daily_agent_runs`, `monthly_budget_usd` | volume / cost |
| `orchestrator_model`, `subagent_model` | multi-agent model assignment |
| `guardrails_enabled`, `human_in_the_loop`, `observability_enabled`, `audit_logging` | governance config |
| `prompt_caching_enabled`, `cache_hit_rate`, `model_routing_enabled`, `streaming_enabled`, `fallback_model_enabled`, `context_compression_enabled` | optimization config |
| `total_tokens_per_run` | derived: input + output + tool-response tokens per run |
| `monthly_token_volume` | derived: `total_tokens_per_run * daily_agent_runs * ~30` |
| `is_multi_agent` | derived: `agent_type != "single"` |
| `high_tool_count` | derived: `tool_count` above threshold |
| `metadata.<key>` | flattened from `ctx.metadata` |
| `metadata.tools_used`, `metadata.tools_used_lower` | from `ctx.metadata`, default `""` |
| `metadata.tool_runtime_lower` | from `ctx.metadata` |
| `metadata.serving_engine` | from `ctx.metadata`, default `""` |
| `metadata.embedding_model` | from `ctx.metadata`, default `""` |
| `metadata.latency_sensitive` | from `ctx.metadata`, default `True` |
| `_const_true`, `_const_false` | always `True` / `False` |

### Enterprise automation facts (`automation_facts`)

Built from `EnterpriseAutomationContext` (`automation_enabled: bool`,
`triggered_rules: set[str]`).

| Fact | Description |
|---|---|
| `automation.enabled` | mirrors `ctx.automation_enabled` |
| `enterprise.rule_001.condition_detected` .. `enterprise.rule_100.condition_detected` | one bool per EAUTO-001..100, `True` iff `f"rule_{NNN}"` is in `ctx.triggered_rules` |
| `metadata.<key>` | flattened from `ctx.metadata` |
| `_const_true`, `_const_false` | always `True` / `False` |

Every EAUTO-NNN condition has the same shape:

```json
{
  "all": [
    {"fact": "automation.enabled", "operator": "equals", "value": true},
    {"fact": "enterprise.rule_NNN.condition_detected", "operator": "equals", "value": true}
  ]
}
```

### Workforce skill facts (`workforce_facts`)

Built from `WorkforceSkillContext` (`role: str`, `skills: dict[str, int]`,
`certification_status: str`, `project_risk_level: str`).

| Fact | Description |
|---|---|
| `employee.role` | mirrors `ctx.role`, e.g. `"ML Engineer"` |
| `employee.certification_status` | mirrors `ctx.certification_status` |
| `project.risk_level` | mirrors `ctx.project_risk_level` |
| `employee.skills.<skill_key>` | competency score (0-3) for each of the 18 skill keys in `SKILL_LABELS`, defaulting to `0` if absent from `ctx.skills` |
| `metadata.<key>` | flattened from `ctx.metadata` |
| `_const_true`, `_const_false` | always `True` / `False` |

Every WRK-NNN condition has the same shape — fires when the employee's role
matches and their score for the relevant skill is below the rule's
threshold (2 or 3):

```json
{
  "all": [
    {"fact": "employee.role", "operator": "equals", "value": "<Role>"},
    {"fact": "employee.skills.<skill_key>", "operator": "less_than", "value": <threshold>}
  ]
}
```

The 18 skill keys (`rules_engine.rulesets.workforce.data.SKILL_LABELS`):
`ai_evaluation_and_testing`, `business_awareness_and_communication`,
`ci_cd_and_mlops_tools`, `cloud_platforms`, `data_pipeline_tools`,
`data_visualization_and_bi`, `data_wrangling_and_feature_engineering`,
`deployment_apis_and_docker`, `dl_frameworks`, `genai_rag_and_agent_systems`,
`knowledge_base_design_and_retrieval`, `ml_algorithms_and_theory`,
`nosql_databases`, `observability_and_monitoring`, `python`, `sql`,
`system_design_and_architecture`, `vector_databases`.

The 16 roles referenced by WRK-001..100: `AI Architect`, `AI Ethicist`,
`AI Product Manager`, `AI Risk and Governance Specialist`, `Agent Engineer`,
`Analytics Engineer`, `DA and AI Translator`, `Data Engineer`,
`Data Scientist`, `Decision Engineer`, `Head of AI`, `Knowledge Engineer`,
`ML Engineer`, `Model Manager`, `Model Validator`, `Prompt Engineer`.

A threshold of `3` corresponds to `severity: "critical"` (priority 95); a
threshold of `2` corresponds to `severity: "warning"` (priority 90).

---

## 5. Worked example — URF-0001 / TOK-U-001

This is the universal rule corresponding to the legacy `TOK-U-001` rule
(provider `anthropic`), as it appears in `universal_rules.json`:

```json
{
  "universal_rule_id": "URF-0001",
  "source_catalog": "Token RuleEngine Catalog",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens limit is configured. The model will generate up to its default maximum, burning output tokens unnecessarily.",
  "condition": {
    "all": [
      {"fact": "max_tokens_set", "operator": "is_false_or_missing", "value": true}
    ]
  },
  "then_actions": [
    {"type": "emit_finding", "severity": "critical", "message": "No explicit max_tokens limit is configured. The model will generate up to its default maximum, burning output tokens unnecessarily."},
    {"type": "recommend_remediation", "action": "set_max_tokens_on_every_api"},
    {"type": "tag_run", "tags": ["output", "cost", "universal"]}
  ],
  "else_actions": [
    {"type": "continue", "message": "No rule violation detected; continue monitoring this metric."}
  ],
  "remediation": [
    {
      "recommendation": "Set max_tokens on every API call. Cap to the minimum useful length for each endpoint type.",
      "estimated_savings": "20-50% on output tokens",
      "implementation_hint": "response = client.messages.create(..., max_tokens=512)",
      "documentation_url": ""
    }
  ],
  "telemetry": {
    "emit_finding": true,
    "log_decision": true,
    "track_cost": true,
    "track_latency": true,
    "audit_required": true
  },
  "tags": ["output", "cost", "universal"]
}
```

**Reading it**: *if* `max_tokens_set` is false or absent from the facts,
*then* emit a `critical` finding, recommend
`set_max_tokens_on_every_api`, and tag the run `output`/`cost`/`universal`;
*else* continue monitoring.

---

## 6. The 6-step execution pattern

```python
from rules_engine.core.urf_evaluator import URFCatalog, evaluate_rule, evaluate
from rules_engine.core.facts import facts_for

# 1. Load
catalog = URFCatalog.load()  # docs/tuning/rules/latest/universal_rules.json

# 2. Filter
rules = catalog.filter(provider="anthropic", rule_type="token", enabled=True)

# 3. Evaluate condition (per rule)
facts = facts_for(ctx)  # ctx: TokenUsageContext | AgentTuningContext
violated = evaluate_rule(rules[0], facts)

# 4 & 5. THEN / ELSE actions + 6. Persist findings — all in one call:
result = evaluate(catalog, facts, provider="anthropic", rule_type="token")
result.to_dict()  # {"total_count", "passed_count", "violation_count", "score", "findings": [...]}
```

`URFCatalog` helpers: `.get(universal_rule_id)`, `.get_by_source_id(source_rule_id, provider=None)`,
`.filter(provider=, rule_type=, enabled=True, severity=, category=, tags=)`, `len()`, iteration.

---

## 7. API endpoints

These endpoints expose the URF catalog and evaluator over HTTP
(`api/main.py`), backed by `_URF_CATALOG = URFCatalog.load()` (now 559 rules).

### `GET /api/urf/catalog`

Returns the (optionally filtered) catalog. Query params (all optional, comma-separated for lists):

- `rule_type` — `token`, `agent`, `enterprise-automation`, or `workforce-skill`
- `provider` — e.g. `anthropic`, or `universal` for enterprise-automation/workforce-skill
- `severity` — comma-separated, e.g. `critical,warning`
- `category` — comma-separated
- `tags` — comma-separated
- `enabled` — defaults to `true`

```
GET /api/urf/catalog?provider=anthropic&rule_type=token
GET /api/urf/catalog?rule_type=enterprise-automation
GET /api/urf/catalog?rule_type=workforce-skill&provider=universal
```

### `GET /api/urf/catalog/{universal_rule_id}`

Returns a single `UniversalRule` by its `universal_rule_id` (e.g. `URF-0001`).
Returns `404` if not found.

### `POST /api/urf/evaluate`

Body (`URFEvaluateRequest`) — provide **exactly one** of:

- `facts`: a pre-built flat facts dict
- `token_context`: same shape as `EvaluateRequest` (converted via `token_facts`)
- `agent_context`: same shape as `AgentEvaluateRequest` (converted via `agent_facts`)

Plus optional filters mirroring `URFCatalog.filter`: `rule_type`, `provider`,
`severity`, `category`, `tags`, `enabled` (default `true`).

Response (`URFEvaluateResponse`):

```json
{
  "total_count": 17,
  "passed_count": 15,
  "violation_count": 2,
  "score": 88.24,
  "findings": [
    {
      "universal_rule_id": "URF-0001",
      "source_rule_id": "TOK-U-001",
      "rule_type": "token",
      "provider": "anthropic",
      "name": "max_tokens not set",
      "severity": "critical",
      "category": "output-control",
      "priority": 100,
      "description": "...",
      "effects": [ /* interpreted then_actions */ ],
      "tags": ["output", "cost", "universal"]
    }
  ]
}
```

`score` is `100 * passed_count / total_count`, i.e. the percentage of
evaluated rules that did **not** fire.

### Enterprise-automation and workforce-skill REST endpoints

In addition to the URF catalog/evaluate endpoints above, the
enterprise-automation and workforce-skill domains have full Python-lambda
"parity engine" rule sets (`EnterpriseAutomationRuleSet`,
`WorkforceSkillRuleSet`) with their own registries
(`EnterpriseAutomationRuleSetRegistry`, `WorkforceSkillRuleSetRegistry`) and
dedicated REST routes mirroring the existing `/api/agent/*` pattern:

| Route | Description |
|---|---|
| `GET /api/enterprise/catalog` | Catalog entry for the `enterprise-automation` rule set (100 rules) |
| `GET /api/enterprise/rulesets/{ruleset_id}/rules` | List EAUTO-001..100 (overrides applied) |
| `PATCH /api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}` | Patch a rule's metadata |
| `POST /api/enterprise/rulesets/{ruleset_id}/rules/clone` | Clone a rule |
| `DELETE /api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}` | Remove a patch/clone override |
| `POST /api/enterprise/evaluate` (and `/evaluate/all`) | Evaluate an `EnterpriseEvaluateRequest` (`automation_enabled`, `triggered_rule_indices: list[int]`, 1-100) |
| `GET /api/enterprise/test/rules`, `/test/rules/{ruleset_id}`, `/test/scenarios` | Self-test/coverage/benchmark endpoints, using `ENTERPRISE_SCENARIOS` |
| `GET /api/workforce/catalog` | Catalog entry for the `workforce-skill` rule set (100 rules) |
| `GET /api/workforce/rulesets/{ruleset_id}/rules` | List WRK-001..100 (overrides applied) |
| `PATCH` / `POST .../clone` / `DELETE` | Same patch/clone/override pattern as other domains |
| `POST /api/workforce/evaluate` (and `/evaluate/all`) | Evaluate a `WorkforceEvaluateRequest` (`role`, `skills: dict[str, int]`, `certification_status`, `project_risk_level`) |
| `GET /api/workforce/roles` | List the 16 AI roles referenced by WRK-001..100 |
| `GET /api/workforce/skills` | List the 18 skill keys + human labels (`SKILL_LABELS`) |
| `GET /api/workforce/test/rules`, `/test/rules/{ruleset_id}`, `/test/scenarios` | Self-test/coverage/benchmark endpoints, using `WORKFORCE_SCENARIOS` |

`/api/test/rules/all` (and `run_full_self_test`) now aggregate all **21**
rule sets: 9 token providers + 10 agent providers + 1 enterprise-automation +
1 workforce-skill = 559 rules total.

---

## 8. Architecture note

URF is a **second, declarative engine** that runs alongside the existing
Python-lambda `RulesEngine`. The legacy engine (`BaseRuleSet.evaluate`,
`Rule.evaluate`) remains the source of truth. URF's value is portability: any
consumer that can read JSON and implement the 14 operators above can
evaluate the same 559 rules without depending on this Python codebase.

`tests/test_urf_catalog.py` (Phase 5, extended for the 559-rule catalog)
cross-validates the two engines:

- For every `(ruleset, scenario)` pair in `rules_engine.core.selftest`
  (`TOKEN_SCENARIOS` × 9 token providers, `AGENT_SCENARIOS` × 10 agent
  providers, `ENTERPRISE_SCENARIOS` × 1 enterprise-automation rule set,
  `WORKFORCE_SCENARIOS` × 1 workforce-skill rule set), it asserts that
  `evaluate_rule(urf_rule, facts_for(ctx))` agrees with
  `rule.id in {v.rule_id for v in ruleset.evaluate(ctx).violations}` for
  every rule.
- For each of the 200 new rules (EAUTO-001..100, WRK-001..100), a dedicated
  per-rule parametrized test (`test_eauto_rule_parity_fired_and_not_fired`,
  `test_wrk_rule_parity_fired_and_not_fired`) checks both the fired and
  not-fired cases (and, for WRK, the non-matching-role case) directly.

All 622 assertions in `tests/test_urf_catalog.py` pass, and the full suite
(706 tests across `tests/`) passes.
