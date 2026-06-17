# Phase 3 OpenAI AI Layer

## Purpose

Phase 3 adds the first OpenAI-native AI layer around the deterministic rule runtime. It does not replace deterministic evaluation. The model is allowed to route, summarize, prioritize, and explain, while local tools remain responsible for catalog validation and rule evaluation.

## Implemented Components

- `OpenAIResponsesAdapter`
  Wraps `client.responses.create`, configures `gpt-5.5` by default, supports reasoning effort, verbosity, prompt cache key, function tools, and Structured Outputs.

- `ToolRegistry`
  Registers local function tools and exposes OpenAI-compatible function schemas.

- `RuleEngineReportAgent`
  Builds a structured request, gives the model deterministic tools, and validates the final output as `AgentReport`.

- `AgentReport`
  Structured output contract for summaries, findings, next steps, and tool-call traces.

## Local Function Tools

- `evaluate_urf_catalog`
- `list_rulesets`
- `search_rules`
- `explain_rule`
- `validate_catalog`
- `compare_catalog_versions`
- `recommend_remediation`

## Runtime Safety

- Tool execution is local Python code.
- Tool handler exceptions are returned as structured error objects.
- The OpenAI SDK is imported lazily.
- Tests use fake clients and do not call the network.
- Final report parsing uses Pydantic validation.

## Phase 3 Limitations

- The current agent is a single report agent, not yet a multi-agent specialist graph.
- Agents SDK handoffs, guardrails, human approvals, and tracing integrations are planned follow-ons.
- Deterministic Python rulesets beyond the URF catalog are not yet rebuilt in the root package.

## Verification

Run:

```bash
python3 -m pytest tests -q
```

Expected:

```text
45 passed
```
