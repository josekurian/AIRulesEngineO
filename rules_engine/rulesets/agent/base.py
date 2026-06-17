"""BaseAgentTuningRuleSet — universal AI agent optimisation rules.

These rules apply regardless of provider.  Provider-specific subclasses
extend _build_rules() with additional checks for their platform's features.
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.rulesets.agent.context import AgentTuningContext, AgentAppType, AgentType, MemoryType


class BaseAgentTuningRuleSet(BaseRuleSet):
    ruleset_id   = "agent-base"
    ruleset_name = "Agent Tuning Base"
    provider     = "*"

    def _build_rules(self) -> list[Rule]:
        """Universal agent optimisation rules — provider-agnostic."""
        return [
            # ── Safety / Reliability ──────────────────────────────────────
            Rule(
                "AGT-U-001", "No maximum iteration limit",
                "Agent has no max_iterations cap — a stuck tool loop can run indefinitely, "
                "consuming unlimited tokens and budget.",
                Severity.CRITICAL, "reliability",
                lambda ctx: ctx.max_iterations == 0,
                RuleAction(
                    "Set max_iterations (recommended: 10–25 for most agents).",
                    "Prevents runaway token spend from infinite loops",
                    "agent = Agent(..., max_iterations=15)",
                ),
                ["safety", "reliability", "universal"],
            ),
            Rule(
                "AGT-U-002", "No per-run token budget",
                "No token_budget_per_run configured; a single agent run can exhaust "
                "your entire monthly budget on pathological inputs.",
                Severity.CRITICAL, "governance",
                lambda ctx: ctx.token_budget_per_run == 0 and ctx.daily_agent_runs > 0,
                RuleAction(
                    "Set a per-run token budget and raise a BudgetExceededError when hit.",
                    "Hard cap on per-run cost overruns",
                    "if used_tokens > token_budget: raise BudgetExceededError()",
                ),
                ["governance", "cost", "universal"],
            ),
            Rule(
                "AGT-U-003", "No observability / tracing",
                "Agent runs produce no traces or structured logs — impossible to debug "
                "failures, measure latency, or audit decisions.",
                Severity.CRITICAL, "observability",
                lambda ctx: not ctx.observability_enabled,
                RuleAction(
                    "Integrate LangSmith, Arize Phoenix, Weights & Biases, or native provider tracing.",
                    "Essential for debugging and cost attribution",
                    "os.environ['LANGCHAIN_TRACING_V2'] = 'true'",
                ),
                ["observability", "debugging", "universal"],
            ),
            Rule(
                "AGT-U-004", "No guardrails configured",
                "Agent has no input/output safety filters — vulnerable to prompt injection, "
                "data exfiltration, and policy violations.",
                Severity.CRITICAL, "safety",
                lambda ctx: not ctx.guardrails_enabled,
                RuleAction(
                    "Add input validation, output filtering, and injection detection.",
                    "Prevents costly incidents and compliance violations",
                    "Use Guardrails AI, NeMo Guardrails, or provider-native safety APIs.",
                ),
                ["safety", "security", "universal"],
            ),
            Rule(
                "AGT-U-005", "Tool list too large for reliable selection",
                "Agent has >20 tools — LLM tool selection accuracy degrades significantly "
                "above this threshold, causing wrong-tool calls and retries.",
                Severity.WARNING, "tool-management",
                lambda ctx: ctx.tool_count > 20,
                RuleAction(
                    "Group tools into toolkits; use dynamic tool selection to surface only relevant tools.",
                    "20–40% fewer failed tool calls",
                    "Use embeddings to retrieve top-k relevant tools per query.",
                ),
                ["tools", "accuracy", "universal"],
            ),
            Rule(
                "AGT-U-006", "No tool call timeout",
                "Tool calls have no timeout — a hanging external API blocks the entire "
                "agent run and holds open LLM context.",
                Severity.WARNING, "reliability",
                lambda ctx: ctx.tool_timeout_ms == 0 and ctx.avg_tool_calls_per_run > 0,
                RuleAction(
                    "Set tool_timeout_ms (recommended: 5,000–15,000 ms per tool call).",
                    "Prevents hung agent runs and context leaks",
                    "@tool(timeout=10.0)  # LangChain timeout decorator",
                ),
                ["reliability", "tools", "universal"],
            ),
            Rule(
                "AGT-U-007", "No memory for multi-turn or stateful agent",
                "Agent that handles multi-turn workflows has no memory — each run starts "
                "from scratch, losing context and requiring repeated tool calls.",
                Severity.WARNING, "memory",
                lambda ctx: (
                    ctx.memory_type == MemoryType.NONE
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                        AgentAppType.SALES,
                    )
                ),
                RuleAction(
                    "Add at minimum a buffer memory; use vector memory for long-horizon agents.",
                    "Reduces redundant tool calls by 30–60%",
                    "memory = ConversationSummaryBufferMemory(max_token_limit=2000)",
                ),
                ["memory", "efficiency", "universal"],
            ),
            Rule(
                "AGT-U-008", "No planning for complex multi-step tasks",
                "Agent jumps straight to tool use without generating a plan — leads to "
                "inefficient paths, backtracking, and wasted tool calls.",
                Severity.WARNING, "planning",
                lambda ctx: (
                    not ctx.planning_enabled
                    and ctx.application_type in (
                        AgentAppType.RESEARCH,
                        AgentAppType.CODING,
                        AgentAppType.DATA_PIPELINE,
                        AgentAppType.DEVOPS,
                        AgentAppType.WORKFLOW_AUTOMATION,
                    )
                ),
                RuleAction(
                    "Add a planning step: generate a structured plan before tool execution.",
                    "20–50% fewer total tool calls via more direct execution paths",
                    "system='First write a step-by-step plan, then execute it.'",
                ),
                ["planning", "efficiency", "universal"],
            ),
            Rule(
                "AGT-U-009", "No reflection / self-critique loop",
                "Agent outputs are not self-evaluated before delivery — errors and "
                "hallucinations pass through unchecked.",
                Severity.OPTIMIZATION, "quality",
                lambda ctx: (
                    not ctx.reflection_enabled
                    and ctx.application_type in (
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                        AgentAppType.DECISION_SUPPORT,
                        AgentAppType.SECURITY,
                    )
                ),
                RuleAction(
                    "Add a reflection step: prompt agent to critique its own output before finalising.",
                    "Reduces hallucination rate by 15–35%",
                    "system='After generating your answer, critique it for errors and revise.'",
                ),
                ["quality", "reflection", "universal"],
            ),
            Rule(
                "AGT-U-010", "Sequential tool execution for parallelisable tasks",
                "Tools are called one-at-a-time when many could run in parallel, "
                "multiplying latency linearly with the number of tools called.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    not ctx.parallel_tool_calls
                    and ctx.avg_tool_calls_per_run >= 3
                ),
                RuleAction(
                    "Enable parallel tool calling; use asyncio.gather() for concurrent tool execution.",
                    "2–5× latency reduction for multi-tool runs",
                    "results = await asyncio.gather(*[tool(a) for a in args])",
                ),
                ["performance", "latency", "tools", "universal"],
            ),
            Rule(
                "AGT-U-011", "No checkpoint / resume capability",
                "Long-running agent has no checkpoint — any failure restarts the entire run, "
                "wasting all tokens and tool calls from the interrupted session.",
                Severity.WARNING, "reliability",
                lambda ctx: (
                    not ctx.checkpoint_enabled
                    and ctx.avg_tool_calls_per_run >= 5
                ),
                RuleAction(
                    "Persist agent state after each tool call; resume from last checkpoint on failure.",
                    "Eliminates wasted tokens from failed long-running runs",
                    "agent.save_state(path); agent = Agent.load_state(path)",
                ),
                ["reliability", "checkpointing", "universal"],
            ),
            Rule(
                "AGT-U-012", "No fallback model configured",
                "Agent has a single model with no fallback — provider outages or "
                "rate-limit surges cause 100% failure with no graceful degradation.",
                Severity.WARNING, "reliability",
                lambda ctx: not ctx.fallback_model_enabled and ctx.daily_agent_runs > 100,
                RuleAction(
                    "Configure a fallback model (e.g., primary=Opus → fallback=Sonnet).",
                    "Maintains uptime during provider incidents",
                    "model = primary_model if available else fallback_model",
                ),
                ["reliability", "fallback", "universal"],
            ),
            Rule(
                "AGT-U-013", "No model routing for hierarchical agent",
                "All agents in a multi-agent system use the same expensive model — "
                "simple subagent tasks don't need flagship model capability.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                    and not ctx.subagent_model
                ),
                RuleAction(
                    "Use a powerful orchestrator model + lighter subagent models.",
                    "40–70% cost reduction on subagent token spend",
                    "orchestrator=claude-opus, subagents=claude-haiku",
                ),
                ["cost", "model-routing", "universal"],
            ),
            Rule(
                "AGT-U-014", "No human-in-the-loop for high-stakes decisions",
                "Agent autonomously executes high-impact actions (code deployment, "
                "payments, data deletion) without human approval.",
                Severity.WARNING, "safety",
                lambda ctx: (
                    not ctx.human_in_the_loop
                    and ctx.application_type in (
                        AgentAppType.DEVOPS,
                        AgentAppType.SECURITY,
                        AgentAppType.SALES,
                        AgentAppType.DECISION_SUPPORT,
                    )
                ),
                RuleAction(
                    "Add approval gates before irreversible actions (deploy, delete, send).",
                    "Prevents costly autonomous mistakes",
                    "if action.is_irreversible: await human_approval(action)",
                ),
                ["safety", "human-oversight", "universal"],
            ),
            Rule(
                "AGT-U-015", "Memory not compressed for long-running agent",
                "Agent accumulates raw message history without compression — "
                "context window fills up, causing truncation or 400 errors.",
                Severity.OPTIMIZATION, "memory",
                lambda ctx: (
                    ctx.memory_type in (MemoryType.BUFFER, MemoryType.NONE)
                    and not ctx.memory_compression_enabled
                    and ctx.agent_state_tokens > 10_000
                ),
                RuleAction(
                    "Enable memory compression: summarise older turns with a cheap model.",
                    "60–80% reduction in memory token footprint",
                    "memory = ConversationSummaryBufferMemory(llm=cheap_model, max_token_limit=2000)",
                ),
                ["memory", "context-management", "universal"],
            ),
        ]

    # ── Shared rule factory helpers ────────────────────────────────────────

    @staticmethod
    def _make_orchestration_rule(rule_id: str, provider: str, platform: str, docs: str = "") -> Rule:
        return Rule(
            rule_id,
            f"Native agent orchestration not used ({provider})",
            f"{provider} offers {platform} for managed agent orchestration with built-in "
            "memory, tracing, and tool management — using custom orchestration misses these.",
            Severity.OPTIMIZATION, "orchestration",
            lambda ctx: True,  # Always suggest native orchestration
            RuleAction(
                f"Evaluate {platform} for agent orchestration.",
                "Reduced operational overhead + native observability",
                f"See {docs}" if docs else "",
                docs,
            ),
            ["orchestration", provider.lower()],
        )

    @staticmethod
    def _make_caching_rule(rule_id: str, provider: str, hint: str, docs: str = "") -> Rule:
        return Rule(
            rule_id,
            f"Agent system prompt not cached ({provider})",
            f"Agent tool definitions and system prompt repeat on every step — "
            f"caching available on {provider} but not enabled.",
            Severity.CRITICAL, "caching",
            lambda ctx: not ctx.prompt_caching_enabled,
            RuleAction(
                f"Enable prompt caching on {provider} for the agent system prompt and tool schemas.",
                "50–90% reduction in per-step input token cost",
                hint,
                docs,
            ),
            ["caching", "cost", provider.lower()],
        )
