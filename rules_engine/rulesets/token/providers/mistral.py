"""
MistralTokenRuleSet — token optimization rules for Mistral AI models.

Covers: Mistral Large, Mistral Small, Mistral Nemo, Mixtral 8x7B/8x22B,
        Codestral, Mistral Embed
Key features:
  - Available via la Plateforme API (api.mistral.ai) or self-hosted
  - Mixtral uses Mixture-of-Experts (MoE): 8 experts, 2 active per token
  - Codestral: purpose-built for code generation, fill-in-the-middle
  - Mistral Small: excellent cost-efficiency for common tasks
  - Batch API: 50% off, async processing
  - Function calling and JSON mode available on all models
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class MistralTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules for Mistral AI models."""

    ruleset_id = "token-mistral"
    ruleset_name = "Mistral AI — Token Optimization"
    provider = "mistral"
    metadata = {
        "version": "1.0.0",
        "docs": "https://docs.mistral.ai/",
        "pricing_ref": "https://mistral.ai/technology/#pricing",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Model tier selection ─────────────────────────────────────────
            Rule(
                id="MST-001",
                name="Mistral Large used for tasks suited to Mistral Small",
                description=(
                    "Mistral Large is in use for a task type where Mistral Small "
                    "achieves comparable results at 5–8× lower cost."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    "large" in ctx.model.lower()
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.CHATBOT,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Benchmark mistral-small-latest for your task. "
                        "Mistral Small is optimized for fast, cost-efficient standard tasks."
                    ),
                    estimated_savings="60–80% by switching to Mistral Small",
                    implementation_hint='model="mistral-small-latest"',
                ),
                tags=["model-selection", "cost", "mistral"],
            ),
            # ── Codestral for code tasks ─────────────────────────────────────
            Rule(
                id="MST-002",
                name="Using general model for code generation — Codestral available",
                description=(
                    "A general-purpose Mistral model is used for code generation. "
                    "Codestral is purpose-built for code, faster, and cheaper per token "
                    "with superior fill-in-the-middle (FIM) support."
                ),
                severity=Severity.OPTIMIZATION,
                category="model-selection",
                condition=lambda ctx: (
                    ctx.application_type == ApplicationType.CODE_GENERATION
                    and "codestral" not in ctx.model.lower()
                ),
                action=RuleAction(
                    recommendation=(
                        "Switch to Codestral for all code generation, completion, "
                        "and fill-in-the-middle tasks."
                    ),
                    estimated_savings="20–40% lower cost + better code quality",
                    implementation_hint=(
                        'model="codestral-latest"\n\n'
                        "# For fill-in-the-middle:\n"
                        "client.fim.complete(model='codestral-latest', "
                        "prompt='def hello(', suffix='return greeting')"
                    ),
                    documentation_url="https://docs.mistral.ai/capabilities/code_generation/",
                ),
                tags=["model-selection", "code", "mistral"],
            ),
            # ── Mixtral MoE efficiency ───────────────────────────────────────
            Rule(
                id="MST-003",
                name="Mixtral context window utilization suboptimal",
                description=(
                    "Mixtral's Mixture-of-Experts architecture is most cost-efficient "
                    "at medium context lengths (4K–16K tokens). Very short prompts "
                    "underutilize the model, and very long prompts may be handled "
                    "more efficiently by Mistral Nemo."
                ),
                severity=Severity.INFO,
                category="model-config",
                condition=lambda ctx: (
                    "mixtral" in ctx.model.lower()
                    and (ctx.input_tokens < 500 or ctx.input_tokens > 50_000)
                ),
                action=RuleAction(
                    recommendation=(
                        "For very short prompts (<500 tokens): use Mistral Small. "
                        "For very long contexts (>50K): consider Mistral Nemo (128K window) "
                        "or chunked processing."
                    ),
                    estimated_savings="10–30% by matching model to workload size",
                    implementation_hint=(
                        'model="mistral-small-latest"  # for <500 token prompts\n'
                        'model="open-mistral-nemo"     # for 50K+ token contexts'
                    ),
                ),
                tags=["model-config", "mixtral", "mistral"],
            ),
            # ── Batch API ────────────────────────────────────────────────────
            Rule(
                id="MST-004",
                name="Mistral Batch API not used for async workloads",
                description=(
                    "Mistral offers a Batch API at 50% discount for async workloads. "
                    "Real-time API is in use for a workload that does not require "
                    "immediate responses."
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
                    recommendation=(
                        "Use the Mistral Batch API for offline processing workloads."
                    ),
                    estimated_savings="50% on all token costs",
                    implementation_hint=(
                        "client.batch.jobs.create(\n"
                        "    model='mistral-small-latest',\n"
                        "    input_files=[file_id],\n"
                        "    endpoint='/v1/chat/completions'\n"
                        ")"
                    ),
                    documentation_url="https://docs.mistral.ai/capabilities/batch/",
                ),
                tags=["batch", "cost", "mistral"],
            ),
            # ── JSON mode ────────────────────────────────────────────────────
            Rule(
                id="MST-005",
                name="JSON mode not used for structured output tasks",
                description=(
                    "Mistral's native JSON mode is not enabled for extraction or "
                    "classification tasks. Without it, the model may generate "
                    "preamble and explanation tokens before the JSON payload."
                ),
                severity=Severity.OPTIMIZATION,
                category="output-control",
                condition=lambda ctx: (
                    not ctx.structured_output
                    and ctx.application_type in (
                        ApplicationType.EXTRACTION,
                        ApplicationType.CLASSIFICATION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Enable response_format JSON mode for structured output tasks. "
                        "Eliminates narrative padding before and after JSON."
                    ),
                    estimated_savings="10–20% on output tokens",
                    implementation_hint=(
                        'response_format={"type": "json_object"}'
                    ),
                    documentation_url="https://docs.mistral.ai/capabilities/structured-outputs/json-mode/",
                ),
                tags=["structured-output", "json", "mistral"],
            ),
            # ── Function calling efficiency ──────────────────────────────────
            Rule(
                id="MST-006",
                name="Tool definitions not cached — adding tokens on every call",
                description=(
                    "Tool/function definitions are re-sent with every request. "
                    "If tools are static, their JSON schemas add significant token overhead "
                    "that is rebilled on every API call."
                ),
                severity=Severity.WARNING,
                category="caching",
                condition=lambda ctx: (
                    ctx.metadata.get("tool_count", 0) > 3
                    and not ctx.prompt_caching_enabled
                ),
                action=RuleAction(
                    recommendation=(
                        "Keep tool definitions minimal and stable. "
                        "Remove unused tools from the tools array on each call. "
                        "A large tools array can add 500–2,000+ tokens per request."
                    ),
                    estimated_savings="5–20% by trimming tool definitions",
                    implementation_hint=(
                        "Pass only the tools relevant to the current task, not all tools.\n"
                        "tools = [tool for tool in ALL_TOOLS if relevant_for(task)]"
                    ),
                ),
                tags=["function-calling", "tools", "mistral"],
            ),
        ]
