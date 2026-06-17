"""Facts layer — flattens evaluation contexts into the flat dicts consumed by
the declarative URF evaluator (``rules_engine/core/urf_evaluator.py``).

Per ``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` §4, every Tier-1 (direct
attribute), Tier-2 (compound boolean/comparison), and Tier-3 (derived /
computed — string-substring checks, ``metadata.get(...)`` lookups with
defaults, computed properties) value referenced by any of the 144 unique
rule conditions is precomputed here as a named fact. This keeps the URF
``condition`` operator set small and standard (see
``rules_engine.core.urf.URF_OPERATORS``) — no non-standard operators like
``exceeds_policy_threshold`` are needed.

Two entry points:

* :func:`token_facts` — flattens a ``TokenUsageContext``
* :func:`agent_facts` — flattens an ``AgentTuningContext``

Both also include two constant facts, ``_const_true`` / ``_const_false``,
used to faithfully replicate a small number of source rules whose Python
``condition`` lambdas are unconditionally ``True`` or (due to bugs in the
original lambda — see ``docs/UNIVERSAL_FORMAT.md`` "Known always-false
rules") unconditionally ``False``.
"""
from __future__ import annotations

from typing import Any

from rules_engine.rulesets.token.context import TokenUsageContext
from rules_engine.rulesets.agent.context import AgentTuningContext
from rules_engine.rulesets.enterprise.context import EnterpriseAutomationContext
from rules_engine.rulesets.workforce.context import WorkforceSkillContext
from rules_engine.rulesets.workforce.data import SKILL_LABELS


# ──────────────────────────────────────────────────────────────────────────
#  Token facts
# ──────────────────────────────────────────────────────────────────────────


def token_facts(ctx: TokenUsageContext) -> dict[str, Any]:
    """Flatten a ``TokenUsageContext`` into a facts dict.

    Includes every raw field, the three computed properties
    (``total_tokens``, ``output_input_ratio``, ``context_utilization``),
    a lower-cased model string for substring operators, and flattened
    ``metadata`` keys (both raw, and with the same defaults the original
    ``ctx.metadata.get(key, default)`` calls used).
    """
    facts: dict[str, Any] = {
        # ── Identity ─────────────────────────────────────────────────────
        "provider": ctx.provider,
        "provider_lower": ctx.provider.lower(),
        "model": ctx.model,
        "model_lower": ctx.model.lower(),
        # ── Token counts ─────────────────────────────────────────────────
        "input_tokens": ctx.input_tokens,
        "output_tokens": ctx.output_tokens,
        "system_prompt_tokens": ctx.system_prompt_tokens,
        "conversation_turns": ctx.conversation_turns,
        "context_window_size": ctx.context_window_size,
        # ── Caching & batching ───────────────────────────────────────────
        "prompt_caching_enabled": ctx.prompt_caching_enabled,
        "cache_hit_rate": ctx.cache_hit_rate,
        "batch_processing": ctx.batch_processing,
        # ── Model config ─────────────────────────────────────────────────
        "extended_thinking": ctx.extended_thinking,
        "rag_enabled": ctx.rag_enabled,
        "full_document_in_context": ctx.full_document_in_context,
        "max_tokens_set": ctx.max_tokens_set,
        "max_tokens_value": ctx.max_tokens_value,
        "structured_output": ctx.structured_output,
        "streaming": ctx.streaming,
        "model_routing_enabled": ctx.model_routing_enabled,
        # ── Application profile ──────────────────────────────────────────
        "application_type": ctx.application_type.value,
        "daily_requests": ctx.daily_requests,
        # ── Cost & ops ────────────────────────────────────────────────────
        "monthly_budget_usd": ctx.monthly_budget_usd,
        "retry_rate": ctx.retry_rate,
        "error_rate": ctx.error_rate,
        "fine_tuning_available": ctx.fine_tuning_available,
        # ── Computed properties ──────────────────────────────────────────
        "total_tokens": ctx.total_tokens,
        "output_input_ratio": ctx.output_input_ratio,
        "context_utilization": ctx.context_utilization,
        # ── Constants (for always-true/always-false rule replication) ────
        "_const_true": True,
        "_const_false": False,
    }

    # ── metadata: raw flatten ────────────────────────────────────────────
    for key, value in ctx.metadata.items():
        facts[f"metadata.{key}"] = value

    # ── metadata: explicit defaults matching original `.get(key, default)`
    facts.setdefault("metadata.tool_count", ctx.metadata.get("tool_count", 0))

    return facts


# ──────────────────────────────────────────────────────────────────────────
#  Agent facts
# ──────────────────────────────────────────────────────────────────────────


def agent_facts(ctx: AgentTuningContext) -> dict[str, Any]:
    """Flatten an ``AgentTuningContext`` into a facts dict.

    Includes every raw field, enum ``.value`` strings, the four computed
    properties (``total_tokens_per_run``, ``monthly_token_volume``,
    ``is_multi_agent``, ``high_tool_count``), lower-cased
    provider/model strings, and flattened ``metadata`` keys with the
    defaults the original ``ctx.metadata.get(key, default)`` calls used.
    """
    facts: dict[str, Any] = {
        # ── Identity ─────────────────────────────────────────────────────
        "provider": ctx.provider,
        "provider_lower": ctx.provider.lower(),
        "model": ctx.model,
        "model_lower": ctx.model.lower(),
        "framework": ctx.framework.value,
        "agent_type": ctx.agent_type.value,
        "application_type": ctx.application_type.value,
        # ── Tool & execution config ──────────────────────────────────────
        "tool_count": ctx.tool_count,
        "avg_tool_calls_per_run": ctx.avg_tool_calls_per_run,
        "parallel_tool_calls": ctx.parallel_tool_calls,
        "dynamic_tool_selection": ctx.dynamic_tool_selection,
        "structured_tool_output": ctx.structured_tool_output,
        "tool_timeout_ms": ctx.tool_timeout_ms,
        "retry_on_tool_failure": ctx.retry_on_tool_failure,
        "max_iterations": ctx.max_iterations,
        # ── Memory & state ────────────────────────────────────────────────
        "memory_type": ctx.memory_type.value,
        "memory_compression_enabled": ctx.memory_compression_enabled,
        "checkpoint_enabled": ctx.checkpoint_enabled,
        "agent_state_tokens": ctx.agent_state_tokens,
        # ── Planning & reasoning ──────────────────────────────────────────
        "planning_enabled": ctx.planning_enabled,
        "reflection_enabled": ctx.reflection_enabled,
        "goal_decomposition": ctx.goal_decomposition,
        "extended_thinking": ctx.extended_thinking,
        # ── Token & cost config ───────────────────────────────────────────
        "token_budget_per_run": ctx.token_budget_per_run,
        "avg_input_tokens_per_run": ctx.avg_input_tokens_per_run,
        "avg_output_tokens_per_run": ctx.avg_output_tokens_per_run,
        "avg_tool_response_tokens": ctx.avg_tool_response_tokens,
        "daily_agent_runs": ctx.daily_agent_runs,
        "monthly_budget_usd": ctx.monthly_budget_usd,
        "orchestrator_model": ctx.orchestrator_model,
        "subagent_model": ctx.subagent_model,
        # ── Safety & governance ───────────────────────────────────────────
        "guardrails_enabled": ctx.guardrails_enabled,
        "human_in_the_loop": ctx.human_in_the_loop,
        "observability_enabled": ctx.observability_enabled,
        "audit_logging": ctx.audit_logging,
        # ── Optimisations ──────────────────────────────────────────────────
        "prompt_caching_enabled": ctx.prompt_caching_enabled,
        "cache_hit_rate": ctx.cache_hit_rate,
        "model_routing_enabled": ctx.model_routing_enabled,
        "streaming_enabled": ctx.streaming_enabled,
        "fallback_model_enabled": ctx.fallback_model_enabled,
        "context_compression_enabled": ctx.context_compression_enabled,
        # ── Computed properties ───────────────────────────────────────────
        "total_tokens_per_run": ctx.total_tokens_per_run,
        "monthly_token_volume": ctx.monthly_token_volume,
        "is_multi_agent": ctx.is_multi_agent,
        "high_tool_count": ctx.high_tool_count,
        # ── Constants (for always-true/always-false rule replication) ────
        "_const_true": True,
        "_const_false": False,
    }

    # ── metadata: raw flatten ────────────────────────────────────────────
    for key, value in ctx.metadata.items():
        facts[f"metadata.{key}"] = value

    # ── metadata: explicit defaults matching original `.get(key, default)`
    tools_used = ctx.metadata.get("tools_used", "")
    facts.setdefault("metadata.tools_used", tools_used)
    facts["metadata.tools_used_lower"] = str(tools_used).lower()

    facts["metadata.tool_runtime_lower"] = str(ctx.metadata.get("tool_runtime", "")).lower()

    facts.setdefault("metadata.serving_engine", ctx.metadata.get("serving_engine", ""))
    facts.setdefault("metadata.embedding_model", ctx.metadata.get("embedding_model", ""))
    facts["metadata.latency_sensitive"] = ctx.metadata.get("latency_sensitive", True)

    return facts


# ──────────────────────────────────────────────────────────────────────────
#  Enterprise automation facts
# ──────────────────────────────────────────────────────────────────────────


def automation_facts(ctx: EnterpriseAutomationContext) -> dict[str, Any]:
    """Flatten an ``EnterpriseAutomationContext`` into a facts dict.

    Produces ``automation.enabled`` plus one
    ``enterprise.rule_{NNN:03d}.condition_detected`` fact for each of the
    100 EAUTO rules (NNN = "001".."100"), set from ``ctx.triggered_rules``.
    """
    facts: dict[str, Any] = {
        "automation.enabled": ctx.automation_enabled,
        "_const_true": True,
        "_const_false": False,
    }

    for idx in range(1, 101):
        nnn = f"{idx:03d}"
        facts[f"enterprise.rule_{nnn}.condition_detected"] = ctx.is_triggered(idx)

    for key, value in ctx.metadata.items():
        facts[f"metadata.{key}"] = value

    return facts


# ──────────────────────────────────────────────────────────────────────────
#  Workforce skill facts
# ──────────────────────────────────────────────────────────────────────────


def workforce_facts(ctx: WorkforceSkillContext) -> dict[str, Any]:
    """Flatten a ``WorkforceSkillContext`` into a facts dict.

    Produces ``employee.role``, ``employee.certification_status``,
    ``project.risk_level``, plus an ``employee.skills.<skill_key>`` fact for
    each of the 18 skills referenced by the WRK-001..100 rules, set from
    ``ctx.skills`` (defaulting to ``0`` for skills not present).
    """
    facts: dict[str, Any] = {
        "employee.role": ctx.role,
        "employee.certification_status": ctx.certification_status,
        "project.risk_level": ctx.project_risk_level,
        "_const_true": True,
        "_const_false": False,
    }

    for skill_key in SKILL_LABELS:
        facts[f"employee.skills.{skill_key}"] = ctx.skill_score(skill_key)

    for key, value in ctx.metadata.items():
        facts[f"metadata.{key}"] = value

    return facts


def facts_for(ctx: Any) -> dict[str, Any]:
    """Dispatch to the appropriate ``*_facts`` function based on context type."""
    if isinstance(ctx, TokenUsageContext):
        return token_facts(ctx)
    if isinstance(ctx, AgentTuningContext):
        return agent_facts(ctx)
    if isinstance(ctx, EnterpriseAutomationContext):
        return automation_facts(ctx)
    if isinstance(ctx, WorkforceSkillContext):
        return workforce_facts(ctx)
    raise TypeError(f"facts_for: unsupported context type {type(ctx)!r}")
