"""
xAITokenRuleSet — token optimization rules for xAI Grok models.

Note: SpaceX does not produce AI models. This rule set covers xAI,
the AI company founded by Elon Musk, which produces the Grok model family.

Covers: Grok-1, Grok-2, Grok-3, Grok-3-mini
Key features:
  - Available via xAI API (api.x.ai) and select cloud platforms
  - Grok-3 supports up to 131K token context window
  - Grok-3-mini includes reasoning mode (thinking tokens billed separately)
  - Live web search integration available (adds tokens per web result)
  - OpenAI-compatible API schema
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class xAITokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules for xAI Grok models."""

    ruleset_id = "token-xai"
    ruleset_name = "xAI Grok — Token Optimization"
    provider = "xai"
    metadata = {
        "version": "1.0.0",
        "docs": "https://docs.x.ai/docs",
        "pricing_ref": "https://docs.x.ai/docs/models",
        "note": "SpaceX does not produce AI models. This covers xAI (Grok) by Elon Musk.",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Live search overhead ─────────────────────────────────────────
            Rule(
                id="XAI-001",
                name="Live web search enabled — adding token overhead",
                description=(
                    "Grok's live web search integration is active. Each search result "
                    "injects additional tokens into the context. This is valuable for "
                    "real-time queries but wasteful for static knowledge tasks."
                ),
                severity=Severity.WARNING,
                category="model-config",
                condition=lambda ctx: (
                    ctx.metadata.get("live_search_enabled")
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Disable live web search for tasks that don't require current information. "
                        "Use search only for news, current events, and real-time data queries."
                    ),
                    estimated_savings="10–30% on input tokens by eliminating search result injection",
                    implementation_hint='search_parameters={"mode": "off"}  # Disable search',
                ),
                tags=["search", "cost", "xai"],
            ),
            # ── Grok-3-mini vs Grok-3 ───────────────────────────────────────
            Rule(
                id="XAI-002",
                name="Grok-3 used for tasks suited to Grok-3-mini",
                description=(
                    "The full Grok-3 model is in use for a task where Grok-3-mini "
                    "provides comparable quality at significantly lower cost."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    ctx.model.lower() in ("grok-3", "grok-2")
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.CHATBOT,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Use grok-3-mini for standard tasks. "
                        "Reserve Grok-3 for complex reasoning, code generation, and multi-step tasks."
                    ),
                    estimated_savings="40–70% by switching to Grok-3-mini for standard tasks",
                    implementation_hint='model="grok-3-mini"',
                ),
                tags=["model-selection", "cost", "xai"],
            ),
            # ── Reasoning mode ───────────────────────────────────────────────
            Rule(
                id="XAI-003",
                name="Grok-3-mini reasoning mode for non-reasoning tasks",
                description=(
                    "Grok-3-mini reasoning mode is active. Thinking tokens are billed "
                    "at output rates and add overhead for tasks that don't benefit from "
                    "extended reasoning."
                ),
                severity=Severity.WARNING,
                category="model-config",
                condition=lambda ctx: (
                    "grok-3-mini" in ctx.model.lower()
                    and ctx.extended_thinking
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Set reasoning_effort='low' or disable reasoning mode for "
                        "classification and extraction tasks."
                    ),
                    estimated_savings="20–50% on output tokens",
                    implementation_hint='reasoning_effort="low"  # or "none" to disable',
                ),
                tags=["reasoning", "cost", "xai"],
            ),
            # ── OpenAI-compatible SDK ────────────────────────────────────────
            Rule(
                id="XAI-004",
                name="Not using OpenAI SDK compatibility layer",
                description=(
                    "xAI's Grok API is fully OpenAI-compatible. If you're using a custom "
                    "HTTP client or raw requests, you're missing out on SDK-level "
                    "optimizations like automatic retries and connection pooling."
                ),
                severity=Severity.INFO,
                category="implementation",
                condition=lambda ctx: not ctx.metadata.get("openai_sdk_compat"),
                action=RuleAction(
                    recommendation=(
                        "Use the OpenAI Python SDK pointed at xAI's base URL. "
                        "Get automatic retries, connection pooling, and streaming support."
                    ),
                    estimated_savings="Reduces retry waste and implementation overhead",
                    implementation_hint=(
                        "from openai import OpenAI\n"
                        'client = OpenAI(api_key=XAI_KEY, base_url="https://api.x.ai/v1")\n'
                        'response = client.chat.completions.create(model="grok-3", ...)'
                    ),
                    documentation_url="https://docs.x.ai/docs/overview#openai-compatibility",
                ),
                tags=["implementation", "sdk", "xai"],
            ),
            # ── Context window ───────────────────────────────────────────────
            Rule(
                id="XAI-005",
                name="Context window utilization above 80%",
                description=(
                    "Input tokens are consuming more than 80% of the Grok context window. "
                    "This leaves little room for output and risks truncation."
                ),
                severity=Severity.WARNING,
                category="context-management",
                condition=lambda ctx: ctx.context_utilization > 0.80 and ctx.context_window_size > 0,
                action=RuleAction(
                    recommendation=(
                        "Reduce context via RAG, conversation summarization, or sliding window. "
                        "Keep context below 70% to leave adequate room for output."
                    ),
                    estimated_savings="Prevents truncation and failed requests",
                    implementation_hint=(
                        "Target: input_tokens < 0.7 * context_window_size\n"
                        "Grok-3 max context: 131,072 tokens → target < 91,750 input tokens"
                    ),
                ),
                tags=["context-limit", "xai"],
            ),
        ]
