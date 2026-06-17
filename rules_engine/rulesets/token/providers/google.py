"""
GoogleTokenRuleSet — token optimization rules for Google Gemini models.

Covers: Gemini 2.5 Flash-Lite, 2.5 Flash, 3 Flash, 3 Pro, 3.1 Pro, 3.5 Flash
Pricing (June 2026):
  Flash-Lite:  $0.10/$0.40  |  Flash 2.5: $0.30/$2.50
  Gemini 3 Flash: $0.50/$3  |  Gemini 3 Pro (<200K): $2/$12
  Gemini 3.1 Pro (>200K): $4/$24  |  Gemini 3.5 Flash: $1.50/$9
Context: Flash=200K, Pro=1M, 3.1 Pro=2M tokens
Caching: Opt-in; cached reads ~25% of input rate; min 32K tokens
Batch: 50% off, 24h turnaround
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType

_GEMINI_PRO_LONG_CTX_THRESHOLD = 200_000


@RuleSetRegistry.register
class GoogleTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules specific to Google Gemini models."""

    ruleset_id = "token-google"
    ruleset_name = "Google Gemini — Token Optimization"
    provider = "google"
    metadata = {
        "version": "1.0.0",
        "docs": "https://ai.google.dev/gemini-api/docs/caching",
        "pricing_ref": "https://ai.google.dev/gemini-api/docs/pricing",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Long-context surcharge ───────────────────────────────────────
            self._make_long_context_rule(
                rule_id="GGL-001",
                provider_name="Google",
                threshold=_GEMINI_PRO_LONG_CTX_THRESHOLD,
                surcharge_description=(
                    "Gemini Pro input above 200K tokens doubles in price: "
                    "$2→$4/MTok input, $12→$24/MTok output."
                ),
            ),
            # ── Context caching ─────────────────────────────────────────────
            self._make_caching_rule(
                rule_id="GGL-002",
                provider_name="Google Gemini",
                savings="75% on cached input tokens (cache reads = ~25% of input rate)",
                hint=(
                    "Use the Gemini context caching API for static prefixes ≥32K tokens.\n"
                    "cache = genai.caching.CachedContent.create(model=..., contents=[...])"
                ),
                docs_url="https://ai.google.dev/gemini-api/docs/caching",
            ),
            # ── Cache minimum size ───────────────────────────────────────────
            Rule(
                id="GGL-003",
                name="Context cache requires minimum 32K tokens",
                description=(
                    "Google Gemini context caching has a 32,768 token minimum. "
                    "The current static prefix is smaller, so caching cannot be applied."
                ),
                severity=Severity.INFO,
                category="caching",
                condition=lambda ctx: (
                    ctx.system_prompt_tokens < 32_768
                    and ctx.prompt_caching_enabled
                ),
                action=RuleAction(
                    recommendation=(
                        "Expand the cached prefix to ≥32K tokens by including static "
                        "knowledge base content, example Q&A pairs, or detailed instructions."
                    ),
                    estimated_savings="Unlocks 75% cache savings once threshold is met",
                    implementation_hint=(
                        "Prepend your knowledge base as text content before the system prompt "
                        "to meet the 32K minimum."
                    ),
                ),
                tags=["caching", "google", "threshold"],
            ),
            # ── Model tier ───────────────────────────────────────────────────
            Rule(
                id="GGL-004",
                name="Gemini Pro used for tasks suited to Flash",
                description=(
                    "A Gemini Pro-tier model is used for a task where Flash handles "
                    "it at comparable quality and 15–20× lower cost."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    "pro" in ctx.model.lower()
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Switch to gemini-3.5-flash or gemini-2.5-flash for these tasks. "
                        "Flash-Lite ($0.10/$0.40) is 20× cheaper than Pro ($2/$12)."
                    ),
                    estimated_savings="Up to 95% by switching from Pro to Flash-Lite",
                    implementation_hint='model="gemini-3.5-flash"',
                ),
                tags=["model-selection", "cost", "google"],
            ),
            # ── Multi-modal input efficiency ─────────────────────────────────
            Rule(
                id="GGL-005",
                name="Consider Flash for summarization pipeline pre-processing",
                description=(
                    "Long documents are sent directly to a Pro model. "
                    "Using a Flash model to summarize first — then passing the summary "
                    "to Pro — keeps total cost below the 200K surcharge threshold."
                ),
                severity=Severity.OPTIMIZATION,
                category="context-management",
                condition=lambda ctx: (
                    ctx.input_tokens > 150_000
                    and "pro" in ctx.model.lower()
                    and ctx.application_type == ApplicationType.SUMMARIZATION
                ),
                action=RuleAction(
                    recommendation=(
                        "Two-pass strategy: Flash summarizes each document chunk → "
                        "Pro synthesizes the summaries. Saves 200K surcharge."
                    ),
                    estimated_savings="50% by avoiding the >200K price cliff",
                    implementation_hint=(
                        "Step 1: flash_summary = flash_client.generate(chunk)\n"
                        "Step 2: final = pro_client.generate(all_summaries)"
                    ),
                ),
                tags=["context-management", "two-pass", "google"],
            ),
            # ── Thinking mode ────────────────────────────────────────────────
            Rule(
                id="GGL-006",
                name="Gemini thinking mode on for non-reasoning task",
                description=(
                    "Gemini's experimental thinking mode is active. "
                    "Thinking tokens are billed at output rates and provide no benefit "
                    "for classification, extraction, or simple Q&A."
                ),
                severity=Severity.WARNING,
                category="model-config",
                condition=lambda ctx: (
                    ctx.extended_thinking
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Set thinking_config.thinking_budget=0 or disable thinking mode "
                        "for tasks that do not require multi-step reasoning."
                    ),
                    estimated_savings="20–50% on output tokens",
                    implementation_hint=(
                        'config = types.GenerateContentConfig(\n'
                        '    thinking_config=types.ThinkingConfig(thinking_budget=0)\n'
                        ')'
                    ),
                    documentation_url="https://ai.google.dev/gemini-api/docs/thinking",
                ),
                tags=["thinking", "cost", "google"],
            ),
            # ── Free tier ────────────────────────────────────────────────────
            Rule(
                id="GGL-007",
                name="Free tier available for prototyping and low-volume use",
                description=(
                    "Google Gemini offers a generous free tier via AI Studio. "
                    "For low-volume or development workloads, costs could be $0."
                ),
                severity=Severity.INFO,
                category="cost-awareness",
                condition=lambda ctx: ctx.daily_requests < 500 and ctx.monthly_budget_usd > 0,
                action=RuleAction(
                    recommendation=(
                        "Evaluate Google AI Studio free tier for development and low-volume production. "
                        "Free tier includes Gemini 2.5 Flash with generous RPM/TPD limits."
                    ),
                    estimated_savings="100% for qualifying low-volume workloads",
                    implementation_hint="Sign up at https://aistudio.google.com — no billing required for free tier.",
                ),
                tags=["free-tier", "cost", "google"],
            ),
        ]
