"""xAIAgentTuningRuleSet — Grok agent optimisation rules.

xAI / Grok agent strengths:
  • Real-time X (Twitter) data access — live trends, posts, public sentiment
  • Grok 3 with strong reasoning and code generation capabilities
  • Live web search baked into Grok API responses
  • Fast inference at competitive pricing
  • Function calling support for tool-augmented agents
  • DeepSearch for deep research synthesis across the web
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType


@RuleSetRegistry.register
class XAIAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-xai"
    ruleset_name = "xAI Grok — Agent Tuning"
    provider     = "xai"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://docs.x.ai/docs/guides/function-calling",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "XAI-AGT-001", "xAI",
                "Structure static tool schemas as a long prefix for automatic prefix caching.",
            ),
            Rule(
                "XAI-AGT-002", "Real-time X data not leveraged for social/market agents",
                "Agent uses third-party social media APIs when Grok natively accesses "
                "real-time X posts, trends, and sentiment with no additional API setup.",
                Severity.WARNING, "tools",
                lambda ctx: ctx.application_type in (
                    AgentAppType.RESEARCH,
                    AgentAppType.SALES,
                    AgentAppType.DECISION_SUPPORT,
                    AgentAppType.CONTENT_CREATION,
                ),
                RuleAction(
                    "Use Grok's built-in X data access for real-time social intelligence.",
                    "Eliminates third-party social API costs and latency",
                    'messages=[{"role":"user","content":"Search X for..."}]  # Grok searches natively',
                    "https://docs.x.ai/docs",
                ),
                ["real-time-data", "x-platform", "xai"],
            ),
            Rule(
                "XAI-AGT-003", "Live web search not enabled for research agent",
                "Research agent uses a custom search tool; Grok's built-in live search "
                "provides real-time web results without additional API calls.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: ctx.application_type in (
                    AgentAppType.RESEARCH,
                    AgentAppType.DECISION_SUPPORT,
                    AgentAppType.CUSTOMER_SERVICE,
                ),
                RuleAction(
                    "Enable live_search in Grok API to get real-time web results natively.",
                    "Eliminates custom search tool; real-time results in one API call",
                    'search_parameters={"mode":"auto"}  # Grok live search',
                    "https://docs.x.ai/docs/guides/live-search",
                ),
                ["search", "real-time", "xai"],
            ),
            Rule(
                "XAI-AGT-004", "Grok 3 Mini not used for cheap intermediate steps",
                "All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning "
                "capability at a fraction of the cost for simple subagent tasks.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "mini" not in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Use Grok 3 for orchestration; Grok 3 Mini for subagent execution steps.",
                    "5–10× cost reduction on subagent steps",
                    "subagent_model = 'grok-3-mini'",
                    "https://docs.x.ai/docs/models",
                ),
                ["cost", "model-routing", "xai"],
            ),
            Rule(
                "XAI-AGT-005", "DeepSearch not used for comprehensive research tasks",
                "Research agent builds custom web crawl + synthesis pipelines; Grok's "
                "DeepSearch provides deep multi-source research synthesis natively.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: ctx.application_type == AgentAppType.RESEARCH,
                RuleAction(
                    "Use Grok DeepSearch for comprehensive research synthesis tasks.",
                    "Eliminates custom scraping + synthesis pipeline; multi-source grounding",
                    'search_parameters={"mode":"deep_search"}',
                    "https://docs.x.ai/docs/guides/live-search",
                ),
                ["research", "deepsearch", "xai"],
            ),
            Rule(
                "XAI-AGT-006", "Structured output not enforced for tool responses",
                "Tool results parsed with fragile regex from Grok free-form text; "
                "Grok supports JSON mode for reliable structured tool output.",
                Severity.WARNING, "reliability",
                lambda ctx: not ctx.structured_tool_output and ctx.avg_tool_calls_per_run > 0,
                RuleAction(
                    "Use response_format=json_object for structured Grok tool outputs.",
                    "Eliminates parsing errors and reduces retry overhead",
                    'response_format={"type":"json_object"}',
                    "https://docs.x.ai/docs/guides/structured-outputs",
                ),
                ["reliability", "structured-output", "xai"],
            ),
        ]
