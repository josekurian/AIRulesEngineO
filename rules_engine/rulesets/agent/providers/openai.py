"""OpenAIAgentTuningRuleSet — GPT-5 agent optimisation rules.

OpenAI agent strengths:
  • Responses API with built-in web_search, code_interpreter, file_search tools
  • Agents SDK for orchestration, tracing, handoffs, and guardrails
  • parallel_tool_calls for concurrent execution
  • GPT-5.5 reasoning controls for planning and complex coding steps
  • GPT-5 Mini/Nano for cheap subagent steps
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType, MemoryType


@RuleSetRegistry.register
class OpenAIAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-openai"
    ruleset_name = "OpenAI GPT — Agent Tuning"
    provider     = "openai"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://platform.openai.com/docs/guides/agents",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "OAI-AGT-001", "OpenAI",
                "OpenAI auto-caches prompt prefixes ≥1024 tokens at 50% off — "
                "structure tool schemas + system prompt as a long static prefix.",
                "https://platform.openai.com/docs/guides/prompt-caching",
            ),
            Rule(
                "OAI-AGT-002", "Responses API built-in tools not evaluated",
                "Agent implements custom search/code/file tools when OpenAI's Responses API "
                "provides managed web_search, code_interpreter, and file_search natively.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: ctx.application_type in (
                    AgentAppType.RESEARCH,
                    AgentAppType.CODING,
                    AgentAppType.DATA_PIPELINE,
                ),
                RuleAction(
                    "Use Responses API built-in tools to reduce custom tool maintenance.",
                    "Eliminates custom tool code; built-in tools are optimised and updated by OpenAI",
                    'tools=[{"type":"web_search_preview"},{"type":"code_interpreter"}]',
                    "https://platform.openai.com/docs/guides/responses-vs-chat-completions",
                ),
                ["tools", "responses-api", "openai"],
            ),
            Rule(
                "OAI-AGT-003", "parallel_tool_calls disabled",
                "Agent calls tools sequentially even when they are independent. "
                "Responses API and GPT-5.5 tool workflows support parallel tool execution.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    not ctx.parallel_tool_calls
                    and ctx.avg_tool_calls_per_run >= 3
                ),
                RuleAction(
                    "Enable parallel_tool_calls=True in the API call.",
                    "2–4× latency reduction for multi-tool steps",
                    "response = client.responses.create(..., parallel_tool_calls=True)",
                    "https://developers.openai.com/api/docs/guides/tools",
                ),
                ["performance", "tools", "openai"],
            ),
            Rule(
                "OAI-AGT-004", "GPT-5.5 reasoning controls not used for planning",
                "Agent uses a low-capability or non-reasoning configuration for planning. "
                "GPT-5.5 with tuned reasoning effort is better suited to complex coding, "
                "research, security, and tool-heavy orchestration.",
                Severity.OPTIMIZATION, "planning",
                lambda ctx: (
                    not ctx.extended_thinking
                    and "gpt-5.5" not in ctx.model.lower()
                    and ctx.application_type in (
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                        AgentAppType.DECISION_SUPPORT,
                        AgentAppType.SECURITY,
                    )
                ),
                RuleAction(
                    "Use GPT-5.5 with medium or high reasoning effort for planning/orchestration; "
                    "route simple execution steps to GPT-5 Mini or Nano.",
                    "Better plan quality while keeping simple subagent steps cost efficient",
                    'model="gpt-5.5", reasoning={"effort": "medium"}  # route simple steps to gpt-5-mini',
                    "https://developers.openai.com/api/docs/guides/latest-model",
                ),
                ["planning", "reasoning", "openai"],
            ),
            Rule(
                "OAI-AGT-005", "Agents SDK not used for stateful agent",
                "Stateful agent managing threads, files, or run history with custom code "
                "when OpenAI's Agents SDK and Responses API state controls provide supported orchestration patterns.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: (
                    ctx.memory_type in (MemoryType.NONE, MemoryType.BUFFER)
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                    )
                ),
                RuleAction(
                    "Evaluate the Agents SDK and Responses API state handling for orchestration, tracing, and handoffs.",
                    "Reduces custom state management and improves observability",
                    "from agents import Agent, Runner; result = Runner.run(agent, input)",
                    "https://developers.openai.com/api/docs/guides/agents",
                ),
                ["orchestration", "memory", "openai"],
            ),
            Rule(
                "OAI-AGT-006", "Flagship model used for all subagent steps",
                "A flagship model is handling simple subagent tasks where GPT-5 Mini or Nano "
                "is likely sufficient after evals.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    any(model in ctx.model.lower() for model in ("gpt-5.5", "gpt-5-pro", "gpt-4o"))
                    and "mini" not in ctx.model.lower()
                    and "nano" not in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Route simple subagent tasks to GPT-5 Mini or GPT-5 Nano after eval validation.",
                    "Large cost reduction on subagent steps",
                    "subagent_model = 'gpt-5-mini'",
                ),
                ["cost", "model-routing", "openai"],
            ),
            Rule(
                "OAI-AGT-007", "OpenAI Swarm / Agents SDK not evaluated",
                "Multi-agent system built with custom orchestration code; OpenAI's "
                "Agents SDK provides handoffs, guardrails, and tracing out of the box.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: ctx.is_multi_agent,
                RuleAction(
                    "Evaluate the OpenAI Agents SDK for multi-agent orchestration.",
                    "Built-in handoffs, guardrails, and LangSmith-compatible tracing",
                    "from agents import Agent, Runner; runner = Runner.run(agent, input)",
                    "https://developers.openai.com/api/docs/guides/agents",
                ),
                ["orchestration", "multi-agent", "openai"],
            ),
        ]
