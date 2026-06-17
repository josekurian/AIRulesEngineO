"""
BaseTokenRuleSet — shared foundation for all provider-specific token rule sets.

Provides:
  • Universal rules that apply regardless of provider
  • Helper methods for building common rule patterns
  • Merge logic so provider rule sets extend, not replace, universal rules
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.rulesets.token.context import TokenUsageContext, ApplicationType


class BaseTokenRuleSet(BaseRuleSet):
    """
    Base class for all token rule sets.

    Provider subclasses call ``super()._build_rules()`` to get universal rules,
    then extend with provider-specific rules::

        def _build_rules(self) -> list[Rule]:
            return super()._build_rules() + self._provider_rules()
    """

    ruleset_id = "token-base"
    ruleset_name = "Token Optimization Base"
    provider = "*"

    def _build_rules(self) -> list[Rule]:
        """Universal token optimization rules — provider-agnostic."""
        return [
            # ── Output control ─────────────────────────────────────────────
            Rule(
                id="TOK-U-001",
                name="max_tokens not set",
                description=(
                    "No explicit max_tokens limit is configured. The model will generate "
                    "up to its default maximum, burning output tokens unnecessarily."
                ),
                severity=Severity.CRITICAL,
                category="output-control",
                condition=lambda ctx: not ctx.max_tokens_set,
                action=RuleAction(
                    recommendation=(
                        "Set max_tokens on every API call. Cap to the minimum useful "
                        "length for each endpoint type."
                    ),
                    estimated_savings="20–50% on output tokens",
                    implementation_hint='response = client.messages.create(..., max_tokens=512)',
                ),
                tags=["output", "cost", "universal"],
            ),
            Rule(
                id="TOK-U-002",
                name="Unstructured output format",
                description=(
                    "No structured output format (JSON/YAML) is enforced. "
                    "Models generate narrative padding when unconstrained."
                ),
                severity=Severity.WARNING,
                category="output-control",
                condition=lambda ctx: (
                    not ctx.structured_output
                    and ctx.application_type in (
                        ApplicationType.EXTRACTION,
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.RAG,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Enforce JSON schema output for extraction and classification tasks. "
                        "Include 'Respond with valid JSON only.' in the system prompt."
                    ),
                    estimated_savings="10–25% on output tokens",
                    implementation_hint='system="Respond with valid JSON only. Schema: {fields}"',
                ),
                tags=["output", "structured", "universal"],
            ),
            # ── Context management ─────────────────────────────────────────
            Rule(
                id="TOK-U-003",
                name="Full document loaded into context",
                description=(
                    "Entire documents are pasted inline into the prompt. "
                    "This wastes input tokens when only a few passages are relevant."
                ),
                severity=Severity.CRITICAL,
                category="context-management",
                condition=lambda ctx: ctx.full_document_in_context and not ctx.rag_enabled,
                action=RuleAction(
                    recommendation=(
                        "Implement RAG: chunk documents, embed them, and retrieve only the "
                        "top-3 to top-5 relevant passages per query."
                    ),
                    estimated_savings="60–80% on input tokens for document-heavy workloads",
                    implementation_hint=(
                        "Use a vector store (pgvector, Pinecone, Weaviate) with "
                        "semantic chunking at 512–1024 tokens with 10% overlap."
                    ),
                ),
                tags=["rag", "context", "universal"],
            ),
            Rule(
                id="TOK-U-004",
                name="Long conversation history without summarization",
                description=(
                    "Conversation has many turns without history compression. "
                    "Every turn re-sends the full history, compounding costs."
                ),
                severity=Severity.WARNING,
                category="context-management",
                condition=lambda ctx: (
                    ctx.conversation_turns > 10
                    and ctx.application_type == ApplicationType.CHATBOT
                ),
                action=RuleAction(
                    recommendation=(
                        "Implement a sliding window or summarize the oldest N turns into "
                        "a compact summary paragraph. Inject the summary as context."
                    ),
                    estimated_savings="30–60% on input tokens in long chat sessions",
                    implementation_hint=(
                        "After every 10 turns, call the model with: "
                        "'Summarize this conversation in 3 sentences for context continuity.'"
                    ),
                ),
                tags=["chat", "context", "universal"],
            ),
            Rule(
                id="TOK-U-005",
                name="High retry rate",
                description=(
                    "More than 10% of requests are retries, suggesting missing or "
                    "inadequate error handling. Retries burn token budget silently."
                ),
                severity=Severity.WARNING,
                category="reliability",
                condition=lambda ctx: ctx.retry_rate > 0.10,
                action=RuleAction(
                    recommendation=(
                        "Implement exponential backoff with jitter. "
                        "Add request-level cost tracking to detect anomalous spend."
                    ),
                    estimated_savings="10–15% by eliminating redundant retries",
                    implementation_hint=(
                        "Use tenacity or backoff library: "
                        "@retry(wait=wait_exponential(min=1, max=60), stop=stop_after_attempt(5))"
                    ),
                ),
                tags=["reliability", "cost", "universal"],
            ),
            # ── Model selection ────────────────────────────────────────────
            Rule(
                id="TOK-U-006",
                name="No model routing — using single model for all tasks",
                description=(
                    "All requests are routed to the same model regardless of task complexity. "
                    "Simple tasks (classification, triage) do not need flagship models."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    not ctx.model_routing_enabled
                    and ctx.daily_requests > 1000
                    and ctx.application_type not in (
                        ApplicationType.FINE_TUNING,
                        ApplicationType.EMBEDDING,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Implement a three-tier routing strategy: micro model for triage, "
                        "mid model for standard tasks, flagship only for complex reasoning."
                    ),
                    estimated_savings="60–80% by moving 60–80% of traffic to cheaper tiers",
                    implementation_hint=(
                        "Score request complexity (0–1), route: <0.3→micro, 0.3–0.7→mid, >0.7→flagship"
                    ),
                ),
                tags=["routing", "model-selection", "universal"],
            ),
            # ── Batch processing ───────────────────────────────────────────
            Rule(
                id="TOK-U-007",
                name="Batch API not used for async workloads",
                description=(
                    "Real-time API is used for workloads that don't require immediate responses. "
                    "All major providers offer 50% discount on batch/async processing."
                ),
                severity=Severity.WARNING,
                category="batch-processing",
                condition=lambda ctx: (
                    not ctx.batch_processing
                    and ctx.application_type in (
                        ApplicationType.BATCH_PROCESSING,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.FINE_TUNING,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Switch to the provider's batch / async API. "
                        "Jobs complete within 24 hours at 50% of standard token rates."
                    ),
                    estimated_savings="50% on all tokens for async pipelines",
                    implementation_hint="Use MessageBatches API (Anthropic) or Batch API (OpenAI/Google/Azure).",
                ),
                tags=["batch", "cost", "universal"],
            ),
            # ── Extended thinking ──────────────────────────────────────────
            Rule(
                id="TOK-U-008",
                name="Extended thinking enabled for simple tasks",
                description=(
                    "Chain-of-thought / extended thinking mode is active for tasks that "
                    "don't benefit from it. Reasoning tokens are billed at full output rates."
                ),
                severity=Severity.WARNING,
                category="model-config",
                condition=lambda ctx: (
                    ctx.extended_thinking
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.EMBEDDING,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Disable extended thinking for classification, extraction, and "
                        "embedding tasks. Reserve it for multi-step reasoning and planning."
                    ),
                    estimated_savings="Variable — typically 20–60% on output tokens",
                    implementation_hint='thinking={"type": "disabled"}  # Anthropic extended thinking',
                ),
                tags=["thinking", "cost", "universal"],
            ),
            # ── Budget governance ──────────────────────────────────────────
            Rule(
                id="TOK-U-009",
                name="No monthly budget configured",
                description=(
                    "No monthly token spend budget is set. Without budget limits, "
                    "runaway usage goes undetected until the invoice arrives."
                ),
                severity=Severity.OPTIMIZATION,
                category="governance",
                condition=lambda ctx: ctx.monthly_budget_usd <= 0 and ctx.daily_requests > 0,
                action=RuleAction(
                    recommendation=(
                        "Set monthly budget alerts at 50%, 80%, and 100% in your provider console. "
                        "Use provider spending limits or external FinOps tools."
                    ),
                    estimated_savings="Prevents unplanned overspend",
                    implementation_hint="AWS: Cost Explorer alerts. Azure: Budget alerts. Anthropic/OpenAI: Usage limits in console.",
                ),
                tags=["governance", "budget", "universal"],
            ),
            # ── System prompt ──────────────────────────────────────────────
            Rule(
                id="TOK-U-010",
                name="Oversized system prompt without caching",
                description=(
                    "System prompt exceeds 1,000 tokens and prompt caching is not enabled. "
                    "This prefix is re-billed on every request."
                ),
                severity=Severity.CRITICAL,
                category="caching",
                condition=lambda ctx: (
                    ctx.system_prompt_tokens > 1000
                    and not ctx.prompt_caching_enabled
                ),
                action=RuleAction(
                    recommendation=(
                        "Enable prompt caching on the system prompt prefix immediately. "
                        "Cache reads cost 10–50% of standard input rates depending on provider."
                    ),
                    estimated_savings="50–90% on system prompt tokens across all requests",
                    implementation_hint="Anthropic: cache_control marker. OpenAI: automatic. Google: context caching API.",
                ),
                tags=["caching", "system-prompt", "universal"],
            ),
        ]

    # ── Shared rule factory helpers ────────────────────────────────────────────

    @staticmethod
    def _make_caching_rule(
        rule_id: str,
        provider_name: str,
        savings: str,
        hint: str,
        docs_url: str = "",
    ) -> Rule:
        return Rule(
            id=rule_id,
            name=f"Prompt caching not enabled ({provider_name})",
            description=(
                f"Prompt caching is available on {provider_name} but is not active. "
                "Reusable prefixes (system prompt, static context) are re-billed at full "
                "input token rate on every request."
            ),
            severity=Severity.CRITICAL,
            category="caching",
            condition=lambda ctx: not ctx.prompt_caching_enabled,
            action=RuleAction(
                recommendation=(
                    f"Enable prompt caching on {provider_name}. "
                    "Structure prompts so stable content comes first."
                ),
                estimated_savings=savings,
                implementation_hint=hint,
                documentation_url=docs_url,
            ),
            tags=["caching", "cost", provider_name.lower()],
        )

    @staticmethod
    def _make_long_context_rule(
        rule_id: str,
        provider_name: str,
        threshold: int,
        surcharge_description: str,
    ) -> Rule:
        return Rule(
            id=rule_id,
            name=f"Long-context surcharge threshold breached ({provider_name})",
            description=(
                f"Input context exceeds {threshold:,} tokens on {provider_name}. "
                f"{surcharge_description}"
            ),
            severity=Severity.CRITICAL,
            category="context-management",
            condition=lambda ctx, t=threshold: ctx.input_tokens > t,
            action=RuleAction(
                recommendation=(
                    f"Reduce context to stay below {threshold:,} tokens via RAG, "
                    "summarization, or sliding-window strategies."
                ),
                estimated_savings=f"Up to 50% by staying below the {threshold:,}-token threshold",
                implementation_hint=(
                    "Use RAG to retrieve only relevant chunks. "
                    "Summarise older conversation turns. "
                    "Pre-process documents with a cheaper model first."
                ),
            ),
            tags=["long-context", "cost", provider_name.lower()],
        )
