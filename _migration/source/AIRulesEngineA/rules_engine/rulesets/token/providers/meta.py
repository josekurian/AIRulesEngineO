"""
MetaTokenRuleSet — token optimization rules for Meta Llama models.

Meta Llama models are open-source and typically self-hosted or accessed via
cloud providers (AWS Bedrock, Azure, Google Vertex AI, Together AI, Replicate).

Covers: Llama 3.x, Llama 4, Code Llama, Llama Guard
Key cost drivers differ from API providers:
  - Self-hosted: GPU compute cost is the primary driver (not per-token API fees)
  - Managed (Bedrock/Azure): per-token pricing applies
  - Context window: 128K (Llama 3.x), 1M+ (Llama 4 multimodal)
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class MetaTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules for Meta Llama models."""

    ruleset_id = "token-meta"
    ruleset_name = "Meta Llama — Token Optimization"
    provider = "meta"
    metadata = {
        "version": "1.0.0",
        "docs": "https://llama.meta.com/docs/",
        "pricing_ref": "https://llama.meta.com/",
        "note": "Meta Llama is open-source; costs depend on hosting provider.",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Model size selection ─────────────────────────────────────────
            Rule(
                id="META-001",
                name="Using 70B+ parameter model for tasks suited to 8B",
                description=(
                    "A large Llama model (70B or larger) is in use for a task where "
                    "the 8B model achieves comparable quality at 60–80% lower inference cost "
                    "and significantly lower latency."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    any(s in ctx.model.lower() for s in ("70b", "405b", "llama-4"))
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                        ApplicationType.SUMMARIZATION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Benchmark Llama 3.2 8B for your task. For classification and "
                        "extraction, it typically matches 70B quality at 60–80% lower cost."
                    ),
                    estimated_savings="60–80% on inference compute or API costs",
                    implementation_hint='model="meta-llama/Llama-3.2-8B-Instruct"',
                ),
                tags=["model-selection", "cost", "meta"],
            ),
            # ── Quantization ─────────────────────────────────────────────────
            Rule(
                id="META-002",
                name="Full-precision model — quantization not applied",
                description=(
                    "Full FP16/BF16 precision is in use. 4-bit or 8-bit quantization "
                    "reduces GPU memory by 50–75% with minimal quality loss, enabling "
                    "smaller and cheaper GPU instances."
                ),
                severity=Severity.WARNING,
                category="infrastructure",
                condition=lambda ctx: (
                    not ctx.metadata.get("quantized")
                    and ctx.metadata.get("self_hosted")
                ),
                action=RuleAction(
                    recommendation=(
                        "Apply 4-bit quantization (GGUF/GPTQ/AWQ) for inference. "
                        "Reduces GPU memory by 75%, enabling half the GPU count."
                    ),
                    estimated_savings="50–75% on GPU instance costs for self-hosted deployments",
                    implementation_hint=(
                        "# Using llama.cpp (GGUF):\n"
                        "model = Llama(model_path='llama-3.2-8b-Q4_K_M.gguf', n_ctx=4096)\n\n"
                        "# Using transformers + bitsandbytes:\n"
                        "model = AutoModelForCausalLM.from_pretrained(name, load_in_4bit=True)"
                    ),
                ),
                tags=["quantization", "infrastructure", "meta"],
            ),
            # ── Batch inference ──────────────────────────────────────────────
            Rule(
                id="META-003",
                name="Single-request inference — batching not used",
                description=(
                    "Llama is called one request at a time. "
                    "GPU compute is most efficient when requests are batched, "
                    "spreading fixed overhead across multiple inferences."
                ),
                severity=Severity.WARNING,
                category="batch-processing",
                condition=lambda ctx: (
                    not ctx.batch_processing
                    and ctx.metadata.get("self_hosted")
                    and ctx.daily_requests > 500
                    and ctx.application_type != ApplicationType.CHATBOT
                ),
                action=RuleAction(
                    recommendation=(
                        "Enable continuous batching in your inference server "
                        "(vLLM, TGI, or TensorRT-LLM) to maximize GPU utilization."
                    ),
                    estimated_savings="2–8× GPU throughput improvement = equivalent cost reduction",
                    implementation_hint=(
                        "# vLLM with continuous batching:\n"
                        "vllm serve meta-llama/Llama-3.2-70B-Instruct \\\n"
                        "  --max-num-seqs 256 --enable-chunked-prefill"
                    ),
                ),
                tags=["batch", "infrastructure", "meta"],
            ),
            # ── Speculative decoding ─────────────────────────────────────────
            Rule(
                id="META-004",
                name="Speculative decoding not enabled for latency-sensitive workloads",
                description=(
                    "Speculative decoding uses a small draft model to predict tokens "
                    "that the large model verifies in parallel, reducing latency by 2–3× "
                    "with no quality change."
                ),
                severity=Severity.OPTIMIZATION,
                category="infrastructure",
                condition=lambda ctx: (
                    ctx.metadata.get("self_hosted")
                    and ctx.application_type == ApplicationType.CHATBOT
                    and not ctx.metadata.get("speculative_decoding")
                ),
                action=RuleAction(
                    recommendation=(
                        "Enable speculative decoding with a smaller draft model "
                        "(e.g., Llama 3.2 1B as draft for Llama 3.2 70B main)."
                    ),
                    estimated_savings="2–3× latency reduction → enables smaller GPU instances",
                    implementation_hint=(
                        "# vLLM speculative decoding:\n"
                        "vllm serve meta-llama/Llama-3.2-70B-Instruct \\\n"
                        "  --speculative-model meta-llama/Llama-3.2-1B \\\n"
                        "  --num-speculative-tokens 5"
                    ),
                ),
                tags=["speculative-decoding", "latency", "meta"],
            ),
            # ── Managed vs self-hosted ───────────────────────────────────────
            Rule(
                id="META-005",
                name="Self-hosted Llama at low volume — managed API may be cheaper",
                description=(
                    "Request volume is low but infrastructure costs for self-hosting "
                    "Llama are fixed. At low volume, managed API providers "
                    "(AWS Bedrock, Together AI) may cost less than dedicated GPU instances."
                ),
                severity=Severity.OPTIMIZATION,
                category="deployment",
                condition=lambda ctx: (
                    ctx.metadata.get("self_hosted")
                    and ctx.daily_requests < 1000
                ),
                action=RuleAction(
                    recommendation=(
                        "Compare cost of self-hosted GPU instance vs. managed API "
                        "(Together AI, Replicate, AWS Bedrock). "
                        "Below ~1K req/day, managed API is typically cheaper."
                    ),
                    estimated_savings="50–80% at low volume by switching to managed API",
                    implementation_hint=(
                        "Together AI: $0.18/1M input tokens for Llama 3.2 70B\n"
                        "AWS Bedrock: ~$0.80/1M input for Llama 3 70B\n"
                        "vs. GPU instance: ~$0.60–2.00/hr (fixed, even when idle)"
                    ),
                ),
                tags=["deployment", "cost", "meta"],
            ),
        ]
