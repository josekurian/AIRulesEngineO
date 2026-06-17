# Codex Agent Tuning Integration

Codex agents should consult AIRulesEngineO before starting coding work that can
change cost, latency, model choice, tool use, or governance posture.

## Required Agent Flow

1. Build a small facts object for the coding task.
2. Call `recommend_codex_tuning_parameters`.
3. Apply the returned settings unless a human override or eval result justifies a different choice.
4. Run `evaluate_urf_catalog` with `rule_type=openai-tuning` before finalizing high-impact or long-running changes.
5. Record token, cached-token, latency, cost, eval, and accepted-change telemetry.

## Recommended Facts

```json
{
  "task_complexity": "simple | standard | complex | security-review | deep-research | long-running",
  "budget_priority": "minimize-cost | balanced | maximize-quality",
  "expected_input_tokens": 2400,
  "tool_count": 8,
  "is_tool_heavy": false,
  "is_long_running": false,
  "high_risk_environment": false,
  "requires_structured_output": true,
  "repeated_static_context": true
}
```

## Default Settings Policy

- Use the Responses API for coding agents, tool use, reasoning, and multi-turn state.
- Use `gpt-5.4-mini` with low reasoning for simple or standard work when cost or latency is the priority and risk is low.
- Use `gpt-5.5` for complex, tool-heavy, long-running, security-review, or regulated work.
- Start GPT-5.5 at medium reasoning for balanced complex work; use high or xhigh only when evals show measurable quality gain.
- Set `text.verbosity` to `low` for internal coding-agent work unless the user requests a longer report.
- Put stable instructions and repository context first, dynamic user details last, and reuse `prompt_cache_key` for repeated coding flows.
- Enable tool search when the available tool surface is large.
- Use compaction for long-running agents and preserve response phase/state between turns.

## Weekly Update Policy

The weekly maintenance agent must review OpenAITuning coverage alongside token,
agent, enterprise automation, and workforce rules. It should propose new rules
only when they are executable, auditable, and tied to official provider guidance
or measured eval/telemetry evidence.

The weekly report should specifically check for:

- New OpenAI model, prompting, reasoning, caching, tool, and Agents SDK guidance.
- Cost-per-accepted-change regressions.
- Cached-token ratio regressions.
- Reasoning effort increases without eval-backed quality gains.
- Long-running agent failures caused by missing compaction or state handling.
- Tool catalog growth that should use tool search or hosted tools.
