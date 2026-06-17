# Multi-Agent Layer (Supervisor + Specialists)

AIRulesEngineA extends the deterministic AIRulesEngine with a Claude-powered
agent layer in `rules_engine/agents/`. The deterministic `RulesEngine`
remains the source of truth for rule evaluation — Claude agents call it as a
**tool**, then use the model to classify/route requests and turn raw
violations into prioritized, natural-language reports.

This implements the Universal Rule Format "Execution Pattern" end to end:

1. **Load** — rule registries (`TokenRuleSetRegistry`, `AgentTuningRuleSetRegistry`)
   are populated at import time, exactly as in the base engine.
2. **Filter** — each specialist's tool selects the relevant rule set(s) by
   provider, or evaluates all of them if the provider is unknown/omitted.
3. **Evaluate** — `RulesEngine.evaluate()` runs every rule's `condition`
   against the supplied context.
4-5. **THEN / ELSE** — violations (THEN) and passes (ELSE / "no violation")
   become `EngineReport.as_dict()`, returned to the calling agent.
6. **Persist** — `AgentRunResult.tool_calls` is a full trace of every
   agent → tool call (including nested specialist calls), suitable for
   logging/auditing.

## Architecture

```
                 ┌─────────────────────┐
   request  ──▶  │   SupervisorAgent    │
                 │  (claude-sonnet-4-6) │
                 └─────────┬───────────┘
                            │ tools:
              ┌─────────────┴─────────────┐
              │ consult_token_optimization_agent
              │ consult_agent_tuning_agent
              ▼                            ▼
   ┌────────────────────────┐   ┌────────────────────────┐
   │ TokenOptimizationAgent  │   │   AgentTuningAgent      │
   │  tools:                 │   │   tools:                │
   │   evaluate_token_rules  │   │   evaluate_agent_rules  │
   │   list_token_providers  │   │   list_agent_providers  │
   └───────────┬─────────────┘   └───────────┬─────────────┘
               │                              │
               ▼                              ▼
        RulesEngine.evaluate()         RulesEngine.evaluate()
        (144 rules, 9 providers)       (215 rules, 10 providers)
```

### Components (`rules_engine/agents/`)

- **`base.py`** — `BaseAgent`, `ToolSpec`, `AgentRunResult`. Implements the
  standard Anthropic "messages + tools" loop (`run()`), with an injectable
  `client` so tests can supply a fake/mock `anthropic.Anthropic`-shaped
  object instead of making real API calls. `DEFAULT_MODEL =
  "claude-sonnet-4-6"`, `MAX_TOOL_TURNS = 6`.
- **`context_builders.py`** — `build_token_context(dict) -> TokenUsageContext`
  and `build_agent_context(dict) -> AgentTuningContext`, converting
  agent/tool-supplied dicts into the dataclasses the rule engine expects
  (with safe enum coercion).
- **`tools.py`** — tool handlers and `ToolSpec`s that wrap the deterministic
  engine: `evaluate_token_rules`, `evaluate_agent_rules`,
  `list_token_providers`, `list_agent_providers`. Each `evaluate_*` handler
  returns `EngineReport.as_dict()` — the same shape as `/api/evaluate` and
  `/api/agent/evaluate`.
- **`specialists.py`** — `TokenOptimizationAgent` (144 rules / 9 providers)
  and `AgentTuningAgent` (215 rules / 10 providers/frameworks). Each has a
  system prompt instructing it to always call its `evaluate_*` tool before
  responding, then summarize as a headline + up to 6 prioritized findings
  citing `rule_id`s.
- **`supervisor.py`** — `SupervisorAgent`. Reads a free-form request plus
  optional `token_context` / `agent_context`, decides which specialist(s) to
  consult (one or both), and synthesizes a consolidated report with an
  executive summary, per-domain findings, and a "Top 3 Next Steps" list.

## API Endpoints

All endpoints live under `/api/agents/*` and require `ANTHROPIC_API_KEY` to
be set in the environment (except `/api/agents/status`, which only reports
whether the key is configured).

### `GET /api/agents/status`

No API key required. Returns:

```json
{
  "anthropic_api_key_configured": false,
  "model": "claude-sonnet-4-6",
  "agents": [
    {"name": "supervisor_agent", "description": "...", "tools": ["consult_token_optimization_agent", "consult_agent_tuning_agent"]},
    {"name": "token_optimization_agent", "description": "...", "tools": ["evaluate_token_rules", "list_token_providers"]},
    {"name": "agent_tuning_agent", "description": "...", "tools": ["evaluate_agent_rules", "list_agent_providers"]}
  ]
}
```

### `POST /api/agents/evaluate`

Full Supervisor-orchestrated evaluation. The Supervisor decides whether to
consult the token specialist, the agent-tuning specialist, or both.

Request body (`AgentEvaluationRequest`):

```json
{
  "request_text": "We're seeing high costs on our OpenAI agent — can you check both token usage and the agent's tool/memory setup?",
  "token_context": {"provider": "openai", "model": "gpt-5", "input_tokens": 50000, "prompt_caching_enabled": false},
  "agent_context": {"provider": "openai", "framework": "custom", "max_iterations": 50, "memory_type": "none"},
  "model": null
}
```

Response (`AgentEvaluationResponse`):

```json
{
  "final_text": "1. Executive summary ...\n2. Token Optimization ...\n3. Agent Tuning ...\n4. Top 3 Next Steps ...",
  "tool_calls": [
    {"agent": "supervisor_agent", "tool": "consult_token_optimization_agent", "input": {...}, "result": {"specialist": "token_optimization_agent", "report": "...", "tool_calls": [...]}},
    {"agent": "supervisor_agent", "tool": "consult_agent_tuning_agent", "input": {...}, "result": {"specialist": "agent_tuning_agent", "report": "...", "tool_calls": [...]}}
  ]
}
```

Note: each specialist's own `evaluate_*` tool calls (with the full
`EngineReport.as_dict()`) are nested inside `tool_calls[i]["result"]["tool_calls"]`.

### `POST /api/agents/token/evaluate`

Runs only `TokenOptimizationAgent` — a single specialist call, cheaper than
the full Supervisor flow when token cost is the only concern. Same request
body shape (`token_context` / `request_text` are used; `agent_context` is
ignored).

### `POST /api/agents/agent-tuning/evaluate`

Runs only `AgentTuningAgent`. Same request body shape (`agent_context` /
`request_text` are used; `token_context` is ignored).

### Error handling

If the Anthropic API call fails for any reason (most commonly a missing or
invalid `ANTHROPIC_API_KEY`), all three `evaluate` endpoints return
`503 Service Unavailable` with a `detail` message — they never fall back to
guessing or fabricating findings.

## Configuration

Set your API key before starting the server:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

Optionally override the model per-request via the `"model"` field in the
request body (e.g. `"claude-haiku-4-5-20251001"` for a cheaper/faster run).

## Testing

`tests/test_agents.py` covers the agent layer entirely with a `FakeClient`
(built from `types.SimpleNamespace`) that scripts `messages.create()`
responses — no real API calls or `ANTHROPIC_API_KEY` required:

- `BaseAgent` tool dispatch (unknown tool, handler exceptions, multi-turn
  tool-use loops, max-turns guard).
- `TokenOptimizationAgent` / `AgentTuningAgent` calling the **real**
  deterministic `RulesEngine` via their tools (only the LLM response is
  faked).
- `SupervisorAgent` routing — consulting one or both specialists and
  aggregating nested tool-call traces.
- FastAPI endpoints (`/api/agents/status`, `/api/agents/evaluate`,
  `/api/agents/token/evaluate`, `/api/agents/agent-tuning/evaluate`),
  including the `503` error path, using `monkeypatch` to inject fake-client
  agents via the `_make_supervisor_agent` / `_make_token_agent` /
  `_make_agent_tuning_agent` factory functions in `api/main.py`.

```bash
cd /Users/josekurian/AnthropicTemplate/AIRulesEngineA
python -m pytest tests/test_agents.py -v
```
