# Converting AIRulesEngine to a Universal Rule Format (URF)

This document evaluates the existing universal-rule-format artifacts in
`RulesEngine/docs/tuning/rules/` and lays out a phased plan to convert
AIRulesEngine's 359 rules (144 token + 215 agent, across 19 rule sets) into
the **Universal Rule Schema** specified by the user, while preserving the
6-step **Execution Pattern**.

---

## 1. Evaluation of existing artifacts

`RulesEngine/docs/tuning/rules/` contains two competing schemas plus
markdown/Word renderings of the same data:

| Artifact | Rules | Schema | Verdict |
|---|--:|---|---|
| `latest/Universal_AI_Agent_Rules_Format_459_Rules.json` | 459 | Flat schema — **matches the user's spec exactly** (`universal_rule_id`, `source_catalog`, `source_rule_id`, `name`, `rule_type`, `provider`, `enabled`, `priority`, `severity`, `category`, `description`, `condition`, `then_actions`, `else_actions`, `remediation`, `telemetry`, `tags`) | Good schema shape; **conditions are unreliable** (see below) |
| `Enterprise_AI_Governance_Workforce_Agent_Automation_RuleEngine_559.json` | 559 | Nested v3.0 — adds `business_impact`, `governance`, `agent_scope`, `runtime`, structured `remediation.immediate[]/long_term[]`, `facts[]` | Richer, but heavier than what was asked for |
| `*.md` / `*.docx` catalogs | — | Prose renderings of the JSON above | Reference only, not a build input |
| `RuleEngine_Conversion_Guide.md` | — | Instructions for exporting catalogs to ChatGPT for Drools/OPA/NRules conversion | Not relevant to this conversion |

**Breakdown of the 459/559 catalogs:**

- `token` (144) and `agent` (215) — these are the per-provider expansions of
  AIRulesEngine's actual rules and are the ones in scope here.
- `enterprise-automation` (100, `EAUTO-001..100`) — placeholder rules using
  fake facts like `enterprise.rule_NNN.condition_detected`. Not derived from
  AIRulesEngine.
- `workforce-skill` (100, `WRK-001..100`, only in the 559 catalog) — HR/skills
  governance rules from an "AI Roles Skills Matrix," unrelated to token/agent
  tuning.

**Recommendation:** treat `enterprise-automation` and `workforce-skill` as a
**separate, out-of-scope catalog**. They don't correspond to anything in
AIRulesEngine and including them would dilute the conversion. They can be
revisited later as their own URF catalog if useful.

### Critical issue: condition fidelity

Spot-checking confirms the 459/559 JSON conditions were **template-generated
from rule names/descriptions, not from the actual Python `condition`
lambdas**, and several are simply wrong:

- `URF-0254` / `AGT-U-001` ("No maximum iteration limit", openai) should
  check `max_iterations == 0`, but the JSON checks
  `monthly_budget_configured is_false_or_missing`.
- `META-004` (meta) and `MST-001` (mistral) both reduce to
  `cost_optimization_needed is_false_or_missing` / `matches_risk_pattern` —
  generic placeholders that don't reflect each rule's real logic
  (`MST-001` is actually `"large" in model.lower() and application_type in
  (CLASSIFICATION, EXTRACTION, SUMMARIZATION, CHATBOT)`).
- Several conditions reference **non-standard operators**
  (`exceeds_policy_threshold`, `matches_risk_pattern`,
  `mismatched_for_task_complexity`) that have no implementation anywhere —
  they're descriptive placeholders, not executable logic.

**Conclusion:** the 459-rule schema *shape* is good and matches the user's
spec, but its `condition`/`then_actions`/`remediation` *content* must be
**regenerated from AIRulesEngine's actual `Rule` objects**, not copied from
these files. The existing JSONs are useful as a schema reference and as a
naming convention (`URF-0001`, `Token+Agent RuleEngine Catalog`, etc.), not as
a data source.

---

## 2. Target schema (per user spec)

Adopt the flat schema as-is:

```json
{
  "universal_rule_id": "URF-0001",
  "source_catalog": "Token RuleEngine Catalog",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "condition": { "all": [ ... ] },
  "then_actions": [ ... ],
  "else_actions": [ ... ],
  "remediation": [ ... ],
  "telemetry": { ... },
  "tags": [ ... ]
}
```

If the richer v3.0 fields (`business_impact`, `governance`, `agent_scope`,
`runtime`) are wanted later, they can be added as **optional extra keys** on
top of this flat schema without breaking it — no need to choose between the
two now.

---

## 3. Field-by-field mapping from `Rule`/`RuleAction`

AIRulesEngine's `Rule` dataclass (`rules_engine/core/rule.py`) and
`RuleAction` map directly onto most fields:

| URF field | Source |
|---|---|
| `universal_rule_id` | Generated sequentially, `URF-0001..URF-0359`, stable ordering = (rule_type, provider, original rule order) |
| `source_catalog` | `"Token RuleEngine Catalog"` or `"Agent Tuning RuleEngine Catalog"` based on `rule_type` |
| `source_rule_id` | `rule.id` (e.g. `ANTH-001`, `AGT-U-013`) |
| `name` | `rule.name` |
| `rule_type` | `"token"` or `"agent"` (from which registry the rule came from) |
| `provider` | `ruleset.provider` |
| `enabled` | `rule.enabled` |
| `priority` | Derived from `severity` via `SEVERITY_WEIGHT` (critical→100, warning→70, optimization→40, info→10), with ties broken by original order |
| `severity` | `rule.severity.value` |
| `category` | `rule.category` |
| `description` | `rule.description` |
| `condition` | **Regenerated** — see §4 |
| `then_actions` | Derived from `RuleAction` — see §5 |
| `else_actions` | Standard `[{"type": "continue", "message": "No rule violation detected; continue monitoring this metric."}]` |
| `remediation` | Flattened from `action.recommendation`, `estimated_savings`, `implementation_hint`, `documentation_url` |
| `telemetry` | Standard dict, varied slightly by severity (see §5) |
| `tags` | `rule.tags` |

---

## 4. Condition translation strategy (the hard part)

`rule.condition` is an arbitrary Python `Callable[[ctx], bool]`. JSON-rules-
engine-style conditions only support `{"all"/"any": [{"fact","operator","value"}]}`
against a flat **facts** dict. Three patterns appear across the 359 rules:

**Tier 1 — direct attribute access** (majority of rules)
```python
condition=lambda ctx: not ctx.prompt_caching_enabled
```
→
```json
{"all": [{"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": true}]}
```

**Tier 2 — compound boolean / numeric comparisons**
```python
condition=lambda ctx: ctx.prompt_caching_enabled and ctx.cache_hit_rate < 0.6
```
→
```json
{"all": [
  {"fact": "prompt_caching_enabled", "operator": "equals", "value": true},
  {"fact": "cache_hit_rate", "operator": "less_than", "value": 0.6}
]}
```

**Tier 3 — derived/computed conditions** (string `.lower()` checks, enum
membership tuples, `metadata` dict lookups, properties like `is_multi_agent`,
the `AGT-U-001`/`MST-001`-style logic above). These **cannot** be expressed
as a simple fact comparison without precomputing a derived boolean.

### Approach: a "facts layer" + tiered translator

1. **Build a facts-extraction function per context type**
   (`TokenUsageContext` → facts dict, `AgentTuningContext` → facts dict) that
   flattens every raw field (`request.provider`, `max_tokens`,
   `prompt_caching_enabled`, `cache_hit_rate`, ...) **and** precomputes the
   Tier-3 derived booleans/values as named facts (e.g. `model_is_large`,
   `application_type_in_classification_group`, `max_iterations_is_zero`,
   `is_multi_agent`, `tool_runtime_is_lambda`). This keeps the operator set
   small and standard (`equals`, `not_equals`, `greater_than`, `less_than`,
   `greater_than_or_equal`, `less_than_or_equal`, `is_false_or_missing`,
   `in`) and **avoids inventing non-standard operators** like
   `exceeds_policy_threshold`.

2. **Write a generator script**
   (`rules_engine/tools/generate_urf_catalog.py`) that, for every rule in
   every ruleset:
   - Uses `inspect.getsource(rule.condition)` + AST parsing to attempt
     automatic Tier 1/2 translation.
   - For anything it can't confidently translate (Tier 3, or AST patterns it
     doesn't recognize), emits a `"_translation": "manual_review_needed"`
     marker plus the raw source line, instead of guessing.
   - Outputs `universal_rules.json` (359 entries) plus a
     `translation_report.md` listing how many rules were auto-translated vs.
     flagged for manual review.

3. **Manual review pass** for flagged rules — for each, add the needed
   derived fact(s) to the facts layer and write the corresponding
   `condition` JSON by hand. Based on the sampling done so far, expect
   roughly 30–60 of the 359 rules to need this.

4. **Validation against the self-test harness** (the key safeguard this
   conversion needs that the 459/559 catalogs lacked): for every rule, run
   both the original `rule.condition(ctx)` and the new declarative
   evaluator against **all 24 `TOKEN_SCENARIOS` / 16 `AGENT_SCENARIOS`** from
   `selftest.py`, and assert the boolean results match for every scenario.
   This is what would have caught the `AGT-U-001`/`URF-0254` mismatch.

---

## 5. Mapping `RuleAction` → `then_actions` / `remediation` / `telemetry`

```python
RuleAction(
    recommendation="Enable cache_control markers on your system prompt.",
    estimated_savings="50-90% on cached input tokens",
    implementation_hint="Add cache_control: {type: 'ephemeral'} to system blocks",
    documentation_url="https://docs.anthropic.com/...",
)
```
→
```json
"then_actions": [
  {"type": "emit_finding", "severity": "critical", "message": "<rule.description>"},
  {"type": "recommend_remediation", "action": "<slug derived from recommendation>"},
  {"type": "tag_run", "tags": ["<rule.tags>"]}
],
"else_actions": [
  {"type": "continue", "message": "No rule violation detected; continue monitoring this metric."}
],
"remediation": [
  {
    "recommendation": "Enable cache_control markers on your system prompt.",
    "estimated_savings": "50-90% on cached input tokens",
    "implementation_hint": "Add cache_control: {type: 'ephemeral'} to system blocks",
    "documentation_url": "https://docs.anthropic.com/..."
  }
],
"telemetry": {
  "emit_finding": true,
  "log_decision": true,
  "track_cost": true,
  "track_latency": true,
  "audit_required": true
}
```

The `recommend_remediation.action` slug can be derived with a simple
slugify of `recommendation` (or a small per-rule lookup table for cleaner
names, similar to `set_explicit_max_tokens_and_output_budget` in the user's
example). `telemetry.audit_required` can be set `true` only for
`critical`/`warning` severities and `false` for `optimization`/`info` if a
lighter-weight default is preferred.

---

## 6. Aligning with the 6-step Execution Pattern

AIRulesEngine already implements most of this; the gaps are steps 3–6 in
*declarative* form:

| Step | Today (AIRulesEngine) | URF addition |
|---|---|---|
| 1. Load rules into runtime catalog | `RuleSetRegistry` + `BaseRuleSet._build_rules()` | New: load `universal_rules.json` into an in-memory `URFCatalog` |
| 2. Filter by provider/enabled/type/severity/category | `RulesEngine.evaluate()` iterates registered rule sets; filtering is implicit | New: `URFCatalog.filter(provider=..., rule_type=..., severity=..., category=..., enabled_only=True)` |
| 3. Evaluate conditions against telemetry/config/etc. | `rule.condition(ctx)` — Python lambda over `TokenUsageContext`/`AgentTuningContext` | New: facts layer (§4) converts `ctx` → flat facts dict; declarative evaluator walks `condition` JSON against facts |
| 4. Execute THEN actions | `RuleViolation` constructed from `RuleAction` | New: `then_actions` interpreter (`emit_finding`, `recommend_remediation`, `tag_run`) |
| 5. Execute ELSE actions | Not modeled today (silently skipped) | New: `else_actions` interpreter (`continue`) — mostly a no-op/log |
| 6. Persist findings/remediation/audit logs | `EngineReport`/`RuleSetResult` returned in-memory | New: optional persistence sink (JSONL file or DB table) for findings + audit log entries |

**Recommended architecture:** build the URF evaluator as a **second,
declarative engine that runs alongside the existing one** (`rules_engine/core/urf_evaluator.py`),
not a replacement. The existing Python-lambda engine remains the source of
truth (it's fast — ~2.4M rules/sec — and already has 99.4% test coverage);
the URF catalog + evaluator is the portable, declarative export used for
steps 1–6 by external tools, dashboards, or other rule engines.

---

## 7. Phased implementation plan

1. **Schema module** — `rules_engine/core/urf.py`: Pydantic models for
   `UniversalRule`, `Condition`, `Action`, `Remediation`, `Telemetry`
   matching §2.
2. **Facts layer** — `rules_engine/core/facts.py`: `token_facts(ctx) -> dict`
   and `agent_facts(ctx) -> dict`, including derived Tier-3 facts.
3. **Generator script** — `rules_engine/tools/generate_urf_catalog.py`:
   produces `universal_rules.json` (359 rules) + `translation_report.md`,
   per §4 steps 1–2.
4. **Manual review pass** — fix flagged conditions (§4 step 3); re-run
   generator until `translation_report.md` shows 0 unresolved.
5. **Cross-validation tests** — `tests/test_urf_catalog.py`: for every rule,
   replay all `TOKEN_SCENARIOS`/`AGENT_SCENARIOS` through both the original
   `rule.condition` and the new declarative evaluator; assert identical
   results (§4 step 4). This is the regression net that catches translation
   bugs like `AGT-U-001`.
6. **Declarative evaluator** — `rules_engine/core/urf_evaluator.py`:
   implements steps 1–6 of the Execution Pattern over `universal_rules.json`.
7. **API surface** —
   - `GET /api/urf/catalog` (filterable by `rule_type`, `provider`,
     `severity`, `category`, `enabled`)
   - `GET /api/urf/catalog/{universal_rule_id}`
   - `POST /api/urf/evaluate` — accepts a facts dict (or a
     `TokenUsageContext`/`AgentTuningContext`-shaped body that gets passed
     through the facts layer), returns findings/remediation per the 6-step
     pattern.
8. **Docs** — `docs/UNIVERSAL_FORMAT.md`: schema reference, full facts
   catalog, operator list, worked examples (e.g. the `URF-0001` example from
   the user's spec, regenerated correctly from `TOK-U-001`).

### Out of scope (flag for separate decision)

- The 100 `enterprise-automation` and 100 `workforce-skill` rules from the
  559-rule catalog — not derived from AIRulesEngine, recommend a separate
  catalog if pursued.
- Non-standard operators (`exceeds_policy_threshold`, `matches_risk_pattern`,
  `mismatched_for_task_complexity`) — avoided entirely by precomputing
  derived facts (§4), so no custom operator implementations are needed unless
  a specific external consumer requires them by name.
