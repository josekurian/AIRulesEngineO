"""Self-test & performance benchmarking for the RulesEngine.

This module provides:

  * ``TOKEN_SCENARIOS`` / ``AGENT_SCENARIOS`` — a curated set of realistic,
    named evaluation contexts (a deliberately *unoptimized* configuration
    for several common application archetypes, plus a fully *optimized*
    baseline) chosen to exercise as many rule conditions as possible
    across all 9 token-optimization rule sets and all 10 agent-tuning
    rule sets.

  * ``self_test_ruleset`` — runs a single rule set against every scenario,
    records which rules fire ("coverage"), and benchmarks evaluation
    throughput (rules evaluated per second).

  * ``run_token_self_test`` / ``run_agent_self_test`` / ``run_full_self_test``
    — convenience wrappers that aggregate results across every registered
    rule set, producing a top-level summary.

These are used by the ``/api/test/rules*`` and ``/api/agent/test/rules*``
FastAPI endpoints (see ``api/main.py``) and by ``tests/test_selftest.py``.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any

from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType
from rules_engine.rulesets.agent import (
    AgentTuningRuleSetRegistry, AgentTuningContext,
    AgentAppType, AgentType, MemoryType, AgentFramework,
)
from rules_engine.rulesets.enterprise import EnterpriseAutomationRuleSetRegistry, EnterpriseAutomationContext
from rules_engine.rulesets.workforce import WorkforceSkillRuleSetRegistry, WorkforceSkillContext
from rules_engine.rulesets.workforce.data import SKILL_LABELS, WORKFORCE_SKILL_RULES


# ══════════════════════════════════════════════════════════════════════════════
#  SCENARIO CONTEXTS
# ══════════════════════════════════════════════════════════════════════════════
#
# Each scenario is a named, fully-populated context. They are deliberately
# varied across application types, providers, model name strings, and
# metadata flags so that — collectively — they trigger the great majority
# of rule conditions across every provider rule set. Rules that never fire
# against any scenario are reported as "uncovered" so they can be reviewed
# (this is informational, not necessarily a defect — some rules require
# very narrow provider/model combinations).

TOKEN_SCENARIOS: dict[str, TokenUsageContext] = {
    # High-volume chatbot with no optimizations applied at all.
    "unoptimized_chatbot": TokenUsageContext(
        provider="anthropic", model="claude-haiku-4-6",
        input_tokens=8_000, output_tokens=1_500, system_prompt_tokens=2_000,
        conversation_turns=15, context_window_size=200_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=True,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=50_000, monthly_budget_usd=0.0,
        retry_rate=0.15, error_rate=0.08, fine_tuning_available=False,
        metadata={},
    ),
    # Long-context request on a small/cheap model (Anthropic Haiku >160k tokens).
    "long_context_small_model": TokenUsageContext(
        provider="anthropic", model="claude-haiku-4-6",
        input_tokens=180_000, output_tokens=2_000, system_prompt_tokens=1_500,
        conversation_turns=1, context_window_size=200_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=True, full_document_in_context=False,
        max_tokens_set=True, max_tokens_value=4096, structured_output=False,
        streaming=True, model_routing_enabled=False,
        application_type=ApplicationType.RAG,
        daily_requests=1_000, monthly_budget_usd=500.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Structured-extraction pipeline that should use batch + structured output but doesn't.
    "extraction_pipeline_unoptimized": TokenUsageContext(
        provider="openai", model="gpt-4o-2024-08-06",
        input_tokens=5_000, output_tokens=400, system_prompt_tokens=800,
        conversation_turns=0, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=True, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.EXTRACTION,
        daily_requests=8_000, monthly_budget_usd=0.0,
        retry_rate=0.02, error_rate=0.01, fine_tuning_available=True,
        metadata={"tool_count": 5, "openai_sdk_compat": False},
    ),
    # RAG pipeline that pastes the whole document in addition to retrieval.
    "rag_full_document": TokenUsageContext(
        provider="cohere", model="command-r-plus-08-2024",
        input_tokens=10_000, output_tokens=600, system_prompt_tokens=1_200,
        conversation_turns=3, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=True, full_document_in_context=True,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.RAG,
        daily_requests=2_000, monthly_budget_usd=0.0,
        retry_rate=0.03, error_rate=0.02, fine_tuning_available=False,
        metadata={"connectors_enabled": False, "rerank_enabled": False, "embeddings_cached": False},
    ),
    # Massive long-document summarization on a huge-context model with low volume + budget set.
    "summarization_long_context": TokenUsageContext(
        provider="google", model="gemini-1.5-pro",
        input_tokens=900_000, output_tokens=4_000, system_prompt_tokens=600,
        conversation_turns=0, context_window_size=2_000_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=True, max_tokens_value=8192, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.SUMMARIZATION,
        daily_requests=300, monthly_budget_usd=200.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # High-volume embedding generation with no caching of embeddings.
    "embedding_high_volume": TokenUsageContext(
        provider="openai", model="text-embedding-3-large",
        input_tokens=1_000, output_tokens=0, system_prompt_tokens=0,
        conversation_turns=0, context_window_size=8_191,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=True, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.EMBEDDING,
        daily_requests=200_000, monthly_budget_usd=0.0,
        retry_rate=0.0, error_rate=0.0, fine_tuning_available=False,
        metadata={"embeddings_cached": False},
    ),
    # Self-hosted, unquantized open-weight model used for batch/extraction processing.
    "self_hosted_batch_llama": TokenUsageContext(
        provider="meta", model="llama-3.1-70b-instruct",
        input_tokens=4_000, output_tokens=1_000, system_prompt_tokens=500,
        conversation_turns=0, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.EXTRACTION,
        daily_requests=2_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={"self_hosted": True, "quantized": False, "speculative_decoding": False},
    ),
    # Small self-hosted Llama chatbot at low daily volume, no speculative decoding.
    "meta_self_hosted_chatbot_low_volume": TokenUsageContext(
        provider="meta", model="llama-3.1-8b-instruct",
        input_tokens=1_500, output_tokens=400, system_prompt_tokens=300,
        conversation_turns=2, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=500, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={"self_hosted": True, "quantized": False, "speculative_decoding": False},
    ),
    # xAI Grok agent app with live search + extended thinking, near context limit.
    "grok_live_search_agent": TokenUsageContext(
        provider="xai", model="grok-3-mini",
        input_tokens=110_000, output_tokens=2_000, system_prompt_tokens=1_000,
        conversation_turns=2, context_window_size=131_072,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=True, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=True, model_routing_enabled=False,
        application_type=ApplicationType.AGENT,
        daily_requests=1_500, monthly_budget_usd=0.0,
        retry_rate=0.02, error_rate=0.02, fine_tuning_available=False,
        metadata={"live_search_enabled": True, "openai_sdk_compat": False},
    ),
    # High-volume Azure OpenAI deployment, no PTU, private endpoint, high error rate.
    "azure_high_volume_no_ptu": TokenUsageContext(
        provider="microsoft", model="gpt-4o",
        input_tokens=6_000, output_tokens=800, system_prompt_tokens=1_000,
        conversation_turns=4, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=20_000, monthly_budget_usd=1_000.0,
        retry_rate=0.05, error_rate=0.10, fine_tuning_available=False,
        metadata={
            "ptu_enabled": False, "invocation_logging_enabled": False,
            "cross_region_inference": False, "provisioned_throughput": False,
            "private_endpoint": True,
        },
    ),
    # Mistral code-generation workload using "codestral" naming.
    "mistral_codestral_codegen": TokenUsageContext(
        provider="mistral", model="codestral-2501",
        input_tokens=600, output_tokens=300, system_prompt_tokens=400,
        conversation_turns=0, context_window_size=32_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CODE_GENERATION,
        daily_requests=4_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={"tool_count": 3},
    ),
    # Mistral Large used for code generation (Codestral would be a better fit).
    "mistral_large_general": TokenUsageContext(
        provider="mistral", model="mistral-large-latest",
        input_tokens=3_000, output_tokens=700, system_prompt_tokens=600,
        conversation_turns=2, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CODE_GENERATION,
        daily_requests=6_000, monthly_budget_usd=0.0,
        retry_rate=0.02, error_rate=0.02, fine_tuning_available=False,
        metadata={},
    ),
    # Mixtral with a tiny prompt — context window utilization far below optimal.
    "mistral_mixtral_small_input": TokenUsageContext(
        provider="mistral", model="mixtral-8x22b-instruct",
        input_tokens=300, output_tokens=100, system_prompt_tokens=100,
        conversation_turns=0, context_window_size=64_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CUSTOM,
        daily_requests=1_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Prompt caching enabled but with a poor cache hit rate.
    "anthropic_caching_low_hit_rate": TokenUsageContext(
        provider="anthropic", model="claude-sonnet-4-6",
        input_tokens=4_000, output_tokens=600, system_prompt_tokens=1_500,
        conversation_turns=5, context_window_size=200_000,
        prompt_caching_enabled=True, cache_hit_rate=0.30, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=True, max_tokens_value=2048, structured_output=False,
        streaming=True, model_routing_enabled=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=3_000, monthly_budget_usd=1_000.0,
        retry_rate=0.02, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Claude Opus 4.7 used for a simple classification task (cheaper model would suffice).
    "anthropic_opus_47_classification": TokenUsageContext(
        provider="anthropic", model="claude-opus-4.7",
        input_tokens=1_500, output_tokens=200, system_prompt_tokens=300,
        conversation_turns=0, context_window_size=200_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CLASSIFICATION,
        daily_requests=4_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Output token count far exceeds input (e.g. expansion/generation task).
    "openai_high_output_ratio": TokenUsageContext(
        provider="openai", model="gpt-4o-mini",
        input_tokens=600, output_tokens=600, system_prompt_tokens=200,
        conversation_turns=1, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=2_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # GPT-5.5 Pro used for a simple classification task.
    "openai_gpt5_classification": TokenUsageContext(
        provider="openai", model="gpt-5.5-pro",
        input_tokens=1_200, output_tokens=150, system_prompt_tokens=250,
        conversation_turns=0, context_window_size=256_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CLASSIFICATION,
        daily_requests=3_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # OpenAI batch-processing workload not using the cheaper Batch/Flex API tier.
    "openai_batch_no_flex": TokenUsageContext(
        provider="openai", model="gpt-4o-2024-08-06",
        input_tokens=2_000, output_tokens=500, system_prompt_tokens=200,
        conversation_turns=0, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.BATCH_PROCESSING,
        daily_requests=10_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Mistral Large used for a simple classification task (Mistral Small would suffice).
    "mistral_large_classification": TokenUsageContext(
        provider="mistral", model="mistral-large-latest",
        input_tokens=1_000, output_tokens=150, system_prompt_tokens=200,
        conversation_turns=0, context_window_size=128_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CLASSIFICATION,
        daily_requests=2_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # o3 reasoning model used for a non-reasoning summarization task.
    "openai_o3_summarization": TokenUsageContext(
        provider="openai", model="o3",
        input_tokens=5_000, output_tokens=600, system_prompt_tokens=300,
        conversation_turns=0, context_window_size=200_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.SUMMARIZATION,
        daily_requests=1_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Bedrock Claude Opus + Guardrails for a simple extraction task at high volume.
    "aws_bedrock_opus_guardrails_extraction": TokenUsageContext(
        provider="aws", model="anthropic.claude-3-opus-20240229-v1:0",
        input_tokens=4_000, output_tokens=300, system_prompt_tokens=500,
        conversation_turns=0, context_window_size=200_000,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.EXTRACTION,
        daily_requests=5_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={"guardrails_enabled": True},
    ),
    # Grok-3-mini extraction task with live search + extended thinking enabled.
    "xai_grok3mini_extraction_search": TokenUsageContext(
        provider="xai", model="grok-3-mini",
        input_tokens=3_000, output_tokens=400, system_prompt_tokens=500,
        conversation_turns=0, context_window_size=131_072,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=True, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.EXTRACTION,
        daily_requests=1_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={"live_search_enabled": True, "openai_sdk_compat": False},
    ),
    # Grok-3 (full size) used for a simple classification task.
    "xai_grok3_classification": TokenUsageContext(
        provider="xai", model="grok-3",
        input_tokens=1_000, output_tokens=150, system_prompt_tokens=300,
        conversation_turns=0, context_window_size=131_072,
        prompt_caching_enabled=False, cache_hit_rate=0.0, batch_processing=False,
        extended_thinking=False, rag_enabled=False, full_document_in_context=False,
        max_tokens_set=False, max_tokens_value=0, structured_output=False,
        streaming=False, model_routing_enabled=False,
        application_type=ApplicationType.CLASSIFICATION,
        daily_requests=2_000, monthly_budget_usd=0.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={},
    ),
    # Fully-optimized "best practice" baseline — should trigger the fewest rules.
    "optimized": TokenUsageContext(
        provider="anthropic", model="claude-sonnet-4-6",
        input_tokens=2_000, output_tokens=500, system_prompt_tokens=400,
        conversation_turns=2, context_window_size=200_000,
        prompt_caching_enabled=True, cache_hit_rate=0.9, batch_processing=True,
        extended_thinking=False, rag_enabled=True, full_document_in_context=False,
        max_tokens_set=True, max_tokens_value=1024, structured_output=True,
        streaming=True, model_routing_enabled=True,
        application_type=ApplicationType.CUSTOM,
        daily_requests=500, monthly_budget_usd=5_000.0,
        retry_rate=0.01, error_rate=0.01, fine_tuning_available=False,
        metadata={
            "ptu_enabled": True, "invocation_logging_enabled": True,
            "cross_region_inference": True, "provisioned_throughput": True,
            "openai_sdk_compat": True, "connectors_enabled": True,
            "embeddings_cached": True, "rerank_enabled": True,
            "quantized": True, "self_hosted": False,
            "speculative_decoding": True, "guardrails_enabled": True,
            "private_endpoint": True, "live_search_enabled": False,
            "tool_count": 3,
        },
    ),
}


AGENT_SCENARIOS: dict[str, AgentTuningContext] = {
    # Single agent with essentially nothing configured — should max out
    # the universal "agent-base" critical/warning rules.
    "unmanaged_single_agent": AgentTuningContext(
        provider="anthropic", model="claude-haiku-4-6",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.CUSTOMER_SERVICE,
        tool_count=25, avg_tool_calls_per_run=6.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=0,
        retry_on_tool_failure=False, max_iterations=0,
        memory_type=MemoryType.NONE, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=15_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=0, avg_input_tokens_per_run=4_000,
        avg_output_tokens_per_run=800, avg_tool_response_tokens=300,
        daily_agent_runs=500, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # Multi-agent Anthropic research crew with no planning/reflection/routing.
    "research_multi_agent_anthropic": AgentTuningContext(
        provider="anthropic", model="claude-opus-4-7",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.RESEARCH,
        tool_count=8, avg_tool_calls_per_run=4.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=8_000,
        retry_on_tool_failure=True, max_iterations=20,
        memory_type=MemoryType.VECTOR, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=900_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=True,
        token_budget_per_run=200_000, avg_input_tokens_per_run=20_000,
        avg_output_tokens_per_run=4_000, avg_tool_response_tokens=1_000,
        daily_agent_runs=300, monthly_budget_usd=2_000.0,
        orchestrator_model="claude-opus-4-7", subagent_model="",
        guardrails_enabled=True, human_in_the_loop=False,
        observability_enabled=True, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=True,
        fallback_model_enabled=True, context_compression_enabled=False,
        metadata={},
    ),
    # Hierarchical OpenAI coding agent at scale, no parallel tools / routing.
    "coding_agent_openai_scale": AgentTuningContext(
        provider="openai", model="gpt-4o",
        framework=AgentFramework.OPENAI_ASSISTANTS, agent_type=AgentType.HIERARCHICAL,
        application_type=AgentAppType.CODING,
        tool_count=10, avg_tool_calls_per_run=4.0,
        parallel_tool_calls=False, dynamic_tool_selection=True,
        structured_tool_output=False, tool_timeout_ms=10_000,
        retry_on_tool_failure=True, max_iterations=15,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=12_000,
        planning_enabled=True, reflection_enabled=False,
        goal_decomposition=True, extended_thinking=False,
        token_budget_per_run=100_000, avg_input_tokens_per_run=8_000,
        avg_output_tokens_per_run=1_500, avg_tool_response_tokens=500,
        daily_agent_runs=2_000, monthly_budget_usd=3_000.0,
        orchestrator_model="gpt-4o", subagent_model="",
        guardrails_enabled=True, human_in_the_loop=False,
        observability_enabled=True, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # Self-hosted Llama DevOps agent — no human-in-the-loop, no planning,
    # high-throughput self-hosted serving NOT using vLLM.
    "devops_self_hosted_llama": AgentTuningContext(
        provider="meta", model="llama-3.1-70b-instruct",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.DEVOPS,
        tool_count=12, avg_tool_calls_per_run=5.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=False, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=20_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=50_000, avg_input_tokens_per_run=5_000,
        avg_output_tokens_per_run=1_000, avg_tool_response_tokens=400,
        daily_agent_runs=3_000, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=True, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"deployment": "self_hosted", "serving_engine": "triton"},
    ),
    # Small Llama (8B) used as planner/orchestrator in a multi-agent system.
    "meta_small_model_multi_agent_planning": AgentTuningContext(
        provider="meta", model="llama-3.1-8b-instruct",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.WORKFLOW_AUTOMATION,
        tool_count=6, avg_tool_calls_per_run=3.0,
        parallel_tool_calls=True, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=True, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=4_000,
        planning_enabled=True, reflection_enabled=False,
        goal_decomposition=True, extended_thinking=False,
        token_budget_per_run=20_000, avg_input_tokens_per_run=2_000,
        avg_output_tokens_per_run=400, avg_tool_response_tokens=200,
        daily_agent_runs=400, monthly_budget_usd=0.0,
        orchestrator_model="llama-3.1-8b-instruct", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=True, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # xAI Grok multi-agent research, no model routing / structured tool output.
    "xai_research_multi_agent": AgentTuningContext(
        provider="xai", model="grok-3",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.RESEARCH,
        tool_count=6, avg_tool_calls_per_run=2.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=8_000,
        retry_on_tool_failure=False, max_iterations=12,
        memory_type=MemoryType.SUMMARY, memory_compression_enabled=True,
        checkpoint_enabled=False, agent_state_tokens=8_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=True,
        token_budget_per_run=100_000, avg_input_tokens_per_run=10_000,
        avg_output_tokens_per_run=2_000, avg_tool_response_tokens=400,
        daily_agent_runs=400, monthly_budget_usd=0.0,
        orchestrator_model="grok-3", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"live_search_enabled": True},
    ),
    # Google multi-agent data pipeline with vector memory, no routing.
    "google_multi_agent_data_pipeline": AgentTuningContext(
        provider="google", model="gemini-2.5-pro",
        framework=AgentFramework.VERTEX_AGENTS, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.DATA_PIPELINE,
        tool_count=15, avg_tool_calls_per_run=4.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=True, tool_timeout_ms=10_000,
        retry_on_tool_failure=True, max_iterations=20,
        memory_type=MemoryType.VECTOR, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=500_000,
        planning_enabled=True, reflection_enabled=False,
        goal_decomposition=True, extended_thinking=False,
        token_budget_per_run=300_000, avg_input_tokens_per_run=30_000,
        avg_output_tokens_per_run=5_000, avg_tool_response_tokens=1_000,
        daily_agent_runs=2_000, monthly_budget_usd=4_000.0,
        orchestrator_model="gemini-2.5-pro", subagent_model="",
        guardrails_enabled=True, human_in_the_loop=False,
        observability_enabled=True, audit_logging=True,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"tools_used": ""},
    ),
    # Groq latency-sensitive single agent for customer service.
    "groq_latency_sensitive_customer_service": AgentTuningContext(
        provider="groq", model="llama-3.1-70b-versatile",
        framework=AgentFramework.LANGCHAIN, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.CUSTOMER_SERVICE,
        tool_count=6, avg_tool_calls_per_run=4.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=3_000,
        retry_on_tool_failure=True, max_iterations=8,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=5_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=20_000, avg_input_tokens_per_run=2_000,
        avg_output_tokens_per_run=400, avg_tool_response_tokens=200,
        daily_agent_runs=1_000, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=True,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"latency_sensitive": True},
    ),
    # Cohere Command R (not Plus) content-creation agent doing heavy tool use.
    "cohere_command_r_content": AgentTuningContext(
        provider="cohere", model="command-r-08-2024",
        framework=AgentFramework.LANGCHAIN, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.CONTENT_CREATION,
        tool_count=4, avg_tool_calls_per_run=4.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=False, max_iterations=10,
        memory_type=MemoryType.NONE, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=2_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=10_000, avg_input_tokens_per_run=1_500,
        avg_output_tokens_per_run=600, avg_tool_response_tokens=100,
        daily_agent_runs=200, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # AWS Bedrock single-agent research pipeline — Lambda tool execution,
    # high tool-call volume but no multi-agent collaboration.
    "aws_bedrock_research_lambda": AgentTuningContext(
        provider="aws", model="anthropic.claude-3-haiku-20240307-v1:0",
        framework=AgentFramework.BEDROCK_AGENTS, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.RESEARCH,
        tool_count=10, avg_tool_calls_per_run=8.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=True, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=8_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=40_000, avg_input_tokens_per_run=4_000,
        avg_output_tokens_per_run=800, avg_tool_response_tokens=300,
        daily_agent_runs=1_500, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"tool_runtime": "lambda"},
    ),
    # Anthropic agent doing workflow automation without the Computer Use API.
    "anthropic_workflow_automation_no_computer_use": AgentTuningContext(
        provider="anthropic", model="claude-sonnet-4-6",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.WORKFLOW_AUTOMATION,
        tool_count=6, avg_tool_calls_per_run=3.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=8_000,
        retry_on_tool_failure=True, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=4_000,
        planning_enabled=True, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=30_000, avg_input_tokens_per_run=3_000,
        avg_output_tokens_per_run=500, avg_tool_response_tokens=200,
        daily_agent_runs=300, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=True, human_in_the_loop=False,
        observability_enabled=True, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"tools_used": "search,browser"},
    ),
    # Google Gemini Flash agent with vector memory well under the 1M context window.
    "google_flash_vector_memory": AgentTuningContext(
        provider="google", model="gemini-2.0-flash",
        framework=AgentFramework.VERTEX_AGENTS, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.RESEARCH,
        tool_count=5, avg_tool_calls_per_run=2.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=False, max_iterations=10,
        memory_type=MemoryType.VECTOR, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=200_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=50_000, avg_input_tokens_per_run=5_000,
        avg_output_tokens_per_run=1_000, avg_tool_response_tokens=300,
        daily_agent_runs=500, monthly_budget_usd=0.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # High-volume Microsoft/Azure workflow-automation agent with a budget set, no PTU.
    "microsoft_high_volume_workflow": AgentTuningContext(
        provider="microsoft", model="gpt-4o",
        framework=AgentFramework.SEMANTIC_KERNEL, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.WORKFLOW_AUTOMATION,
        tool_count=8, avg_tool_calls_per_run=3.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=8_000,
        retry_on_tool_failure=True, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=8_000,
        planning_enabled=True, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=50_000, avg_input_tokens_per_run=5_000,
        avg_output_tokens_per_run=1_000, avg_tool_response_tokens=300,
        daily_agent_runs=8_000, monthly_budget_usd=5_000.0,
        orchestrator_model="", subagent_model="",
        guardrails_enabled=True, human_in_the_loop=False,
        observability_enabled=True, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"deployment": "azure"},
    ),
    # Mistral Large used across every step of a multi-agent system without routing.
    "mistral_large_multi_agent_no_routing": AgentTuningContext(
        provider="mistral", model="mistral-large-latest",
        framework=AgentFramework.CUSTOM, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.CONTENT_CREATION,
        tool_count=6, avg_tool_calls_per_run=3.0,
        parallel_tool_calls=True, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=8_000,
        retry_on_tool_failure=True, max_iterations=10,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=False, agent_state_tokens=4_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=50_000, avg_input_tokens_per_run=5_000,
        avg_output_tokens_per_run=1_000, avg_tool_response_tokens=300,
        daily_agent_runs=300, monthly_budget_usd=0.0,
        orchestrator_model="mistral-large-latest", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={},
    ),
    # Groq high-throughput multi-agent batch pipeline using a 70B model with no routing.
    "groq_high_throughput_multi_agent": AgentTuningContext(
        provider="groq", model="llama-3.1-70b-versatile",
        framework=AgentFramework.LANGCHAIN, agent_type=AgentType.MULTI_AGENT,
        application_type=AgentAppType.DATA_PIPELINE,
        tool_count=8, avg_tool_calls_per_run=6.0,
        parallel_tool_calls=False, dynamic_tool_selection=False,
        structured_tool_output=False, tool_timeout_ms=5_000,
        retry_on_tool_failure=True, max_iterations=15,
        memory_type=MemoryType.BUFFER, memory_compression_enabled=False,
        checkpoint_enabled=True, agent_state_tokens=8_000,
        planning_enabled=False, reflection_enabled=False,
        goal_decomposition=False, extended_thinking=False,
        token_budget_per_run=80_000, avg_input_tokens_per_run=6_000,
        avg_output_tokens_per_run=1_200, avg_tool_response_tokens=300,
        daily_agent_runs=6_000, monthly_budget_usd=0.0,
        orchestrator_model="llama-3.1-70b-versatile", subagent_model="",
        guardrails_enabled=False, human_in_the_loop=False,
        observability_enabled=False, audit_logging=False,
        prompt_caching_enabled=False, cache_hit_rate=0.0,
        model_routing_enabled=False, streaming_enabled=False,
        fallback_model_enabled=False, context_compression_enabled=False,
        metadata={"latency_sensitive": False},
    ),
    # Fully-optimized "best practice" agent baseline — should trigger the fewest rules.
    "optimized_agent": AgentTuningContext(
        provider="anthropic", model="claude-haiku-4-6",
        framework=AgentFramework.LLAMA_STACK, agent_type=AgentType.SINGLE,
        application_type=AgentAppType.CUSTOM,
        tool_count=8, avg_tool_calls_per_run=2.0,
        parallel_tool_calls=True, dynamic_tool_selection=True,
        structured_tool_output=True, tool_timeout_ms=10_000,
        retry_on_tool_failure=True, max_iterations=15,
        memory_type=MemoryType.HYBRID, memory_compression_enabled=True,
        checkpoint_enabled=True, agent_state_tokens=5_000,
        planning_enabled=True, reflection_enabled=True,
        goal_decomposition=True, extended_thinking=True,
        token_budget_per_run=50_000, avg_input_tokens_per_run=3_000,
        avg_output_tokens_per_run=600, avg_tool_response_tokens=200,
        daily_agent_runs=50, monthly_budget_usd=1_000.0,
        orchestrator_model="claude-sonnet-4-6", subagent_model="claude-haiku-4-6",
        guardrails_enabled=True, human_in_the_loop=True,
        observability_enabled=True, audit_logging=True,
        prompt_caching_enabled=True, cache_hit_rate=0.9,
        model_routing_enabled=True, streaming_enabled=True,
        fallback_model_enabled=True, context_compression_enabled=True,
        metadata={
            "tool_runtime": "local", "deployment": "managed",
            "latency_sensitive": False, "tools_used": "grounding,computer,rerank",
        },
    ),
}


ENTERPRISE_SCENARIOS: dict[str, EnterpriseAutomationContext] = {
    # Automation gate off — no EAUTO rule should fire.
    "automation_disabled": EnterpriseAutomationContext(
        automation_enabled=False,
        triggered_rules=set(),
    ),
    # Automation on, but every per-rule condition flag is clear — no rule fires.
    "automation_enabled_no_findings": EnterpriseAutomationContext(
        automation_enabled=True,
        triggered_rules=set(),
    ),
    # Automation on and every per-rule condition flag set — exercises all
    # 100 EAUTO-001..100 rules for full coverage.
    "automation_enabled_all_findings": EnterpriseAutomationContext(
        automation_enabled=True,
        triggered_rules={f"rule_{i:03d}" for i in range(1, 101)},
    ),
}


def _wrk_role_slug(role: str) -> str:
    return role.lower().replace(" ", "_")


#: All 16 unique AI roles referenced by WRK-001..100.
WORKFORCE_ROLES: list[str] = sorted({entry["role"] for entry in WORKFORCE_SKILL_RULES})

WORKFORCE_SCENARIOS: dict[str, WorkforceSkillContext] = {
    # One scenario per role with an empty skills matrix (every skill scores
    # 0, which is below every threshold of 2 or 3) — fires every WRK rule
    # whose ``employee.role`` matches that role, giving full coverage across
    # the 16 roles / 100 rules.
    f"skill_gap_{_wrk_role_slug(role)}": WorkforceSkillContext(role=role, skills={})
    for role in WORKFORCE_ROLES
}

# Fully-skilled employee (every skill at the max competency score) — should
# trigger no WRK rule regardless of role.
WORKFORCE_SCENARIOS["fully_skilled_ml_engineer"] = WorkforceSkillContext(
    role="ML Engineer",
    skills={key: 3 for key in SKILL_LABELS},
)

# Role not present in the skills matrix — should trigger no WRK rule.
WORKFORCE_SCENARIOS["unrecognized_role"] = WorkforceSkillContext(
    role="Intern",
    skills={},
)


# ══════════════════════════════════════════════════════════════════════════════
#  RESULT DATACLASSES
# ══════════════════════════════════════════════════════════════════════════════

@dataclass
class RuleCheck:
    """Coverage record for a single rule within a rule set."""

    rule_id: str
    name: str
    severity: str
    category: str
    enabled: bool
    fired_in: list[str] = field(default_factory=list)

    @property
    def covered(self) -> bool:
        return len(self.fired_in) > 0


@dataclass
class RuleSetSelfTestReport:
    """Coverage + performance report for one rule set."""

    ruleset_id: str
    ruleset_name: str
    provider: str
    total_rules: int
    enabled_rules: int
    covered_rules: int
    coverage_pct: float
    uncovered_rule_ids: list[str]
    scenarios_used: list[str]
    iterations: int
    total_evaluations: int
    eval_time_ms_total: float
    eval_time_ms_avg: float
    evaluations_per_second: float
    rules_per_second: float
    rule_checks: list[RuleCheck] = field(default_factory=list)


@dataclass
class SelfTestSummary:
    """Aggregated summary across one or more rule sets."""

    domain: str  # "token" | "agent" | "all"
    total_rulesets: int
    total_rules: int
    total_enabled_rules: int
    total_covered_rules: int
    overall_coverage_pct: float
    iterations: int
    total_evaluations: int
    total_eval_time_ms: float
    overall_evaluations_per_second: float
    overall_rules_per_second: float
    rulesets: list[RuleSetSelfTestReport] = field(default_factory=list)


# ══════════════════════════════════════════════════════════════════════════════
#  CORE LOGIC
# ══════════════════════════════════════════════════════════════════════════════

def _coverage_for_ruleset(rs: BaseRuleSet, scenarios: dict[str, Any]) -> dict[str, RuleCheck]:
    checks: dict[str, RuleCheck] = {
        r.id: RuleCheck(
            rule_id=r.id, name=r.name, severity=r.severity.value,
            category=r.category, enabled=r.enabled,
        )
        for r in rs.rules
    }
    for scenario_name, ctx in scenarios.items():
        result = rs.evaluate(ctx)
        for v in result.violations:
            if v.rule_id in checks:
                checks[v.rule_id].fired_in.append(scenario_name)
    return checks


def _benchmark_ruleset(rs: BaseRuleSet, scenarios: dict[str, Any], iterations: int) -> tuple[float, int]:
    """Run ``ruleset.evaluate()`` over every scenario, ``iterations`` times.

    Returns ``(elapsed_ms, total_evaluations)``.
    """
    ctxs = list(scenarios.values())
    start = time.perf_counter()
    count = 0
    for _ in range(max(1, iterations)):
        for ctx in ctxs:
            rs.evaluate(ctx)
            count += 1
    elapsed_ms = (time.perf_counter() - start) * 1000.0
    return elapsed_ms, count


def self_test_ruleset(
    ruleset_id: str,
    registry: Any,
    scenarios: dict[str, Any],
    iterations: int = 50,
    include_rule_detail: bool = True,
) -> RuleSetSelfTestReport:
    """Run the full self-test (coverage + benchmark) for one rule set.

    Args:
        ruleset_id: e.g. "token-anthropic" or "agent-openai".
        registry: ``TokenRuleSetRegistry`` or ``AgentTuningRuleSetRegistry``.
        scenarios: dict of named contexts (``TOKEN_SCENARIOS`` or ``AGENT_SCENARIOS``).
        iterations: how many times to repeat the full scenario sweep for timing.
        include_rule_detail: include the per-rule coverage breakdown in the report.
    """
    rs = registry.get(ruleset_id)

    checks = _coverage_for_ruleset(rs, scenarios)
    total_rules = len(checks)
    enabled_rules = sum(1 for c in checks.values() if c.enabled)
    covered_rules = sum(1 for c in checks.values() if c.covered)
    coverage_pct = round((covered_rules / total_rules) * 100, 1) if total_rules else 100.0
    uncovered = sorted(c.rule_id for c in checks.values() if not c.covered)

    elapsed_ms, total_evals = _benchmark_ruleset(rs, scenarios, iterations)
    avg_ms = (elapsed_ms / total_evals) if total_evals else 0.0
    evals_per_sec = (total_evals / (elapsed_ms / 1000.0)) if elapsed_ms > 0 else 0.0
    rules_per_sec = evals_per_sec * total_rules

    return RuleSetSelfTestReport(
        ruleset_id=rs.ruleset_id,
        ruleset_name=rs.ruleset_name,
        provider=rs.provider,
        total_rules=total_rules,
        enabled_rules=enabled_rules,
        covered_rules=covered_rules,
        coverage_pct=coverage_pct,
        uncovered_rule_ids=uncovered,
        scenarios_used=list(scenarios.keys()),
        iterations=max(1, iterations),
        total_evaluations=total_evals,
        eval_time_ms_total=round(elapsed_ms, 3),
        eval_time_ms_avg=round(avg_ms, 6),
        evaluations_per_second=round(evals_per_sec, 1),
        rules_per_second=round(rules_per_sec, 1),
        rule_checks=sorted(checks.values(), key=lambda c: c.rule_id) if include_rule_detail else [],
    )


def _summarize(domain: str, reports: list[RuleSetSelfTestReport], iterations: int) -> SelfTestSummary:
    total_rules = sum(r.total_rules for r in reports)
    total_enabled = sum(r.enabled_rules for r in reports)
    total_covered = sum(r.covered_rules for r in reports)
    coverage_pct = round((total_covered / total_rules) * 100, 1) if total_rules else 100.0

    total_evals = sum(r.total_evaluations for r in reports)
    total_time_ms = sum(r.eval_time_ms_total for r in reports)

    # Total individual rule-evaluations performed across all rule sets/scenarios/iterations.
    total_rule_evals = sum(r.total_rules * r.total_evaluations for r in reports)
    total_time_s = total_time_ms / 1000.0

    overall_evals_per_sec = round(total_evals / total_time_s, 1) if total_time_s > 0 else 0.0
    overall_rules_per_sec = round(total_rule_evals / total_time_s, 1) if total_time_s > 0 else 0.0

    return SelfTestSummary(
        domain=domain,
        total_rulesets=len(reports),
        total_rules=total_rules,
        total_enabled_rules=total_enabled,
        total_covered_rules=total_covered,
        overall_coverage_pct=coverage_pct,
        iterations=max(1, iterations),
        total_evaluations=total_evals,
        total_eval_time_ms=round(total_time_ms, 3),
        overall_evaluations_per_second=overall_evals_per_sec,
        overall_rules_per_second=overall_rules_per_sec,
        rulesets=reports,
    )


def run_token_self_test(iterations: int = 50, include_rule_detail: bool = True) -> SelfTestSummary:
    """Self-test every registered token-optimization rule set."""
    reports = [
        self_test_ruleset(rid, TokenRuleSetRegistry, TOKEN_SCENARIOS, iterations, include_rule_detail)
        for rid in TokenRuleSetRegistry.PROVIDER_IDS
    ]
    return _summarize("token", reports, iterations)


def run_agent_self_test(iterations: int = 50, include_rule_detail: bool = True) -> SelfTestSummary:
    """Self-test every registered agent-tuning rule set."""
    reports = [
        self_test_ruleset(rid, AgentTuningRuleSetRegistry, AGENT_SCENARIOS, iterations, include_rule_detail)
        for rid in AgentTuningRuleSetRegistry.PROVIDER_IDS
    ]
    return _summarize("agent", reports, iterations)


def run_enterprise_self_test(iterations: int = 50, include_rule_detail: bool = True) -> SelfTestSummary:
    """Self-test every registered enterprise-automation rule set."""
    reports = [
        self_test_ruleset(rid, EnterpriseAutomationRuleSetRegistry, ENTERPRISE_SCENARIOS, iterations, include_rule_detail)
        for rid in EnterpriseAutomationRuleSetRegistry.RULESET_IDS
    ]
    return _summarize("enterprise-automation", reports, iterations)


def run_workforce_self_test(iterations: int = 50, include_rule_detail: bool = True) -> SelfTestSummary:
    """Self-test every registered workforce-skill rule set."""
    reports = [
        self_test_ruleset(rid, WorkforceSkillRuleSetRegistry, WORKFORCE_SCENARIOS, iterations, include_rule_detail)
        for rid in WorkforceSkillRuleSetRegistry.RULESET_IDS
    ]
    return _summarize("workforce-skill", reports, iterations)


def run_full_self_test(iterations: int = 50, include_rule_detail: bool = False) -> SelfTestSummary:
    """Self-test every registered rule set (token + agent + enterprise + workforce), combined."""
    token = run_token_self_test(iterations, include_rule_detail)
    agent = run_agent_self_test(iterations, include_rule_detail)
    enterprise = run_enterprise_self_test(iterations, include_rule_detail)
    workforce = run_workforce_self_test(iterations, include_rule_detail)
    return _summarize(
        "all",
        token.rulesets + agent.rulesets + enterprise.rulesets + workforce.rulesets,
        iterations,
    )
