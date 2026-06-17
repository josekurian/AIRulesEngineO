# AIRulesEngineA

A robust, scalable Python rules evaluation framework with **TokenRuleSets**
and **AgentTuningRuleSets** for optimizing AI token usage and agent
configurations across all major foundation model providers — plus a
Claude-powered **Supervisor + specialist agent** layer that turns
deterministic rule violations into prioritized, natural-language reports.

This is a self-contained fork of AIRulesEngine: the full deterministic
engine (19 rule sets, 359 rules), API, and tests, plus a new multi-agent
layer in `rules_engine/agents/`. See [`docs/AGENTS.md`](docs/AGENTS.md) for
the agent architecture and `/api/agents/*` endpoints.

## Structure

```
AIRulesEngineA/
├── rules_engine/
│   ├── core/
│   │   ├── rule.py          # Rule, Severity, RuleAction
│   │   ├── ruleset.py       # BaseRuleSet (abstract)
│   │   ├── engine.py        # RulesEngine
│   │   ├── result.py        # RuleViolation, RuleSetResult, EngineReport
│   │   ├── registry.py      # RuleSetRegistry
│   │   └── selftest.py      # Rule self-test / coverage / benchmark module
│   ├── rulesets/
│   │   ├── token/
│   │   │   ├── context.py   # TokenUsageContext, ApplicationType
│   │   │   ├── base.py      # BaseTokenRuleSet + universal rules
│   │   │   ├── token_registry.py
│   │   │   └── providers/
│   │   │       ├── anthropic.py   # Claude Haiku/Sonnet/Opus
│   │   │       ├── openai.py      # GPT-5 Mini → GPT-5.5
│   │   │       ├── google.py      # Gemini Flash → Gemini 3.1 Pro
│   │   │       ├── microsoft.py   # Azure OpenAI + PTUs
│   │   │       ├── aws.py         # Amazon Bedrock
│   │   │       ├── cohere.py      # Command R/R+, Embed, Rerank
│   │   │       ├── xai.py         # Grok-3, Grok-3-mini
│   │   │       ├── meta.py        # Llama 3.x / Llama 4
│   │   │       └── mistral.py     # Mistral Large/Small, Codestral
│   │   └── agent/            # AgentTuningRuleSets (10 providers/frameworks, 215 rules)
│   └── agents/                # Supervisor + specialist Claude agents
│       ├── base.py            # BaseAgent, ToolSpec, AgentRunResult
│       ├── context_builders.py
│       ├── tools.py           # evaluate_token_rules, evaluate_agent_rules, ...
│       ├── specialists.py     # TokenOptimizationAgent, AgentTuningAgent
│       └── supervisor.py       # SupervisorAgent
├── api/
│   ├── main.py                # FastAPI app: /api/evaluate, /api/agent/*, /api/agents/*, /api/test/*
│   ├── models.py
│   └── rule_overrides.py
├── examples/
│   ├── basic_usage.py       # Single provider evaluation
│   ├── multi_provider.py    # All providers + ranking
│   └── custom_ruleset.py    # How to add new rule set types
├── docs/
│   ├── AGENTS.md             # Supervisor/specialist agent architecture + API
│   └── TESTING.md            # Self-test/benchmark coverage and results
└── tests/
    ├── test_engine.py
    ├── test_token_rules.py
    ├── test_selftest.py
    └── test_agents.py         # Multi-agent layer (FakeClient, no API calls)
```

## Quick Start

```python
from rules_engine import RulesEngine
from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType

ctx = TokenUsageContext(
    provider="anthropic",
    model="claude-sonnet-4-6",
    input_tokens=8000,
    output_tokens=2000,
    system_prompt_tokens=2500,
    prompt_caching_enabled=False,   # will trigger ANTH-001
    max_tokens_set=False,           # will trigger TOK-U-001
    application_type=ApplicationType.CHATBOT,
    daily_requests=50_000,
)

ruleset = TokenRuleSetRegistry.get("anthropic")
result = ruleset.evaluate(ctx)
print(result.summary())
```

## Run Examples

```bash
cd /Users/josekurian/AIRulesEngine
python examples/basic_usage.py
python examples/multi_provider.py
python examples/custom_ruleset.py
```

## Run Tests

```bash
cd /Users/josekurian/AnthropicTemplate/AIRulesEngineA
pip install pytest
python -m pytest tests/ -v
```

## Rule Self-Test & Performance Benchmark

Every rule across all 19 rule sets (9 token-optimization + 10 agent-tuning
providers) is verified for correctness and benchmarked for throughput via
`/api/test/rules*` and `/api/agent/test/rules*` endpoints — see
[`docs/TESTING.md`](docs/TESTING.md) for details, results, and known
findings.

## Multi-Agent Layer (Supervisor + Specialists)

A Claude-powered agent layer sits on top of the deterministic engine: a
`SupervisorAgent` routes evaluation requests to a `TokenOptimizationAgent`
and/or `AgentTuningAgent`, each of which calls the rule engine as a tool and
produces a prioritized, natural-language report. Exposed via
`/api/agents/evaluate`, `/api/agents/token/evaluate`,
`/api/agents/agent-tuning/evaluate`, and `/api/agents/status`.

Requires `ANTHROPIC_API_KEY`:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
```

See [`docs/AGENTS.md`](docs/AGENTS.md) for the full architecture, request/response
shapes, and testing approach (mocked Anthropic client, no real API calls).

## Adding a New Rule Set Type

1. Create `rules_engine/rulesets/safety/` (or any type name)
2. Define a context dataclass
3. Subclass `BaseRuleSet`, set `ruleset_id`, implement `_build_rules()`
4. Decorate with `@RuleSetRegistry.register`
5. See `examples/custom_ruleset.py` for a full walkthrough

## Providers Covered

| Provider     | Rule Set ID         | Notes |
|--------------|---------------------|-------|
| Anthropic    | `token-anthropic`   | Claude Haiku/Sonnet/Opus, caching, batches |
| OpenAI       | `token-openai`      | GPT-5 Mini→Pro, long-ctx surcharge |
| Google       | `token-google`      | Gemini Flash→Pro, 200K cliff |
| Microsoft    | `token-microsoft`   | Azure OpenAI, PTUs, infra overhead |
| AWS          | `token-aws`         | Bedrock, batch inference, PTUs |
| Cohere       | `token-cohere`      | Command R/R+, Rerank, Embed |
| xAI          | `token-xai`         | Grok-3, Grok-3-mini, live search |
| Meta         | `token-meta`        | Llama self-hosted + managed |
| Mistral      | `token-mistral`     | Mistral Large/Small, Codestral, MoE |

> Note: "SpaceX" was mapped to **xAI** (Elon Musk's AI company, makers of Grok).
> SpaceX does not produce foundation AI models.
