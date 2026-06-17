"""GoogleAgentTuningRuleSet — Gemini agent optimisation rules.

Google agent strengths:
  • Gemini 2.0 Flash 1M-token context (minimal chunking needed)
  • Native Google Search grounding (real-time facts, no hallucination)
  • Agent Development Kit (ADK) for multi-agent pipelines
  • Vertex AI Agent Builder for no-code agent deployment
  • Live API for real-time audio/video agent interactions
  • Multimodal natively (vision, audio, document understanding)
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType, MemoryType


@RuleSetRegistry.register
class GoogleAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-google"
    ruleset_name = "Google Gemini — Agent Tuning"
    provider     = "google"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://ai.google.dev/gemini-api/docs/agentic-patterns",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "GOOG-AGT-001", "Google",
                "Use context_cache API for large static tool schemas and system prompts.",
                "https://ai.google.dev/gemini-api/docs/caching",
            ),
            Rule(
                "GOOG-AGT-002", "Native Google Search grounding not enabled",
                "Research or Q&A agent retrieves web facts via custom tools when Gemini's "
                "native grounding delivers real-time Google Search results with citations.",
                Severity.WARNING, "tools",
                lambda ctx: (
                    ctx.application_type in (
                        AgentAppType.RESEARCH,
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.DECISION_SUPPORT,
                    )
                    and "grounding" not in ctx.metadata.get("tools_used", "")
                ),
                RuleAction(
                    "Enable Google Search grounding in Gemini API calls.",
                    "Real-time accurate facts; eliminates custom search tool maintenance",
                    'tools=[{"google_search":{}}]  # Gemini grounding',
                    "https://ai.google.dev/gemini-api/docs/grounding",
                ),
                ["grounding", "search", "google"],
            ),
            Rule(
                "GOOG-AGT-003", "Agent Development Kit (ADK) not evaluated",
                "Multi-agent pipeline built with custom orchestration; Google's ADK "
                "provides native multi-agent coordination, evaluation, and deployment.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: ctx.is_multi_agent,
                RuleAction(
                    "Evaluate Google Agent Development Kit for multi-agent pipelines.",
                    "Native multi-agent coordination + built-in eval harness",
                    "pip install google-adk; from google.adk import Agent, Runner",
                    "https://google.github.io/adk-docs/",
                ),
                ["orchestration", "adk", "google"],
            ),
            Rule(
                "GOOG-AGT-004", "1M-token context window under-utilised for memory",
                "Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token "
                "window could hold entire session history or knowledge base inline.",
                Severity.OPTIMIZATION, "memory",
                lambda ctx: (
                    ctx.memory_type == MemoryType.VECTOR
                    and ctx.agent_state_tokens < 800_000
                    and "flash" in ctx.model.lower()
                ),
                RuleAction(
                    "Leverage Gemini Flash's 1M context for in-context memory instead of vector retrieval.",
                    "Simpler architecture; no retrieval latency; better coherence",
                    "# Include full session history in context; Flash handles 1M tokens cost-effectively",
                ),
                ["memory", "context-window", "google"],
            ),
            Rule(
                "GOOG-AGT-005", "Multimodal capability not used for document agents",
                "Document processing agent extracts text via OCR/parsers when Gemini "
                "can process PDFs, images, audio, and video natively in one call.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: (
                    ctx.application_type in (
                        AgentAppType.DATA_PIPELINE,
                        AgentAppType.RESEARCH,
                        AgentAppType.CONTENT_CREATION,
                    )
                    and ctx.application_type == AgentAppType.MULTIMODAL is False
                ),
                RuleAction(
                    "Pass documents, images, and audio directly to Gemini without pre-processing.",
                    "Eliminates extraction pipeline; richer context understanding",
                    "contents=[{'role':'user','parts':[{'file_data':{'file_uri':uri}}]}]",
                    "https://ai.google.dev/gemini-api/docs/vision",
                ),
                ["multimodal", "documents", "google"],
            ),
            Rule(
                "GOOG-AGT-006", "Vertex AI Agent Builder not evaluated for enterprise",
                "Enterprise agent deployment built on custom infra; Vertex AI Agent Builder "
                "offers managed scaling, IAM, data residency, and compliance controls.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: (
                    ctx.daily_agent_runs > 1000
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.WORKFLOW_AUTOMATION,
                        AgentAppType.DATA_PIPELINE,
                    )
                ),
                RuleAction(
                    "Evaluate Vertex AI Agent Builder for managed agent infrastructure.",
                    "Managed scaling, VPC, CMEK, and SLA guarantees",
                    "gcloud ai agents create --display-name=MyAgent ...",
                    "https://cloud.google.com/vertex-ai/generative-ai/docs/agent-builder",
                ),
                ["enterprise", "vertex", "google"],
            ),
            Rule(
                "GOOG-AGT-007", "Gemini Flash not used for cheap subagent steps",
                "All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when "
                "Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "pro" in ctx.model.lower() or "ultra" in ctx.model.lower()
                ) and ctx.is_multi_agent and not ctx.model_routing_enabled,
                RuleAction(
                    "Use Gemini Pro/Ultra for orchestration; Flash for subagent execution.",
                    "Up to 97% cost reduction on subagent steps",
                    "subagent_model = 'gemini-2.0-flash'",
                ),
                ["cost", "model-routing", "google"],
            ),
        ]
