# Rule Self-Test & Performance Benchmark

This document describes the built-in self-test suite that verifies **every
rule in every rule set fires correctly** and measures **evaluation
throughput** ("rules/sec"), plus the API endpoints and pytest tests that
expose it.

The suite covers all **19 rule sets**:

- 9 token-optimization providers: `token-anthropic`, `token-openai`,
  `token-google`, `token-microsoft`, `token-aws`, `token-cohere`,
  `token-xai`, `token-meta`, `token-mistral`
- 10 agent-tuning providers: `agent-anthropic`, `agent-openai`,
  `agent-google`, `agent-microsoft`, `agent-aws`, `agent-meta`,
  `agent-mistral`, `agent-cohere`, `agent-xai`, `agent-groq`

## How it works

The core logic lives in `rules_engine/core/selftest.py`:

- **`TOKEN_SCENARIOS`** (24 scenarios) and **`AGENT_SCENARIOS`** (16
  scenarios) are curated, named `TokenUsageContext` / `AgentTuningContext`
  objects. Each represents a realistic deployment (e.g. an unoptimized
  high-volume chatbot, a self-hosted Llama batch job, a Mistral Large model
  used for classification, an optimized "best practice" baseline). Together
  they're designed to trigger the condition of as many rules as possible.

- **Coverage**: for each rule set, every scenario is evaluated and the
  resulting violations are matched back to rule IDs. A rule is "covered" if
  it fires (its condition evaluates `True`) for at least one scenario.
  Rules that never fire on any scenario are reported as `uncovered_rule_ids`.

- **Performance**: the full scenario sweep is repeated `iterations` times
  (default 50) under `time.perf_counter()`. This produces:
  - `evaluations_per_second` — full `ruleset.evaluate(ctx)` calls per second
  - `rules_per_second` — individual rule-condition evaluations per second
    (`evaluations_per_second × total_rules`)

## API Endpoints

All endpoints accept `iterations` (1–1000, default 50) and `detail`
(default `false`) query parameters. `detail=true` includes a
`rule_checks` array per rule set with each rule's coverage status and which
scenarios triggered it.

| Method | Path | Description |
|---|---|---|
| GET | `/api/test/rules` | Coverage + benchmark summary across all 9 token rule sets |
| GET | `/api/test/rules/{ruleset_id}` | Detailed report for one token rule set, e.g. `token-anthropic` (`detail=true` by default) |
| GET | `/api/test/scenarios` | List the named token scenario contexts |
| GET | `/api/agent/test/rules` | Coverage + benchmark summary across all 10 agent rule sets |
| GET | `/api/agent/test/rules/{ruleset_id}` | Detailed report for one agent rule set, e.g. `agent-openai` (`detail=true` by default) |
| GET | `/api/agent/test/scenarios` | List the named agent scenario contexts |
| GET | `/api/test/rules/all` | Combined summary across all 19 rule sets (token + agent) |

### Example

```bash
curl "http://localhost:8000/api/test/rules/all?iterations=50"
```

```json
{
  "domain": "all",
  "total_rulesets": 19,
  "total_rules": 359,
  "total_enabled_rules": 359,
  "total_covered_rules": 357,
  "overall_coverage_pct": 99.4,
  "iterations": 50,
  "overall_evaluations_per_second": 131766.0,
  "overall_rules_per_second": 2416647.0,
  "rulesets": ["..."]
}
```

## Latest Results (iterations=50)

### Token rule sets — 100% coverage (144/144 rules)

| Rule set | Rules | Coverage | Evals/sec | Rules/sec |
|---|--:|--:|--:|--:|
| token-anthropic | 17 | 100.0% | ~145,000 | ~2.47M |
| token-openai | 17 | 100.0% | ~149,000 | ~2.53M |
| token-google | 17 | 100.0% | ~164,000 | ~2.79M |
| token-microsoft | 16 | 100.0% | ~163,000 | ~2.61M |
| token-aws | 16 | 100.0% | ~148,000 | ~2.36M |
| token-cohere | 15 | 100.0% | ~184,000 | ~2.76M |
| token-xai | 15 | 100.0% | ~162,000 | ~2.43M |
| token-meta | 15 | 100.0% | ~171,000 | ~2.57M |
| token-mistral | 16 | 100.0% | ~163,000 | ~2.61M |

**Token total: 144/144 rules covered (100%), ~160K evals/sec, ~2.56M rules/sec.**

### Agent rule sets — 99.1% coverage (213/215 rules)

| Rule set | Rules | Coverage | Evals/sec | Rules/sec | Uncovered |
|---|--:|--:|--:|--:|---|
| agent-anthropic | 22 | 100.0% | ~101,000 | ~2.23M | — |
| agent-openai | 22 | 100.0% | ~96,000 | ~2.11M | — |
| agent-google | 22 | 95.5% | ~104,000 | ~2.29M | GOOG-AGT-005 |
| agent-microsoft | 22 | 100.0% | ~101,000 | ~2.22M | — |
| agent-aws | 22 | 100.0% | ~104,000 | ~2.29M | — |
| agent-meta | 21 | 95.2% | ~103,000 | ~2.17M | META-AGT-002 |
| agent-mistral | 21 | 100.0% | ~108,000 | ~2.26M | — |
| agent-cohere | 21 | 100.0% | ~111,000 | ~2.34M | — |
| agent-xai | 21 | 100.0% | ~103,000 | ~2.16M | — |
| agent-groq | 21 | 100.0% | ~118,000 | ~2.48M | — |

**Agent total: 213/215 rules covered (99.1%), ~105K evals/sec, ~2.25M rules/sec.**

### Combined (all 19 rule sets)

**357/359 rules covered (99.4%), ~132K evals/sec, ~2.42M rules/sec.**

The two uncovered rules are not a scenario-coverage gap — they are dead
conditions in the rule definitions themselves (see below).

## Findings: Dead Rules

The self-test discovered two rules whose `condition` lambda can **never
evaluate `True`**, regardless of context. No scenario can cover these
because they are unreachable by construction. They are excluded from the
"100% coverage" target and listed explicitly in `uncovered_rule_ids`.

### `META-AGT-002` (agent-meta)

```python
condition=lambda ctx: (
    ctx.application_type == AgentAppType.CLASSIFICATION
    if hasattr(AgentAppType, "CLASSIFICATION") else False
)
```

`AgentAppType` has no `CLASSIFICATION` member (the agent app-type enum only
has `CUSTOMER_SERVICE`, `DATA_PIPELINE`, `RESEARCH`, `CODING`,
`CONTENT_CREATION`, `WORKFLOW_AUTOMATION`, `DECISION_SUPPORT`, `DEVOPS`,
`SALES`, `SECURITY`, `MULTIMODAL`, `CUSTOM`). `hasattr(...)` is therefore
always `False`, so the whole expression is always `False`.

**Fix (if desired):** replace `AgentAppType.CLASSIFICATION` with an
existing app type that matches the rule's intent (e.g.
`AgentAppType.DATA_PIPELINE` or `AgentAppType.DECISION_SUPPORT`), and drop
the `hasattr` guard.

### `GOOG-AGT-005` (agent-google)

```python
condition=lambda ctx: (
    ctx.application_type in (AgentAppType.MULTIMODAL, ...)
    and ctx.application_type == AgentAppType.MULTIMODAL is False
)
```

This is a Python **chained comparison**: `a == b is False` is parsed as
`(a == b) and (b is False)`. Since `AgentAppType.MULTIMODAL is False` is
always `False` (an enum member is never the singleton `False`), the
trailing `and ... is False` clause is always `False`, making the entire
condition always `False`.

**Fix (if desired):** remove the `is False` chained comparison — likely the
intent was `ctx.application_type != AgentAppType.MULTIMODAL` or simply
dropping that clause entirely.

> **Note:** Fixing these rule conditions was out of scope for this testing
> feature and has **not** been done — they are documented here as findings
> for follow-up.

## Running the tests

```bash
cd /Users/josekurian/AIRulesEngine
python -m pytest tests/test_selftest.py -v
```

`tests/test_selftest.py` covers:

- Every token rule set has 100% coverage (`test_token_overall_coverage_is_complete`)
- Every agent rule set has 100% coverage except the two known dead rules
  (`test_agent_overall_coverage_excludes_known_dead_rules`)
- Each of the 19 rule sets runs the self-test successfully and reports
  positive throughput
- All `/api/test/rules*` and `/api/agent/test/rules*` endpoints return
  correct status codes and payload shapes, including 404s for unknown
  rule sets and 400s for out-of-range `iterations`

## Adding new scenarios

To improve coverage further (e.g. after adding a new rule), add a new named
entry to `TOKEN_SCENARIOS` or `AGENT_SCENARIOS` in
`rules_engine/core/selftest.py` whose field values satisfy the new rule's
condition, then re-run:

```bash
python -m pytest tests/test_selftest.py -v
```

If the new rule still shows up in `uncovered_rule_ids`, double-check the
rule's `condition` lambda — it may have a logic bug similar to the two
documented above.
