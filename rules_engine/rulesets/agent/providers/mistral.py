"""MistralAgentTuningRuleSet — Mistral AI agent optimisation rules.

Mistral agent strengths:
  • Mistral Large 2 for complex orchestration (strong function calling)
  • Mistral Small / Ministral 3B for ultra-cheap subagent steps
  • Parallel function calling support across all instruction-tuned models
  • Le Chat agents platform for no-code agent building
  • Agents API (beta) for managed tool use and state
  • Open-weight Mistral 7B / Mixtral 8x22B for self-hosted deployments
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType


@RuleSetRegistry.register
class MistralAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-mistral"
    ruleset_name = "Mistral AI — Agent Tuning"
    provider     = "mistral"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://docs.mistral.ai/capabilities/agents/",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "MIST-AGT-001", "Mistral",
                "Mistral supports prefix caching on stable prompt prefixes for tool schemas.",
            ),
            Rule(
                "MIST-AGT-002", "Parallel function calling not enabled",
                "Mistral models support parallel function calling but the agent calls "
                "tools sequentially, multiplying latency needlessly.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    not ctx.parallel_tool_calls
                    and ctx.avg_tool_calls_per_run >= 3
                ),
                RuleAction(
                    "Set parallel_tool_calls=True in Mistral API tool_choice configuration.",
                    "2–4× latency reduction on multi-tool agent steps",
                    'tool_choice="any"  # enables parallel calls in Mistral',
                    "https://docs.mistral.ai/capabilities/function_calling/",
                ),
                ["performance", "tools", "mistral"],
            ),
            Rule(
                "MIST-AGT-003", "Mistral Large used for all steps",
                "Mistral Large ($2/$6 per MTok) used for simple subagent tasks where "
                "Ministral 3B ($0.04/$0.04) or Mistral Small suffices.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "large" in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Use Mistral Large for orchestration; Ministral 3B/8B for subagent execution.",
                    "Up to 98% cost reduction on subagent steps",
                    "subagent_model = 'ministral-3b-latest'",
                    "https://docs.mistral.ai/getting-started/models/",
                ),
                ["cost", "model-routing", "mistral"],
            ),
            Rule(
                "MIST-AGT-004", "Mistral Agents API not evaluated",
                "Agent state management built with custom code; Mistral Agents API "
                "(beta) provides managed conversations, tool calling, and handoffs.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: True,
                RuleAction(
                    "Evaluate Mistral Agents API for managed agent orchestration.",
                    "Native conversation management + tool orchestration",
                    "agent = client.beta.agents.create(model=..., tools=[...])",
                    "https://docs.mistral.ai/capabilities/agents/",
                ),
                ["orchestration", "agents-api", "mistral"],
            ),
            Rule(
                "MIST-AGT-005", "Mixtral 8x22B not considered for high-throughput agents",
                "High-throughput agent workload on dense models; Mixtral MoE architecture "
                "provides better token throughput at lower cost for latency-sensitive agents.",
                Severity.OPTIMIZATION, "model-config",
                lambda ctx: (
                    ctx.daily_agent_runs > 2000
                    and "mixtral" not in ctx.model.lower()
                    and ctx.metadata.get("deployment") == "self_hosted"
                ),
                RuleAction(
                    "Evaluate Mixtral 8x22B for self-hosted high-throughput agent deployment.",
                    "MoE architecture: 2–3× faster inference than same-quality dense models",
                    "vllm serve mistralai/Mixtral-8x22B-Instruct-v0.1",
                    "https://docs.mistral.ai/getting-started/models/",
                ),
                ["performance", "moe", "mistral"],
            ),
            Rule(
                "MIST-AGT-006", "No structured output enforced for tool responses",
                "Tool response parsing is done with fragile string matching; Mistral "
                "supports JSON mode and structured output for reliable tool integration.",
                Severity.WARNING, "reliability",
                lambda ctx: not ctx.structured_tool_output and ctx.avg_tool_calls_per_run > 0,
                RuleAction(
                    'Use response_format={"type":"json_object"} for tool result parsing.',
                    "Eliminates parsing errors and retry costs from malformed tool responses",
                    'response_format={"type":"json_object"}',
                    "https://docs.mistral.ai/capabilities/structured-output/",
                ),
                ["reliability", "structured-output", "mistral"],
            ),
        ]
