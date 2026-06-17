"""OpenAIAgentTuningRuleSet — GPT/o-series agent optimisation rules.

OpenAI agent strengths:
  • Responses API with built-in web_search, code_interpreter, file_search tools
  • Assistants API for thread/file/run management
  • parallel_tool_calls for concurrent execution
  • o1/o3/o4 reasoning models for planning steps
  • GPT-4o-mini for cheap subagent steps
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
                "Agent calls tools sequentially even when they are independent — "
                "GPT-4o supports parallel_tool_calls for concurrent execution.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    not ctx.parallel_tool_calls
                    and ctx.avg_tool_calls_per_run >= 3
                ),
                RuleAction(
                    "Enable parallel_tool_calls=True in the API call.",
                    "2–4× latency reduction for multi-tool steps",
                    "response = client.chat.completions.create(..., parallel_tool_calls=True)",
                    "https://platform.openai.com/docs/guides/function-calling",
                ),
                ["performance", "tools", "openai"],
            ),
            Rule(
                "OAI-AGT-004", "o-series reasoning model not used for planning",
                "Agent uses a standard GPT model for planning — o1/o3/o4 reasoning models "
                "produce significantly better structured plans for complex agents.",
                Severity.OPTIMIZATION, "planning",
                lambda ctx: (
                    not ctx.extended_thinking
                    and not any(m in ctx.model.lower() for m in ("o1", "o3", "o4"))
                    and ctx.application_type in (
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                        AgentAppType.DECISION_SUPPORT,
                        AgentAppType.SECURITY,
                    )
                ),
                RuleAction(
                    "Use o3 or o4-mini for the planning/orchestration step; GPT-4o-mini for execution.",
                    "Better plan quality; reduces total tool calls via more direct paths",
                    'model="o4-mini"  # planning step; model="gpt-4o-mini"  # execution steps',
                    "https://platform.openai.com/docs/models/o4-mini",
                ),
                ["planning", "reasoning", "openai"],
            ),
            Rule(
                "OAI-AGT-005", "Assistants API not used for stateful agent",
                "Stateful agent managing threads, files, or run history with custom code "
                "when OpenAI's Assistants API handles all of this natively.",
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
                    "Evaluate Assistants API for built-in thread/memory/file management.",
                    "Eliminates custom state management code",
                    "thread = client.beta.threads.create(); run = client.beta.threads.runs.create(...)",
                    "https://platform.openai.com/docs/assistants/overview",
                ),
                ["orchestration", "memory", "openai"],
            ),
            Rule(
                "OAI-AGT-006", "GPT-4o used for all subagent steps",
                "Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks "
                "where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "gpt-4o" in ctx.model.lower()
                    and "mini" not in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Route simple subagent tasks to GPT-4o-mini.",
                    "Up to 94% cost reduction on subagent steps",
                    "subagent_model = 'gpt-4o-mini'",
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
                    "https://openai.github.io/openai-agents-python/",
                ),
                ["orchestration", "multi-agent", "openai"],
            ),
        ]
