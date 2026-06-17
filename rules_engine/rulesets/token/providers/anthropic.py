"""
AnthropicTokenRuleSet — token optimization rules for Anthropic Claude models.

Covers: Claude Haiku 4.5, Sonnet 4.6, Opus 4.6/4.7
Pricing (June 2026): $1/$5 (Haiku), $3/$15 (Sonnet), $5/$25 (Opus) per 1M tokens
Context: 1M tokens (Opus/Sonnet), 200K (Haiku) — no long-context surcharge
Caching: Opt-in via cache_control; cache reads at 10% of input rate
Batch: MessageBatches API — 50% off, 24h turnaround
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import TokenUsageContext, ApplicationType


@RuleSetRegistry.register
class AnthropicTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules specific to Anthropic Claude models."""

    ruleset_id = "token-anthropic"
    ruleset_name = "Anthropic Claude — Token Optimization"
    provider = "anthropic"
    metadata = {
        "version": "1.0.0",
        "docs": "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching",
        "pricing_ref": "https://www.anthropic.com/pricing",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Caching ─────────────────────────────────────────────────────
            self._make_caching_rule(
                rule_id="ANTH-001",
                provider_name="Anthropic",
                savings="50–90% on cached input tokens (cache reads = 10% of input rate)",
                hint=(
                    'Add {"type": "ephemeral"} cache_control to system prompt messages:\n'
                    '{"role": "user", "content": [{"type": "text", "text": "...", '
                    '"cache_control": {"type": "ephemeral"}}]}'
                ),
                docs_url="https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching",
            ),
            Rule(
                id="ANTH-002",
                name="Cache hit rate below 60%",
                description=(
                    "Prompt caching is enabled but the cache hit rate is below 60%, "
                    "suggesting the stable prefix is changing too frequently between calls."
                ),
                severity=Severity.WARNING,
                category="caching",
                condition=lambda ctx: ctx.prompt_caching_enabled and ctx.cache_hit_rate < 0.60,
                action=RuleAction(
                    recommendation=(
                        "Move all static content (system instructions, knowledge, examples) "
                        "to the beginning of the prompt before any dynamic content. "
                        "Cache TTL is 5 minutes — ensure calls within the same session reuse the prefix."
                    ),
                    estimated_savings="Additional 20–40% on input tokens",
                    implementation_hint=(
                        "Structure: [cached system prompt] → [cached static context] → "
                        "[dynamic user message]. Dynamic content must come last."
                    ),
                ),
                tags=["caching", "cost", "anthropic"],
            ),
            # ── Batch API ───────────────────────────────────────────────────
            Rule(
                id="ANTH-003",
                name="MessageBatches API not used for async workloads",
                description=(
                    "Anthropic's MessageBatches API provides 50% off all token costs "
                    "for requests processed within 24 hours. It is not being used."
                ),
                severity=Severity.WARNING,
                category="batch-processing",
                condition=lambda ctx: (
                    not ctx.batch_processing
                    and ctx.application_type in (
                        ApplicationType.BATCH_PROCESSING,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation="Switch to the MessageBatches API for all non-real-time workloads.",
                    estimated_savings="50% on all token costs",
                    implementation_hint=(
                        "client.beta.messages.batches.create(\n"
                        "    requests=[{\"custom_id\": id, \"params\": {...}} for ...]\n"
                        ")"
                    ),
                    documentation_url="https://docs.anthropic.com/en/docs/build-with-claude/message-batches",
                ),
                tags=["batch", "cost", "anthropic"],
            ),
            # ── Extended thinking ────────────────────────────────────────────
            Rule(
                id="ANTH-004",
                name="Extended thinking enabled — verify task warrants it",
                description=(
                    "Claude extended thinking is active. Reasoning tokens are billed at "
                    "full output rates. Confirm this task genuinely requires multi-step reasoning."
                ),
                severity=Severity.OPTIMIZATION,
                category="model-config",
                condition=lambda ctx: ctx.extended_thinking,
                action=RuleAction(
                    recommendation=(
                        "Disable extended thinking for classification, extraction, Q&A, "
                        "and summarisation tasks. Enable only for complex planning and reasoning."
                    ),
                    estimated_savings="20–60% on output tokens for tasks that don't need it",
                    implementation_hint=(
                        'thinking={"type": "disabled"}  # to disable\n'
                        'thinking={"type": "enabled", "budget_tokens": 2000}  # to cap cost'
                    ),
                ),
                tags=["thinking", "cost", "anthropic"],
            ),
            # ── Model tier ───────────────────────────────────────────────────
            Rule(
                id="ANTH-005",
                name="Using Opus for tasks suited to Haiku",
                description=(
                    "An Opus-tier model is being used for a task type (classification or "
                    "extraction) that Haiku handles with equivalent quality at 80% lower cost."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    "opus" in ctx.model.lower()
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.EMBEDDING,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Downgrade to claude-haiku-4-5 for classification and extraction. "
                        "Haiku costs $1/$5 vs Opus's $5/$25 per million tokens."
                    ),
                    estimated_savings="80% cost reduction by switching to Haiku",
                    implementation_hint='model="claude-haiku-4-5"',
                ),
                tags=["model-selection", "cost", "anthropic"],
            ),
            # ── Opus 4.7 tokenizer ───────────────────────────────────────────
            Rule(
                id="ANTH-006",
                name="Opus 4.7 new tokenizer may inflate token counts",
                description=(
                    "Claude Opus 4.7 uses a new tokenizer that generates up to 35% more "
                    "tokens for the same input compared to Opus 4.6. Per-token prices are "
                    "unchanged but effective cost per request can be significantly higher."
                ),
                severity=Severity.INFO,
                category="model-config",
                condition=lambda ctx: "opus" in ctx.model.lower() and "4.7" in ctx.model,
                action=RuleAction(
                    recommendation=(
                        "Benchmark Opus 4.7 token counts against 4.6 for your workload. "
                        "Consider staying on Opus 4.6 if token efficiency is a priority."
                    ),
                    estimated_savings="Up to 35% by pinning to Opus 4.6",
                    implementation_hint='model="claude-opus-4-6"  # Pin to 4.6 tokenizer',
                ),
                tags=["model-version", "tokenizer", "anthropic"],
            ),
            # ── Context window ───────────────────────────────────────────────
            Rule(
                id="ANTH-007",
                name="Haiku context limit approaching",
                description=(
                    "Input is approaching the 200K token limit for Claude Haiku. "
                    "Requests exceeding this will fail or be truncated."
                ),
                severity=Severity.WARNING,
                category="context-management",
                condition=lambda ctx: (
                    "haiku" in ctx.model.lower() and ctx.input_tokens > 160_000
                ),
                action=RuleAction(
                    recommendation=(
                        "Reduce context via RAG or upgrade to Sonnet/Opus (1M token window). "
                        "Consider pre-summarizing long documents before insertion."
                    ),
                    estimated_savings="Prevents request failures",
                    implementation_hint='model="claude-sonnet-4-6"  # 1M token context',
                ),
                tags=["context-limit", "anthropic"],
            ),
        ]
