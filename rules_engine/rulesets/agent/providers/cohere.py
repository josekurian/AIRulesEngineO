"""CohereAgentTuningRuleSet — Cohere Command agent optimisation rules.

Cohere agent strengths:
  • Command R+ excels at multi-step tool use with grounded RAG
  • Native Rerank API for intelligent tool/document selection
  • Embed models for semantic memory and context retrieval
  • Cohere's Connectors API for live data source integration
  • Enterprise deployment options with data residency
  • Retrieval-augmented generation with citation tracking
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, MemoryType


@RuleSetRegistry.register
class CohereAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-cohere"
    ruleset_name = "Cohere Command — Agent Tuning"
    provider     = "cohere"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://docs.cohere.com/docs/tool-use",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "COH-AGT-001", "Cohere",
                "Cache stable tool schemas in the preamble to avoid re-billing on every step.",
            ),
            Rule(
                "COH-AGT-002", "Rerank API not used for tool selection",
                "Agent selects tools via LLM reasoning alone; Cohere's Rerank API can "
                "re-score tool candidates semantically for higher selection accuracy.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: (
                    ctx.tool_count > 10
                    and "rerank" not in ctx.metadata.get("tools_used", "")
                ),
                RuleAction(
                    "Use Cohere Rerank to surface the top-k relevant tools before the LLM selects.",
                    "20–40% fewer wrong-tool calls; particularly effective with >10 tools",
                    "co.rerank(model='rerank-v3.5', query=task, documents=tool_descriptions)",
                    "https://docs.cohere.com/reference/rerank",
                ),
                ["tools", "rerank", "cohere"],
            ),
            Rule(
                "COH-AGT-003", "Grounded generation not enabled for factual tasks",
                "Command R+ supports grounded generation with document citations — "
                "disabling it means factual claims lack attribution and are harder to verify.",
                Severity.WARNING, "quality",
                lambda ctx: (
                    ctx.application_type in (
                        AgentAppType.RESEARCH,
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.DECISION_SUPPORT,
                    )
                    and ctx.memory_type != MemoryType.VECTOR
                ),
                RuleAction(
                    "Enable grounded generation with documents= parameter for factual agents.",
                    "Citations on every factual claim; dramatically reduces hallucination",
                    "co.chat(message=..., documents=[{'title':...,'snippet':...}])",
                    "https://docs.cohere.com/docs/retrieval-augmented-generation-rag",
                ),
                ["grounding", "citations", "cohere"],
            ),
            Rule(
                "COH-AGT-004", "Connectors API not used for live data integration",
                "Agent fetches live data via custom tool wrappers; Cohere's Connectors API "
                "integrates data sources directly into the generation pipeline.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: (
                    ctx.avg_tool_calls_per_run > 2
                    and ctx.application_type in (
                        AgentAppType.RESEARCH,
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.DATA_PIPELINE,
                    )
                ),
                RuleAction(
                    "Register data sources as Cohere Connectors for managed retrieval.",
                    "Eliminates custom connector code; automatic query-time retrieval",
                    "co.chat(message=..., connectors=[{'id':'web-search'}])",
                    "https://docs.cohere.com/docs/connectors",
                ),
                ["tools", "connectors", "cohere"],
            ),
            Rule(
                "COH-AGT-005", "Command R used when Command R+ needed for complex tool use",
                "Complex multi-tool agent using Command R — Command R+ has significantly "
                "stronger multi-step tool calling and reasoning capabilities.",
                Severity.WARNING, "model-config",
                lambda ctx: (
                    "command-r" in ctx.model.lower()
                    and "plus" not in ctx.model.lower()
                    and ctx.avg_tool_calls_per_run > 3
                ),
                RuleAction(
                    "Upgrade orchestrator to Command R+ for complex multi-tool workflows.",
                    "30–50% better tool selection accuracy on multi-step tasks",
                    "model='command-r-plus-08-2024'",
                    "https://docs.cohere.com/docs/command-r-plus",
                ),
                ["model-config", "cohere"],
            ),
            Rule(
                "COH-AGT-006", "Cohere Embed not used for semantic memory retrieval",
                "Agent memory retrieval uses keyword search or basic similarity; "
                "Cohere's Embed v3 models deliver state-of-the-art semantic recall.",
                Severity.OPTIMIZATION, "memory",
                lambda ctx: (
                    ctx.memory_type == MemoryType.VECTOR
                    and "embed" not in ctx.metadata.get("embedding_model", "")
                ),
                RuleAction(
                    "Use Cohere embed-v4.0 for agent memory embeddings.",
                    "Higher retrieval precision; native int8/binary quantisation for cost savings",
                    "co.embed(texts=[...], model='embed-v4.0', input_type='search_document')",
                    "https://docs.cohere.com/reference/embed",
                ),
                ["memory", "embeddings", "cohere"],
            ),
        ]
