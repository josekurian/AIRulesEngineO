"""MetaAgentTuningRuleSet — Llama agent optimisation rules.

Meta / Llama agent strengths:
  • Llama Stack for standardised agent tool calling and safety
  • Full model weights for custom fine-tuning on agent tasks
  • Quantisation (GGUF, GPTQ) to run agents on commodity GPUs
  • Open weights = zero marginal cost at scale (self-hosted)
  • Llama Guard for open-source safety filtering
  • Meta's Llama 3.3 70B performs near GPT-4o on many tasks
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType, MemoryType, AgentFramework


@RuleSetRegistry.register
class MetaAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-meta"
    ruleset_name = "Meta Llama — Agent Tuning"
    provider     = "meta"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://llama.meta.com/docs/agentic_system/",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            Rule(
                "META-AGT-001", "Llama Stack not used for standardised agent tooling",
                "Agent uses custom tool calling implementation; Llama Stack provides a "
                "standardised interface for tool calling, safety, memory, and eval.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: ctx.framework not in (AgentFramework.LLAMA_STACK,),
                RuleAction(
                    "Adopt Llama Stack for standardised agent orchestration and safety.",
                    "Consistent tool calling format; built-in Llama Guard safety; eval harness",
                    "from llama_stack_client import LlamaStackClient; client.agents.create(...)",
                    "https://github.com/meta-llama/llama-stack",
                ),
                ["orchestration", "llama-stack", "meta"],
            ),
            Rule(
                "META-AGT-002", "Agent not fine-tuned on task-specific data",
                "Generic Llama used for a specialised repetitive task — fine-tuning on "
                "domain data dramatically improves accuracy and reduces prompt length.",
                Severity.OPTIMIZATION, "model-config",
                lambda ctx: (
                    ctx.daily_agent_runs > 1000
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.DATA_PIPELINE,
                        AgentAppType.CODING,
                        AgentAppType.CLASSIFICATION,
                    ) if hasattr(AgentAppType, "CLASSIFICATION") else False
                ),
                RuleAction(
                    "Fine-tune Llama 3.1 8B on task-specific data with LoRA/QLoRA.",
                    "50–80% shorter prompts post fine-tune; higher accuracy than few-shot",
                    "torchtune fine-tune --config llama3_1/8B_lora_single_device.yaml",
                    "https://pytorch.org/torchtune/stable/index.html",
                ),
                ["fine-tuning", "efficiency", "meta"],
            ),
            Rule(
                "META-AGT-003", "Large Llama model not quantised for self-hosted deployment",
                "Running Llama 70B/405B in full FP16/BF16 requires 8–16 A100 GPUs; "
                "4-bit quantisation (GGUF/GPTQ) cuts memory 4× with <5% quality loss.",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "70b" in ctx.model.lower() or "405b" in ctx.model.lower()
                ) and ctx.metadata.get("deployment") == "self_hosted",
                RuleAction(
                    "Use 4-bit quantisation (GGUF Q4_K_M or GPTQ) for self-hosted Llama 70B.",
                    "4× GPU memory reduction; runs on 2× A100 instead of 8×",
                    "ollama pull llama3.3:70b-instruct-q4_K_M",
                    "https://llama.meta.com/docs/how-to-guides/quantization/",
                ),
                ["cost", "quantisation", "meta"],
            ),
            Rule(
                "META-AGT-004", "Llama Guard not applied for safety filtering",
                "Agent I/O not filtered through Llama Guard — open-source safety "
                "model available at no cost that catches harmful content and jailbreaks.",
                Severity.CRITICAL, "safety",
                lambda ctx: not ctx.guardrails_enabled,
                RuleAction(
                    "Apply Llama Guard 3 to all agent inputs and outputs as a safety layer.",
                    "Free open-source safety filtering; catches >95% of common attack patterns",
                    "safety_response = llama_guard.classify(messages=[...])",
                    "https://llama.meta.com/docs/model-cards-and-prompt-formats/llama-guard-3/",
                ),
                ["safety", "llama-guard", "meta"],
            ),
            Rule(
                "META-AGT-005", "Small Llama used as orchestrator for complex tasks",
                "Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning "
                "— these models lack the reasoning needed for reliable plan generation.",
                Severity.WARNING, "model-config",
                lambda ctx: (
                    any(s in ctx.model.lower() for s in ("1b", "3b", "8b"))
                    and ctx.is_multi_agent
                    and ctx.planning_enabled
                ),
                RuleAction(
                    "Use Llama 3.3 70B or 3.1 405B as orchestrator; 8B for subagent steps.",
                    "Dramatically better plan quality and instruction following",
                    "orchestrator='llama3.3-70b-instruct'; subagent='llama3.1-8b-instruct'",
                ),
                ["model-config", "planning", "meta"],
            ),
            Rule(
                "META-AGT-006", "vLLM not used for high-throughput self-hosted serving",
                "Self-hosted Llama served with naive Hugging Face inference — missing "
                "continuous batching, PagedAttention, and tensor parallelism of vLLM.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    ctx.daily_agent_runs > 500
                    and ctx.metadata.get("deployment") == "self_hosted"
                    and ctx.metadata.get("serving_engine", "") != "vllm"
                ),
                RuleAction(
                    "Deploy self-hosted Llama with vLLM for production-grade throughput.",
                    "5–24× throughput improvement over naive HuggingFace serving",
                    "vllm serve meta-llama/Llama-3.3-70B-Instruct --tensor-parallel-size 4",
                    "https://docs.vllm.ai/",
                ),
                ["performance", "vllm", "meta"],
            ),
        ]
