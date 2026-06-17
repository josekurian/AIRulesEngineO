"""
TokenUsageContext — the evaluation context for all token rule sets.

This is the single object passed to every token rule condition.
It captures everything a rule might need to assess token efficiency.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class ApplicationType(str, Enum):
    """High-level application category — used to select relevant rules."""

    CHATBOT = "chatbot"               # Interactive multi-turn conversation
    RAG = "rag"                       # Retrieval-augmented generation
    AGENT = "agent"                   # Autonomous multi-step agent
    BATCH_PROCESSING = "batch"        # Offline bulk processing pipeline
    CODE_GENERATION = "code_gen"      # Code completion / generation
    SUMMARIZATION = "summarization"   # Document or content summarization
    CLASSIFICATION = "classification" # Text classification / labelling
    EXTRACTION = "extraction"         # Structured data extraction
    FINE_TUNING = "fine_tuning"       # Fine-tuning data generation
    EMBEDDING = "embedding"           # Embedding generation
    CUSTOM = "custom"                 # Unknown / other


@dataclass
class TokenUsageContext:
    """
    Snapshot of a single request's token usage and configuration.

    Pass this to a rule set's ``.evaluate()`` method.  All numeric values
    default to 0 / False so callers only need to set what they know.

    Attributes:
        provider:                  Lowercase provider key (e.g. "anthropic")
        model:                     Model identifier (e.g. "claude-sonnet-4-6")
        input_tokens:              Tokens in the prompt (system + user + history)
        output_tokens:             Tokens in the completion
        system_prompt_tokens:      Tokens in the system prompt alone
        conversation_turns:        Number of prior turns included in context
        context_window_size:       Model's maximum context window (tokens)
        prompt_caching_enabled:    Whether provider prompt caching is active
        cache_hit_rate:            Fraction of input tokens served from cache (0.0–1.0)
        batch_processing:          Whether using the batch / async API tier
        extended_thinking:         Whether chain-of-thought / reasoning mode is on
        rag_enabled:               Whether RAG is used instead of full-doc context
        full_document_in_context:  True if entire documents are pasted inline
        max_tokens_set:            Whether max_tokens param is explicitly set
        max_tokens_value:          The max_tokens value (0 = not set)
        structured_output:         True if JSON/YAML schema output is enforced
        streaming:                 True if streaming responses are used
        application_type:          Category of application (see ApplicationType)
        daily_requests:            Approximate daily request volume
        monthly_budget_usd:        Configured monthly budget (0 = not set)
        retry_rate:                Fraction of requests that are retries (0.0–1.0)
        error_rate:                Fraction of requests ending in error
        fine_tuning_available:     Whether fine-tuned model is available for this task
        model_routing_enabled:     Whether intelligent model routing is configured
        metadata:                  Free-form extra data for custom rules
    """

    # ── Identity ──────────────────────────────────────────────────────────────
    provider: str = ""
    model: str = ""

    # ── Token counts ──────────────────────────────────────────────────────────
    input_tokens: int = 0
    output_tokens: int = 0
    system_prompt_tokens: int = 0
    conversation_turns: int = 0
    context_window_size: int = 0

    # ── Caching & batching ────────────────────────────────────────────────────
    prompt_caching_enabled: bool = False
    cache_hit_rate: float = 0.0          # 0.0 – 1.0
    batch_processing: bool = False

    # ── Model config ──────────────────────────────────────────────────────────
    extended_thinking: bool = False
    rag_enabled: bool = False
    full_document_in_context: bool = False
    max_tokens_set: bool = False
    max_tokens_value: int = 0
    structured_output: bool = False
    streaming: bool = False
    model_routing_enabled: bool = False

    # ── Application profile ───────────────────────────────────────────────────
    application_type: ApplicationType = ApplicationType.CUSTOM
    daily_requests: int = 0

    # ── Cost & ops ────────────────────────────────────────────────────────────
    monthly_budget_usd: float = 0.0
    retry_rate: float = 0.0              # 0.0 – 1.0
    error_rate: float = 0.0
    fine_tuning_available: bool = False

    # ── Free-form extras ──────────────────────────────────────────────────────
    metadata: dict[str, Any] = field(default_factory=dict)

    # ── Derived helpers ───────────────────────────────────────────────────────

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    @property
    def output_input_ratio(self) -> float:
        if self.input_tokens == 0:
            return 0.0
        return self.output_tokens / self.input_tokens

    @property
    def context_utilization(self) -> float:
        """Fraction of context window used (0.0–1.0)."""
        if self.context_window_size == 0:
            return 0.0
        return min(1.0, self.total_tokens / self.context_window_size)

    def __str__(self) -> str:
        return (
            f"TokenUsageContext("
            f"provider={self.provider!r}, model={self.model!r}, "
            f"input={self.input_tokens}, output={self.output_tokens}, "
            f"app={self.application_type.value})"
        )
