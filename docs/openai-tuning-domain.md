# OpenAITuning Domain

The `OpenAITuning` domain adds deterministic checks for optimizing Codex coding
workflows and OpenAI API-backed coding agents. It complements the existing
`token`, `agent`, `enterprise`, and `workforce` domains by focusing on current
OpenAI platform behavior rather than generic provider-agnostic agent tuning.

## Research Inputs

- Current OpenAI latest-model guidance: `gpt-5.5`, Responses API, reasoning
  effort, verbosity, Structured Outputs, prompt caching, hosted tools, tool
  search, phase handling, compaction, and Agents SDK.
- Current OpenAI Codex manual: prompting, best practices, `AGENTS.md`, MCP,
  command rules, hooks, sandbox/approval controls, subagents, review, and
  governance.
- Local enterprise Codex material under
  `/Users/josekurian/EnterpriseCoding/codex` and
  `/Users/josekurian/EnterpriseCoding/codex/tuning`, especially the enterprise
  control-plane and research-engineer tuning manuals.

## Rule Coverage

The initial catalog contains 40 rules:

- Model/API: latest GPT-5.5 baseline, Responses migration, reasoning effort,
  token budgets, incomplete response handling, state strategy, ZDR encrypted
  reasoning, and phase preservation.
- Prompting/output: outcome-first prompts, success criteria, stop conditions,
  process over-specification, current-date boilerplate, Structured Outputs,
  JSON mode migration, and refusal handling.
- Performance/tools: prompt cache layout, `prompt_cache_key`, cached-token
  telemetry, tool search, hosted tools, tool descriptions, MCP allowlists,
  MCP approval modes, and MCP timeouts.
- Codex controls: `AGENTS.md`, instruction sizing, sandbox/approval posture,
  command rules, hooks, plan/goal mode, testing, diff review, observability,
  golden evals, canary/rollback controls, and compaction.

## Usage

```python
from rules_engine import RulesEngine
from rules_engine.rulesets.openai_tuning import OpenAITuningContext, OpenAITuningRuleSet

ctx = OpenAITuningContext(
    model="gpt-5.5",
    api_surface="responses",
    is_coding_workflow=True,
    outcome_first_prompt=True,
    success_criteria_defined=True,
)

report = RulesEngine().register_ruleset(OpenAITuningRuleSet()).evaluate(ctx)
```

The context is intentionally scanner-neutral. Populate it from Codex config,
`AGENTS.md` audits, OpenAI API request templates, trace telemetry, MCP config,
or enterprise rollout metadata.
