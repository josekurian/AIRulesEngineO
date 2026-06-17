"""
MicrosoftTokenRuleSet — token optimization rules for Microsoft Azure OpenAI Service.

Covers: GPT-5-nano, GPT-4.1 Mini, GPT-4.1, GPT-4o, GPT-5.2 on Azure
Pricing (June 2026): Mirrors OpenAI direct rates + 15–40% infrastructure overhead
Context: 128K tokens on most models
Caching: Auto-caching mirrors OpenAI behavior
Batch: 50% off, 24h turnaround
PTUs: Provisioned Throughput Units — up to 70% savings for sustained workloads
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class MicrosoftTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules specific to Microsoft Azure OpenAI Service."""

    ruleset_id = "token-microsoft"
    ruleset_name = "Microsoft Azure OpenAI — Token Optimization"
    provider = "microsoft"
    metadata = {
        "version": "1.0.0",
        "docs": "https://learn.microsoft.com/en-us/azure/ai-services/openai/",
        "pricing_ref": "https://azure.microsoft.com/en-us/pricing/details/azure-openai/",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── PTU evaluation ───────────────────────────────────────────────
            Rule(
                id="MSFT-001",
                name="High sustained traffic — PTUs not evaluated",
                description=(
                    "Request volume suggests sustained high throughput but Provisioned "
                    "Throughput Units (PTUs) are not in use. PTUs can reduce per-token "
                    "costs by up to 70% for predictable, high-volume workloads."
                ),
                severity=Severity.WARNING,
                category="deployment",
                condition=lambda ctx: ctx.daily_requests > 10_000 and not ctx.metadata.get("ptu_enabled"),
                action=RuleAction(
                    recommendation=(
                        "Evaluate PTU deployment for sustained workloads. "
                        "PTUs start at ~$2,448/month and break even at roughly 10K+ daily requests."
                    ),
                    estimated_savings="Up to 70% on per-token costs vs. pay-per-token",
                    implementation_hint=(
                        "In Azure Portal: Azure OpenAI → Quota → Request PTU quota → "
                        "Create deployment with 'Provisioned' capacity type."
                    ),
                    documentation_url="https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/provisioned-throughput",
                ),
                tags=["ptu", "deployment", "microsoft"],
            ),
            # ── Infrastructure overhead awareness ────────────────────────────
            Rule(
                id="MSFT-002",
                name="Azure infrastructure overhead not accounted for",
                description=(
                    "Azure OpenAI per-token prices match OpenAI direct rates, but "
                    "total bills run 15–40% higher due to support plans, data transfer, "
                    "VNet/private endpoint costs, and monitoring overhead."
                ),
                severity=Severity.INFO,
                category="cost-awareness",
                condition=lambda ctx: ctx.monthly_budget_usd > 0,
                action=RuleAction(
                    recommendation=(
                        "Add a 25% buffer to your Azure OpenAI cost estimates. "
                        "Audit support plan tier, data egress, and monitoring costs quarterly."
                    ),
                    estimated_savings="Prevents budget surprises",
                    implementation_hint=(
                        "Use Azure Cost Analysis to break down: token costs vs. "
                        "support/networking/monitoring overhead."
                    ),
                ),
                tags=["cost-awareness", "azure", "microsoft"],
            ),
            # ── Model tier ───────────────────────────────────────────────────
            Rule(
                id="MSFT-003",
                name="GPT-4o used for tasks suited to GPT-5-nano or GPT-4.1-mini",
                description=(
                    "GPT-4o ($2.50/$10) is being used for classification or extraction "
                    "tasks that GPT-5-nano ($0.05/$0.40) or GPT-4.1-mini ($0.40/$1.60) "
                    "handles equally well at 95% lower cost."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    "gpt-4o" in ctx.model.lower()
                    and "mini" not in ctx.model.lower()
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Downgrade to gpt-5-nano or gpt-5-mini for simple classification "
                        "and extraction tasks on Azure OpenAI."
                    ),
                    estimated_savings="Up to 95% for classification/extraction tasks",
                    implementation_hint='deployment_name="gpt-5-nano"  # or "gpt-5-mini"',
                    documentation_url="https://learn.microsoft.com/azure/ai-services/openai/concepts/models",
                ),
                tags=["model-selection", "cost", "microsoft"],
            ),
            # ── Rate limit error handling ────────────────────────────────────
            Rule(
                id="MSFT-004",
                name="No retry strategy for Azure rate limits",
                description=(
                    "Azure OpenAI enforces per-region, per-model TPM and RPM limits. "
                    "Without proper retry logic, rate-limit errors cause token waste "
                    "from redundant retries and failed requests."
                ),
                severity=Severity.WARNING,
                category="reliability",
                condition=lambda ctx: ctx.error_rate > 0.05,
                action=RuleAction(
                    recommendation=(
                        "Implement exponential backoff with jitter for 429 (rate limit) errors. "
                        "Consider load-balancing across multiple Azure regions."
                    ),
                    estimated_savings="5–15% by eliminating failed-request token waste",
                    implementation_hint=(
                        "from openai import AzureOpenAI\n"
                        "# Use azure-retry or tenacity with:\n"
                        "@retry(wait=wait_exponential(min=1, max=60), "
                        "retry=retry_if_exception_type(RateLimitError))"
                    ),
                ),
                tags=["reliability", "rate-limit", "microsoft"],
            ),
            # ── Private endpoint cost ────────────────────────────────────────
            Rule(
                id="MSFT-005",
                name="Private endpoint data transfer costs",
                description=(
                    "Azure private endpoints incur data transfer charges that are not "
                    "reflected in per-token pricing. High-volume applications may see "
                    "significant unexpected egress fees."
                ),
                severity=Severity.INFO,
                category="cost-awareness",
                condition=lambda ctx: ctx.daily_requests > 5000 and ctx.metadata.get("private_endpoint"),
                action=RuleAction(
                    recommendation=(
                        "Monitor Azure data transfer costs separately from token costs. "
                        "Use Azure Cost Analysis with resource tags to isolate AI egress."
                    ),
                    estimated_savings="Prevents unbudgeted egress costs",
                    implementation_hint="Tag all AOAI resources with cost-center tags and create a Cost Analysis filter.",
                ),
                tags=["cost-awareness", "networking", "microsoft"],
            ),
            # ── Caching ─────────────────────────────────────────────────────
            self._make_caching_rule(
                rule_id="MSFT-006",
                provider_name="Azure OpenAI",
                savings="50% on auto-cached input tokens (prompts ≥1,024 tokens)",
                hint=(
                    "Azure OpenAI auto-caches prompts ≥1,024 tokens, same as OpenAI direct. "
                    "No API changes needed — ensure your stable prefix exceeds this threshold."
                ),
                docs_url="https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/prompt-caching",
            ),
        ]
