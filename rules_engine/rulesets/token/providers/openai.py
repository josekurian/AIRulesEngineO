"""
OpenAITokenRuleSet — token optimization rules for OpenAI GPT models.

Covers: GPT-5 Nano, GPT-5 Mini, GPT-5.5, GPT-5 Pro
Pricing (June 2026):
  GPT-5 Mini:   $0.25/$2.00  |  GPT-5 Nano: $0.05/$0.40
  GPT-5.4:      $2.50/$15.00 (standard, ≤272K tokens)
  GPT-5.4:      $5.00/$22.50 (long context, >272K tokens)
  GPT-5.5:      $5.00/$30.00 |  GPT-5 Pro: $15/$120
Caching: Automatic for prompts ≥1,024 tokens; cached reads at 50% of input rate
Batch: 50% off, 24h turnaround
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import TokenUsageContext, ApplicationType

# Long-context surcharge threshold for GPT-5.4 / GPT-5.4 Pro
_GPT_LONG_CTX_THRESHOLD = 272_000


@RuleSetRegistry.register
class OpenAITokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules specific to OpenAI GPT models."""

    ruleset_id = "token-openai"
    ruleset_name = "OpenAI GPT — Token Optimization"
    provider = "openai"
    metadata = {
        "version": "1.0.0",
        "docs": "https://platform.openai.com/docs/guides/prompt-caching",
        "pricing_ref": "https://openai.com/api/pricing/",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Long-context surcharge ───────────────────────────────────────
            self._make_long_context_rule(
                rule_id="OAI-001",
                provider_name="OpenAI",
                threshold=_GPT_LONG_CTX_THRESHOLD,
                surcharge_description=(
                    "GPT-5.4 input tokens above 272K are billed at $5.00/MTok "
                    "instead of $2.50/MTok — a 2× surcharge."
                ),
            ),
            # ── Caching ──────────────────────────────────────────────────────
            Rule(
                id="OAI-002",
                name="Prompt shorter than 1,024 tokens — no auto-caching",
                description=(
                    "OpenAI auto-caches prompts of 1,024 tokens or more. "
                    "Current prompts are shorter than this threshold so no caching occurs."
                ),
                severity=Severity.OPTIMIZATION,
                category="caching",
                condition=lambda ctx: (
                    ctx.input_tokens < 1024
                    and ctx.system_prompt_tokens > 0
                    and not ctx.prompt_caching_enabled
                ),
                action=RuleAction(
                    recommendation=(
                        "Consolidate system prompt and static context so the combined prefix "
                        "exceeds 1,024 tokens to trigger automatic caching."
                    ),
                    estimated_savings="50% on cached input tokens once threshold is met",
                    implementation_hint=(
                        "OpenAI caches automatically — no API changes needed. "
                        "Just ensure the stable prefix is ≥1,024 tokens."
                    ),
                    documentation_url="https://platform.openai.com/docs/guides/prompt-caching",
                ),
                tags=["caching", "cost", "openai"],
            ),
            # ── Output cost (GPT output 4–12x more expensive) ────────────────
            Rule(
                id="OAI-003",
                name="Output token ratio unusually high",
                description=(
                    "Output tokens exceed 80% of input tokens. On GPT-5.4/5.5, "
                    "output costs 6–12× more per token than input. "
                    "Verbose responses dominate the bill."
                ),
                severity=Severity.WARNING,
                category="output-control",
                condition=lambda ctx: ctx.output_input_ratio > 0.8 and ctx.output_tokens > 500,
                action=RuleAction(
                    recommendation=(
                        "Add explicit length constraints to the prompt and set max_tokens. "
                        "Use stop sequences to terminate output at a delimiter."
                    ),
                    estimated_savings="20–40% on total token cost",
                    implementation_hint=(
                        "Add to system prompt: 'Be concise. Answer in under 200 words.'\n"
                        "response = client.chat.completions.create(..., max_tokens=300, "
                        'stop=["###"])'
                    ),
                ),
                tags=["output", "cost", "openai"],
            ),
            # ── Model tier ───────────────────────────────────────────────────
            Rule(
                id="OAI-004",
                name="GPT-5.5 / GPT-5 Pro used for non-reasoning tasks",
                description=(
                    "GPT-5.5 ($5/$30) or GPT-5 Pro ($15/$120) is being used for tasks "
                    "that GPT-5 Mini or GPT-5 Nano can handle more efficiently."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    any(m in ctx.model.lower() for m in ("gpt-5.5", "gpt-5-pro", "gpt5pro"))
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Route simple classification and extraction to GPT-5 Nano, "
                        "and standard summarization or transformation to GPT-5 Mini. "
                        "Reserve GPT-5.5+ for complex, multi-step reasoning."
                    ),
                    estimated_savings="Up to 95% by routing simple work to GPT-5 Nano/Mini",
                    implementation_hint='model="gpt-5-nano"  # or "gpt-5-mini"',
                    documentation_url="https://developers.openai.com/api/docs/guides/latest-model",
                ),
                tags=["model-selection", "cost", "openai"],
            ),
            # ── Batch / Flex tier ────────────────────────────────────────────
            Rule(
                id="OAI-005",
                name="Flex processing tier not considered",
                description=(
                    "OpenAI Flex processing combines batch rates + prompt caching discounts "
                    "for the lowest possible token costs. It is not in use."
                ),
                severity=Severity.OPTIMIZATION,
                category="batch-processing",
                condition=lambda ctx: (
                    not ctx.batch_processing
                    and ctx.application_type == ApplicationType.BATCH_PROCESSING
                ),
                action=RuleAction(
                    recommendation=(
                        "Use the Flex processing tier for bulk offline workloads. "
                        "Combines batch discount (50%) + prompt caching savings."
                    ),
                    estimated_savings="50–75% combined savings",
                    implementation_hint=(
                        'client.chat.completions.create(..., extra_body={"processing_tier": "flex"})'
                    ),
                    documentation_url="https://platform.openai.com/docs/api-reference/chat",
                ),
                tags=["batch", "flex", "cost", "openai"],
            ),
            # ── Fine-tuning ──────────────────────────────────────────────────
            Rule(
                id="OAI-006",
                name="High-volume repetitive task — fine-tuning not evaluated",
                description=(
                    "This task type is repetitive at high volume and fine-tuning is available "
                    "on this provider, but no fine-tuned model is in use. "
                    "Fine-tuning a smaller model often matches flagship quality at 70–90% less cost."
                ),
                severity=Severity.OPTIMIZATION,
                category="model-selection",
                condition=lambda ctx: (
                    ctx.fine_tuning_available
                    and ctx.daily_requests > 5000
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                    )
                    and not any(m in ctx.model.lower() for m in ("ft:", "fine"))
                ),
                action=RuleAction(
                    recommendation=(
                        "Fine-tune the smallest available model that meets quality targets "
                        "on task-specific data. Benchmark against GPT-5.5 before production rollout."
                    ),
                    estimated_savings="70–90% long-term for high-volume repetitive tasks",
                    implementation_hint=(
                        "Upload JSONL training data → POST /fine_tuning/jobs → "
                        "Use fine-tuned model id in production."
                    ),
                    documentation_url="https://platform.openai.com/docs/guides/fine-tuning",
                ),
                tags=["fine-tuning", "cost", "openai"],
            ),
            # ── Reasoning tokens ─────────────────────────────────────────────
            Rule(
                id="OAI-007",
                name="o-series reasoning model for non-reasoning task",
                description=(
                    "An OpenAI o-series model (o1, o3, o4-mini) is in use for a task "
                    "that does not require deep chain-of-thought reasoning. "
                    "Internal reasoning tokens are billed at full output rates."
                ),
                severity=Severity.WARNING,
                category="model-config",
                condition=lambda ctx: (
                    any(m in ctx.model.lower() for m in ("o1", "o3", "o4"))
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.CHATBOT,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Use GPT-5 Mini or GPT-5 Nano for simple non-reasoning tasks. "
                        "For GPT-5.5, lower reasoning effort instead of using a dedicated reasoning model."
                    ),
                    estimated_savings="30–70% by eliminating unnecessary reasoning overhead",
                    implementation_hint='model="gpt-5-mini", reasoning={"effort": "low"}',
                    documentation_url="https://developers.openai.com/api/docs/guides/latest-model",
                ),
                tags=["reasoning", "o-series", "cost", "openai"],
            ),
        ]
