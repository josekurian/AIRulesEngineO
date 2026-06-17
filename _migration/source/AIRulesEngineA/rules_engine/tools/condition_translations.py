"""Hand-verified condition translations for every unique AIRulesEngineA rule.

Per ``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` §4, the 459/559-rule
reference catalogs' ``condition`` fields were template-generated and do not
reflect the actual Python ``Rule.condition`` lambdas. This module is the
*regenerated, fidelity-checked* replacement: one entry per unique
``rule.id``, transcribed directly from
``rules_engine/rulesets/{token,agent}/**`` and verified against
``rules_engine/core/selftest.py`` scenarios in
``tests/test_urf_catalog.py``.

There are exactly 144 unique rule ids across the 359 (rule, ruleset)
instances — 25 universal (10 ``TOK-U-*`` + 15 ``AGT-U-*``, reused verbatim
across every provider of their type) plus 119 provider-specific ids. Each
maps to a single condition tree (the ``{"all": [...]}`` / ``{"any": [...]}``
shape from ``rules_engine.core.urf.ConditionGroup``), evaluated against the
flat facts dict produced by ``rules_engine.core.facts``.

Provider scoping is *not* embedded in these conditions — it is handled by
the URF catalog's ``provider`` field / ``URFCatalog.filter()`` (6-step
pattern, step 2), matching how ``RuleSetRegistry`` already scopes rules by
ruleset/provider before evaluation.

Two source rules (``GOOG-AGT-005``, ``META-AGT-002``) have conditions that
are *unconditionally False* due to bugs in the original lambda (a Python
chained-comparison quirk and an ``AgentAppType`` enum that lacks the
``CLASSIFICATION`` member the lambda probes for, respectively). To preserve
exact behavioral fidelity with ``rule.condition(ctx)`` (required by the
cross-validation tests), these are translated to the constant ``_const_false``
fact rather than "fixed". See ``docs/UNIVERSAL_FORMAT.md`` for details.
"""
from __future__ import annotations

from typing import Any

# ──────────────────────────────────────────────────────────────────────────
#  Token rule conditions (TOK-U-* + 9 provider sets)
# ──────────────────────────────────────────────────────────────────────────

_TOKEN_CONDITIONS: dict[str, dict[str, Any]] = {
    "TOK-U-001": {"all": [
        {"fact": "max_tokens_set", "operator": "is_false_or_missing", "value": True},
    ]},
    "TOK-U-002": {"all": [
        {"fact": "structured_output", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["extraction", "classification", "rag"]},
    ]},
    "TOK-U-003": {"all": [
        {"fact": "full_document_in_context", "operator": "is_true", "value": True},
        {"fact": "rag_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "TOK-U-004": {"all": [
        {"fact": "conversation_turns", "operator": "greater_than", "value": 10},
        {"fact": "application_type", "operator": "equals", "value": "chatbot"},
    ]},
    "TOK-U-005": {"all": [
        {"fact": "retry_rate", "operator": "greater_than", "value": 0.10},
    ]},
    "TOK-U-006": {"all": [
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 1000},
        {"fact": "application_type", "operator": "not_in", "value": ["fine_tuning", "embedding"]},
    ]},
    "TOK-U-007": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["batch", "summarization", "extraction", "fine_tuning"]},
    ]},
    "TOK-U-008": {"all": [
        {"fact": "extended_thinking", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "embedding"]},
    ]},
    "TOK-U-009": {"all": [
        {"fact": "monthly_budget_usd", "operator": "less_than_or_equal", "value": 0},
        {"fact": "daily_requests", "operator": "greater_than", "value": 0},
    ]},
    "TOK-U-010": {"all": [
        {"fact": "system_prompt_tokens", "operator": "greater_than", "value": 1000},
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},

    # ── Anthropic ────────────────────────────────────────────────────────
    "ANTH-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "ANTH-002": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_true", "value": True},
        {"fact": "cache_hit_rate", "operator": "less_than", "value": 0.60},
    ]},
    "ANTH-003": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["batch", "summarization", "extraction"]},
    ]},
    "ANTH-004": {"all": [
        {"fact": "extended_thinking", "operator": "is_true", "value": True},
    ]},
    "ANTH-005": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "opus"},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "embedding"]},
    ]},
    "ANTH-006": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "opus"},
        {"fact": "model", "operator": "contains", "value": "4.7"},
    ]},
    "ANTH-007": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "haiku"},
        {"fact": "input_tokens", "operator": "greater_than", "value": 160_000},
    ]},

    # ── OpenAI ───────────────────────────────────────────────────────────
    "OAI-001": {"all": [
        {"fact": "input_tokens", "operator": "greater_than", "value": 272_000},
    ]},
    "OAI-002": {"all": [
        {"fact": "input_tokens", "operator": "less_than", "value": 1024},
        {"fact": "system_prompt_tokens", "operator": "greater_than", "value": 0},
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "OAI-003": {"all": [
        {"fact": "output_input_ratio", "operator": "greater_than", "value": 0.8},
        {"fact": "output_tokens", "operator": "greater_than", "value": 500},
    ]},
    "OAI-004": {"all": [
        {"fact": "model_lower", "operator": "contains_any", "value": ["gpt-5.5", "gpt-5-pro", "gpt5pro"]},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization"]},
    ]},
    "OAI-005": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "equals", "value": "batch"},
    ]},
    "OAI-006": {"all": [
        {"fact": "fine_tuning_available", "operator": "is_true", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 5000},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization"]},
        {"fact": "model_lower", "operator": "not_contains_any", "value": ["ft:", "fine"]},
    ]},
    "OAI-007": {"all": [
        {"fact": "model_lower", "operator": "contains_any", "value": ["o1", "o3", "o4"]},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization", "chatbot"]},
    ]},

    # ── Google ───────────────────────────────────────────────────────────
    "GGL-001": {"all": [
        {"fact": "input_tokens", "operator": "greater_than", "value": 200_000},
    ]},
    "GGL-002": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "GGL-003": {"all": [
        {"fact": "system_prompt_tokens", "operator": "less_than", "value": 32_768},
        {"fact": "prompt_caching_enabled", "operator": "is_true", "value": True},
    ]},
    "GGL-004": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "pro"},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization"]},
    ]},
    "GGL-005": {"all": [
        {"fact": "input_tokens", "operator": "greater_than", "value": 150_000},
        {"fact": "model_lower", "operator": "contains", "value": "pro"},
        {"fact": "application_type", "operator": "equals", "value": "summarization"},
    ]},
    "GGL-006": {"all": [
        {"fact": "extended_thinking", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction"]},
    ]},
    "GGL-007": {"all": [
        {"fact": "daily_requests", "operator": "less_than", "value": 500},
        {"fact": "monthly_budget_usd", "operator": "greater_than", "value": 0},
    ]},

    # ── Microsoft Azure ──────────────────────────────────────────────────
    "MSFT-001": {"all": [
        {"fact": "daily_requests", "operator": "greater_than", "value": 10_000},
        {"fact": "metadata.ptu_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "MSFT-002": {"all": [
        {"fact": "monthly_budget_usd", "operator": "greater_than", "value": 0},
    ]},
    "MSFT-003": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "gpt-4o"},
        {"fact": "model_lower", "operator": "not_contains", "value": "mini"},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction"]},
    ]},
    "MSFT-004": {"all": [
        {"fact": "error_rate", "operator": "greater_than", "value": 0.05},
    ]},
    "MSFT-005": {"all": [
        {"fact": "daily_requests", "operator": "greater_than", "value": 5000},
        {"fact": "metadata.private_endpoint", "operator": "is_true", "value": True},
    ]},
    "MSFT-006": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},

    # ── AWS Bedrock ──────────────────────────────────────────────────────
    "AWS-001": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["batch", "summarization", "extraction"]},
    ]},
    "AWS-002": {"all": [
        {"fact": "daily_requests", "operator": "greater_than", "value": 5000},
        {"fact": "metadata.provisioned_throughput", "operator": "is_false_or_missing", "value": True},
    ]},
    "AWS-003": {"all": [
        {"fact": "metadata.invocation_logging_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "AWS-004": {"all": [
        {"fact": "metadata.cross_region_inference", "operator": "is_false_or_missing", "value": True},
    ]},
    "AWS-005": {"all": [
        {"fact": "metadata.guardrails_enabled", "operator": "is_true", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 1000},
    ]},
    "AWS-006": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "claude"},
        {"fact": "model_lower", "operator": "contains", "value": "opus"},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction"]},
    ]},

    # ── Cohere ───────────────────────────────────────────────────────────
    "COH-001": {"all": [
        {"fact": "rag_enabled", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "equals", "value": "rag"},
        {"fact": "metadata.rerank_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "input_tokens", "operator": "greater_than", "value": 4000},
    ]},
    # NOTE: source is `"r+" in m.lower() or "command-r-plus" in m.lower() and
    # application_type == RAG`. Python `and` binds tighter than `or`, so this
    # is `("r+" in m) or (("command-r-plus" in m) and (app_type == RAG))`.
    # Preserved exactly (not "fixed") for fidelity with rule.condition(ctx).
    "COH-002": {"any": [
        {"fact": "model_lower", "operator": "contains", "value": "r+"},
        {"all": [
            {"fact": "model_lower", "operator": "contains", "value": "command-r-plus"},
            {"fact": "application_type", "operator": "equals", "value": "rag"},
        ]},
    ]},
    "COH-003": {"all": [
        {"fact": "full_document_in_context", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "equals", "value": "rag"},
        {"fact": "metadata.connectors_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "COH-004": {"all": [
        {"fact": "application_type", "operator": "equals", "value": "embedding"},
        {"fact": "metadata.embeddings_cached", "operator": "is_false_or_missing", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 500},
    ]},
    "COH-005": {"all": [
        {"fact": "application_type", "operator": "equals", "value": "embedding"},
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 100},
    ]},

    # ── xAI ──────────────────────────────────────────────────────────────
    "XAI-001": {"all": [
        {"fact": "metadata.live_search_enabled", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization"]},
    ]},
    "XAI-002": {"all": [
        {"fact": "model_lower", "operator": "in", "value": ["grok-3", "grok-2"]},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization", "chatbot"]},
    ]},
    "XAI-003": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "grok-3-mini"},
        {"fact": "extended_thinking", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction"]},
    ]},
    "XAI-004": {"all": [
        {"fact": "metadata.openai_sdk_compat", "operator": "is_false_or_missing", "value": True},
    ]},
    "XAI-005": {"all": [
        {"fact": "context_utilization", "operator": "greater_than", "value": 0.80},
        {"fact": "context_window_size", "operator": "greater_than", "value": 0},
    ]},

    # ── Meta (Llama) ─────────────────────────────────────────────────────
    "META-001": {"all": [
        {"fact": "model_lower", "operator": "contains_any", "value": ["70b", "405b", "llama-4"]},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization"]},
    ]},
    "META-002": {"all": [
        {"fact": "metadata.quantized", "operator": "is_false_or_missing", "value": True},
        {"fact": "metadata.self_hosted", "operator": "is_true", "value": True},
    ]},
    "META-003": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "metadata.self_hosted", "operator": "is_true", "value": True},
        {"fact": "daily_requests", "operator": "greater_than", "value": 500},
        {"fact": "application_type", "operator": "not_equals", "value": "chatbot"},
    ]},
    "META-004": {"all": [
        {"fact": "metadata.self_hosted", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "equals", "value": "chatbot"},
        {"fact": "metadata.speculative_decoding", "operator": "is_false_or_missing", "value": True},
    ]},
    "META-005": {"all": [
        {"fact": "metadata.self_hosted", "operator": "is_true", "value": True},
        {"fact": "daily_requests", "operator": "less_than", "value": 1000},
    ]},

    # ── Mistral ──────────────────────────────────────────────────────────
    "MST-001": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "large"},
        {"fact": "application_type", "operator": "in", "value": ["classification", "extraction", "summarization", "chatbot"]},
    ]},
    "MST-002": {"all": [
        {"fact": "application_type", "operator": "equals", "value": "code_gen"},
        {"fact": "model_lower", "operator": "not_contains", "value": "codestral"},
    ]},
    "MST-003": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "mixtral"},
        {"any": [
            {"fact": "input_tokens", "operator": "less_than", "value": 500},
            {"fact": "input_tokens", "operator": "greater_than", "value": 50_000},
        ]},
    ]},
    "MST-004": {"all": [
        {"fact": "batch_processing", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["batch", "summarization", "extraction"]},
    ]},
    "MST-005": {"all": [
        {"fact": "structured_output", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["extraction", "classification"]},
    ]},
    "MST-006": {"all": [
        {"fact": "metadata.tool_count", "operator": "greater_than", "value": 3},
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
}


# ──────────────────────────────────────────────────────────────────────────
#  Agent rule conditions (AGT-U-* + 10 provider sets)
# ──────────────────────────────────────────────────────────────────────────

_AGENT_CONDITIONS: dict[str, dict[str, Any]] = {
    "AGT-U-001": {"all": [
        {"fact": "max_iterations", "operator": "equals", "value": 0},
    ]},
    "AGT-U-002": {"all": [
        {"fact": "token_budget_per_run", "operator": "equals", "value": 0},
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 0},
    ]},
    "AGT-U-003": {"all": [
        {"fact": "observability_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "AGT-U-004": {"all": [
        {"fact": "guardrails_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "AGT-U-005": {"all": [
        {"fact": "tool_count", "operator": "greater_than", "value": 20},
    ]},
    "AGT-U-006": {"all": [
        {"fact": "tool_timeout_ms", "operator": "equals", "value": 0},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 0},
    ]},
    "AGT-U-007": {"all": [
        {"fact": "memory_type", "operator": "equals", "value": "none"},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "coding", "research", "sales"]},
    ]},
    "AGT-U-008": {"all": [
        {"fact": "planning_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["research", "coding", "data_pipeline", "devops", "workflow_automation"]},
    ]},
    "AGT-U-009": {"all": [
        {"fact": "reflection_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["coding", "research", "decision_support", "security"]},
    ]},
    "AGT-U-010": {"all": [
        {"fact": "parallel_tool_calls", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than_or_equal", "value": 3},
    ]},
    "AGT-U-011": {"all": [
        {"fact": "checkpoint_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than_or_equal", "value": 5},
    ]},
    "AGT-U-012": {"all": [
        {"fact": "fallback_model_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 100},
    ]},
    "AGT-U-013": {"all": [
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "subagent_model", "operator": "is_false_or_missing", "value": True},
    ]},
    "AGT-U-014": {"all": [
        {"fact": "human_in_the_loop", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["devops", "security", "sales", "decision_support"]},
    ]},
    "AGT-U-015": {"all": [
        {"fact": "memory_type", "operator": "in", "value": ["buffer", "none"]},
        {"fact": "memory_compression_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "agent_state_tokens", "operator": "greater_than", "value": 10_000},
    ]},

    # ── Anthropic ────────────────────────────────────────────────────────
    "ANTH-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "ANTH-AGT-002": {"all": [
        {"fact": "extended_thinking", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["research", "coding", "decision_support", "security"]},
    ]},
    "ANTH-AGT-003": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["devops", "workflow_automation", "data_pipeline"]},
        {"fact": "metadata.tools_used", "operator": "not_contains", "value": "computer"},
        {"fact": "provider_lower", "operator": "contains", "value": "anthropic"},
    ]},
    "ANTH-AGT-004": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "opus"},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "subagent_model", "operator": "is_false_or_missing", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "ANTH-AGT-005": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "tool_count", "operator": "greater_than_or_equal", "value": 5},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than_or_equal", "value": 3},
    ]},
    "ANTH-AGT-006": {"all": [
        {"fact": "streaming_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "coding", "research"]},
    ]},
    "ANTH-AGT-007": {"all": [
        {"fact": "audit_logging", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["devops", "sales", "security", "workflow_automation"]},
    ]},

    # ── OpenAI ───────────────────────────────────────────────────────────
    "OAI-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "OAI-AGT-002": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["research", "coding", "data_pipeline"]},
    ]},
    "OAI-AGT-003": {"all": [
        {"fact": "parallel_tool_calls", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than_or_equal", "value": 3},
    ]},
    "OAI-AGT-004": {"all": [
        {"fact": "extended_thinking", "operator": "is_false_or_missing", "value": True},
        {"fact": "model_lower", "operator": "not_contains_any", "value": ["o1", "o3", "o4"]},
        {"fact": "application_type", "operator": "in", "value": ["coding", "research", "decision_support", "security"]},
    ]},
    "OAI-AGT-005": {"all": [
        {"fact": "memory_type", "operator": "in", "value": ["none", "buffer"]},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "coding", "research"]},
    ]},
    "OAI-AGT-006": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "gpt-4o"},
        {"fact": "model_lower", "operator": "not_contains", "value": "mini"},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "OAI-AGT-007": {"all": [
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
    ]},

    # ── Google ───────────────────────────────────────────────────────────
    "GOOG-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "GOOG-AGT-002": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["research", "customer_service", "decision_support"]},
        {"fact": "metadata.tools_used", "operator": "not_contains", "value": "grounding"},
    ]},
    "GOOG-AGT-003": {"all": [
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
    ]},
    "GOOG-AGT-004": {"all": [
        {"fact": "memory_type", "operator": "equals", "value": "vector"},
        {"fact": "agent_state_tokens", "operator": "less_than", "value": 800_000},
        {"fact": "model_lower", "operator": "contains", "value": "flash"},
    ]},
    # NOTE: source is `application_type in (DATA_PIPELINE, RESEARCH,
    # CONTENT_CREATION) and ctx.application_type == AgentAppType.MULTIMODAL
    # is False`. Python chained comparison: `A == B is False` parses as
    # `(A == B) and (B is False)`. `AgentAppType.MULTIMODAL is False` is
    # always False (an enum member is never `is False`), so the whole
    # condition is unconditionally False. Preserved exactly for fidelity.
    "GOOG-AGT-005": {"all": [
        {"fact": "_const_false", "operator": "is_true", "value": True},
    ]},
    "GOOG-AGT-006": {"all": [
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 1000},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "workflow_automation", "data_pipeline"]},
    ]},
    "GOOG-AGT-007": {"all": [
        {"any": [
            {"fact": "model_lower", "operator": "contains", "value": "pro"},
            {"fact": "model_lower", "operator": "contains", "value": "ultra"},
        ]},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},

    # ── Microsoft (Azure AI Foundry / Copilot Studio) ───────────────────
    "MSFT-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    # NOTE: source is `lambda ctx: True` — always suggests evaluating
    # native orchestration (Copilot Studio / Semantic Kernel).
    "MSFT-AGT-002": {"all": [
        {"fact": "_const_true", "operator": "is_true", "value": True},
    ]},
    "MSFT-AGT-003": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["workflow_automation", "decision_support", "customer_service"]},
    ]},
    "MSFT-AGT-004": {"all": [
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["research", "coding", "decision_support"]},
    ]},
    "MSFT-AGT-005": {"all": [
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 5000},
        {"fact": "monthly_budget_usd", "operator": "greater_than", "value": 0},
    ]},
    "MSFT-AGT-006": {"all": [
        {"fact": "observability_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "MSFT-AGT-007": {"all": [
        {"fact": "guardrails_enabled", "operator": "is_false_or_missing", "value": True},
    ]},

    # ── AWS Bedrock Agents ───────────────────────────────────────────────
    "AWS-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    # NOTE: source is `lambda ctx: True` — always suggests evaluating
    # Bedrock Agents managed orchestration.
    "AWS-AGT-002": {"all": [
        {"fact": "_const_true", "operator": "is_true", "value": True},
    ]},
    "AWS-AGT-003": {"all": [
        {"fact": "memory_type", "operator": "equals", "value": "vector"},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "research", "data_pipeline"]},
    ]},
    "AWS-AGT-004": {"all": [
        {"fact": "guardrails_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "AWS-AGT-005": {"all": [
        {"fact": "memory_type", "operator": "equals", "value": "none"},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "sales", "coding"]},
    ]},
    "AWS-AGT-006": {"all": [
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 0},
        {"fact": "metadata.tool_runtime_lower", "operator": "contains", "value": "lambda"},
    ]},
    "AWS-AGT-007": {"all": [
        {"fact": "is_multi_agent", "operator": "equals", "value": False},
        {"fact": "application_type", "operator": "in", "value": ["data_pipeline", "research", "workflow_automation"]},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 6},
    ]},

    # ── Meta (Llama) ─────────────────────────────────────────────────────
    "META-AGT-001": {"all": [
        {"fact": "framework", "operator": "not_in", "value": ["llama_stack"]},
    ]},
    # NOTE: source is `(daily_agent_runs > 1000 and application_type in
    # (CUSTOMER_SERVICE, DATA_PIPELINE, CODING, AgentAppType.CLASSIFICATION))
    # if hasattr(AgentAppType, "CLASSIFICATION") else False`. AgentAppType
    # has no CLASSIFICATION member (only the *token* ApplicationType does),
    # so `hasattr(...)` is False and this lambda is unconditionally False.
    # Preserved exactly for fidelity with rule.condition(ctx).
    "META-AGT-002": {"all": [
        {"fact": "_const_false", "operator": "is_true", "value": True},
    ]},
    "META-AGT-003": {"all": [
        {"any": [
            {"fact": "model_lower", "operator": "contains", "value": "70b"},
            {"fact": "model_lower", "operator": "contains", "value": "405b"},
        ]},
        {"fact": "metadata.deployment", "operator": "equals", "value": "self_hosted"},
    ]},
    "META-AGT-004": {"all": [
        {"fact": "guardrails_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "META-AGT-005": {"all": [
        {"fact": "model_lower", "operator": "contains_any", "value": ["1b", "3b", "8b"]},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "planning_enabled", "operator": "is_true", "value": True},
    ]},
    "META-AGT-006": {"all": [
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 500},
        {"fact": "metadata.deployment", "operator": "equals", "value": "self_hosted"},
        {"fact": "metadata.serving_engine", "operator": "not_equals", "value": "vllm"},
    ]},

    # ── Mistral ──────────────────────────────────────────────────────────
    "MIST-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "MIST-AGT-002": {"all": [
        {"fact": "parallel_tool_calls", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than_or_equal", "value": 3},
    ]},
    "MIST-AGT-003": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "large"},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    # NOTE: source is `lambda ctx: True` — always suggests evaluating
    # Mistral "Le Chat" / Agents API orchestration.
    "MIST-AGT-004": {"all": [
        {"fact": "_const_true", "operator": "is_true", "value": True},
    ]},
    "MIST-AGT-005": {"all": [
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 2000},
        {"fact": "model_lower", "operator": "not_contains", "value": "mixtral"},
        {"fact": "metadata.deployment", "operator": "equals", "value": "self_hosted"},
    ]},
    "MIST-AGT-006": {"all": [
        {"fact": "structured_tool_output", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 0},
    ]},

    # ── Cohere ───────────────────────────────────────────────────────────
    "COH-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "COH-AGT-002": {"all": [
        {"fact": "tool_count", "operator": "greater_than", "value": 10},
        {"fact": "metadata.tools_used", "operator": "not_contains", "value": "rerank"},
    ]},
    "COH-AGT-003": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["research", "customer_service", "decision_support"]},
        {"fact": "memory_type", "operator": "not_equals", "value": "vector"},
    ]},
    "COH-AGT-004": {"all": [
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 2},
        {"fact": "application_type", "operator": "in", "value": ["research", "customer_service", "data_pipeline"]},
    ]},
    "COH-AGT-005": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "command-r"},
        {"fact": "model_lower", "operator": "not_contains", "value": "plus"},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 3},
    ]},
    "COH-AGT-006": {"all": [
        {"fact": "memory_type", "operator": "equals", "value": "vector"},
        {"fact": "metadata.embedding_model", "operator": "not_contains", "value": "embed"},
    ]},

    # ── xAI (Grok) ───────────────────────────────────────────────────────
    "XAI-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "XAI-AGT-002": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["research", "sales", "decision_support", "content_creation"]},
    ]},
    "XAI-AGT-003": {"all": [
        {"fact": "application_type", "operator": "in", "value": ["research", "decision_support", "customer_service"]},
    ]},
    "XAI-AGT-004": {"all": [
        {"fact": "model_lower", "operator": "not_contains", "value": "mini"},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "XAI-AGT-005": {"all": [
        {"fact": "application_type", "operator": "equals", "value": "research"},
    ]},
    "XAI-AGT-006": {"all": [
        {"fact": "structured_tool_output", "operator": "is_false_or_missing", "value": True},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 0},
    ]},

    # ── Groq ─────────────────────────────────────────────────────────────
    "GROQ-AGT-001": {"all": [
        {"fact": "prompt_caching_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "GROQ-AGT-002": {"all": [
        {"fact": "metadata.latency_sensitive", "operator": "equals", "value": False},
        {"fact": "application_type", "operator": "in", "value": ["data_pipeline", "content_creation"]},
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 1000},
    ]},
    "GROQ-AGT-003": {"all": [
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 5000},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 3},
    ]},
    "GROQ-AGT-004": {"all": [
        {"fact": "model_lower", "operator": "contains", "value": "70b"},
        {"fact": "is_multi_agent", "operator": "is_true", "value": True},
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
    ]},
    "GROQ-AGT-005": {"all": [
        {"fact": "model_routing_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "daily_agent_runs", "operator": "greater_than", "value": 500},
        {"fact": "avg_tool_calls_per_run", "operator": "greater_than", "value": 5},
    ]},
    "GROQ-AGT-006": {"all": [
        {"fact": "streaming_enabled", "operator": "is_false_or_missing", "value": True},
        {"fact": "application_type", "operator": "in", "value": ["customer_service", "coding", "research"]},
    ]},
}


# ──────────────────────────────────────────────────────────────────────────
#  Combined lookup
# ──────────────────────────────────────────────────────────────────────────

CONDITION_TRANSLATIONS: dict[str, dict[str, Any]] = {**_TOKEN_CONDITIONS, **_AGENT_CONDITIONS}

#: Rule ids whose source `condition` lambda is unconditionally False due to
#: a bug in the original lambda (see notes above). Used by the generator to
#: annotate `translation_report.md`.
ALWAYS_FALSE_RULE_IDS: frozenset[str] = frozenset({"GOOG-AGT-005", "META-AGT-002"})

#: Rule ids whose source `condition` lambda is unconditionally True
#: (`lambda ctx: True` — "always suggest evaluating native orchestration").
ALWAYS_TRUE_RULE_IDS: frozenset[str] = frozenset({"MSFT-AGT-002", "AWS-AGT-002", "MIST-AGT-004"})


def expected_condition_count() -> tuple[int, int]:
    """Return (token_count, agent_count) of unique translated conditions."""
    return len(_TOKEN_CONDITIONS), len(_AGENT_CONDITIONS)
