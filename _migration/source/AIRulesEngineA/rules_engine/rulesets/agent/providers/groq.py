"""GroqAgentTuningRuleSet — Groq LPU agent optimisation rules.

Groq agent strengths:
  • Ultra-low latency LPU inference (500–800 tokens/sec)
  • Best for real-time, interactive, latency-sensitive agents
  • Supports Llama 3.3 70B, Mixtral 8x7B, Gemma2 27B
  • Competitive pricing with fast inference
  • Function calling support
  • Ideal for time-critical pipelines where latency > cost
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType


@RuleSetRegistry.register
class GroqAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-groq"
    ruleset_name = "Groq LPU — Agent Tuning"
    provider     = "groq"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://console.groq.com/docs/tool-use",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "GROQ-AGT-001", "Groq",
                "Structure static tool schemas and system prompt as a long stable prefix for caching.",
            ),
            Rule(
                "GROQ-AGT-002", "Large model used for latency-insensitive batch steps",
                "Groq's value proposition is ultra-low latency — using it for async "
                "batch steps wastes the premium pricing vs. standard cloud inference.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    not ctx.metadata.get("latency_sensitive", True)
                    and ctx.application_type in (
                        AgentAppType.DATA_PIPELINE,
                        AgentAppType.CONTENT_CREATION,
                    )
                    and ctx.daily_agent_runs > 1000
                ),
                RuleAction(
                    "Reserve Groq for latency-critical steps; use batch APIs for async steps.",
                    "Significant cost reduction by matching inference cost to latency requirements",
                    "Use Groq for interactive steps; Anthropic/OpenAI batch for offline steps",
                    "https://console.groq.com/docs/rate-limits",
                ),
                ["cost", "latency", "groq"],
            ),
            Rule(
                "GROQ-AGT-003", "Groq rate limits not accounted for in agent design",
                "High-throughput agent may hit Groq's requests-per-minute limits "
                "causing agent failures — Groq has stricter rate limits than cloud providers.",
                Severity.WARNING, "reliability",
                lambda ctx: ctx.daily_agent_runs > 5000 and ctx.avg_tool_calls_per_run > 3,
                RuleAction(
                    "Implement rate limit backoff, request queuing, and multi-key rotation for Groq.",
                    "Prevents agent failures from rate limit 429 errors",
                    "@retry(wait=wait_exponential(), retry=retry_if_exception(is_rate_limit))",
                    "https://console.groq.com/docs/rate-limits",
                ),
                ["reliability", "rate-limits", "groq"],
            ),
            Rule(
                "GROQ-AGT-004", "Llama 3.1 8B not used for cheap fast subagent steps",
                "All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); "
                "Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10× lower cost.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "70b" in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Use Llama 70B for orchestration; Llama 8B on Groq for subagent steps.",
                    "10× cost reduction on subagent steps with comparable speed",
                    "subagent_model = 'llama-3.1-8b-instant'  # Groq endpoint",
                ),
                ["cost", "model-routing", "groq"],
            ),
            Rule(
                "GROQ-AGT-005", "Groq not positioned as latency-critical path only",
                "Groq's LPU advantage is latency, not throughput pricing — routing all "
                "traffic through Groq including non-latency-critical steps overspends.",
                Severity.OPTIMIZATION, "cost",
                lambda ctx: (
                    not ctx.model_routing_enabled
                    and ctx.daily_agent_runs > 500
                    and ctx.avg_tool_calls_per_run > 5
                ),
                RuleAction(
                    "Use Groq only for latency-critical LLM steps; route bulk/async steps elsewhere.",
                    "Optimal cost-performance by matching infra to requirements",
                    "router = 'groq' if step.latency_sla < 1s else 'anthropic-batch'",
                ),
                ["cost", "routing", "groq"],
            ),
            Rule(
                "GROQ-AGT-006", "Streaming not used for real-time agent output",
                "Groq's main advantage is time-to-first-token — not streaming negates "
                "this benefit, making users wait for full response before seeing output.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    not ctx.streaming_enabled
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                    )
                ),
                RuleAction(
                    "Enable streaming on Groq to deliver tokens in ~50ms first-token time.",
                    "Dramatically improves perceived responsiveness; leverages Groq's core advantage",
                    "stream=True  # Groq API parameter",
                    "https://console.groq.com/docs/api-reference#chat-completions-create",
                ),
                ["streaming", "performance", "groq"],
            ),
        ]
