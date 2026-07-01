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
