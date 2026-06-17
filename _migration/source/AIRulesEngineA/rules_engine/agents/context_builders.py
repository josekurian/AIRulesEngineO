"""
Build ``TokenUsageContext`` / ``AgentTuningContext`` objects from plain
dicts (e.g. JSON tool-call inputs from a Claude agent, or request bodies).

These mirror ``api.main._build_token_context`` / ``_build_agent_context``
but operate on plain ``dict`` instead of the Pydantic request models, so
this module has no dependency on (and no import cycle with) ``api.main``.
Unknown keys are ignored; missing keys fall back to the dataclass defaults.
"""

from __future__ import annotations

from typing import Any

from rules_engine.rulesets.token import TokenUsageContext, ApplicationType
from rules_engine.rulesets.agent import (
    AgentTuningContext, AgentAppType, AgentType, MemoryType, AgentFramework,
)
from rules_engine.rulesets.enterprise import EnterpriseAutomationContext
from rules_engine.rulesets.workforce import WorkforceSkillContext

# Fields accepted by TokenUsageContext (besides application_type, handled separately)
_TOKEN_FIELDS = [
    "provider", "model", "input_tokens", "output_tokens", "system_prompt_tokens",
    "conversation_turns", "context_window_size", "prompt_caching_enabled",
    "cache_hit_rate", "batch_processing", "extended_thinking", "rag_enabled",
    "full_document_in_context", "max_tokens_set", "max_tokens_value",
    "structured_output", "streaming", "model_routing_enabled", "daily_requests",
    "monthly_budget_usd", "retry_rate", "error_rate", "fine_tuning_available",
    "metadata",
]

# Fields accepted by AgentTuningContext (besides the enum fields, handled separately)
_AGENT_FIELDS = [
    "provider", "model", "tool_count", "avg_tool_calls_per_run", "parallel_tool_calls",
    "dynamic_tool_selection", "structured_tool_output", "tool_timeout_ms",
    "retry_on_tool_failure", "max_iterations", "memory_compression_enabled",
    "checkpoint_enabled", "agent_state_tokens", "planning_enabled",
    "reflection_enabled", "goal_decomposition", "extended_thinking",
    "token_budget_per_run", "avg_input_tokens_per_run", "avg_output_tokens_per_run",
    "avg_tool_response_tokens", "daily_agent_runs", "monthly_budget_usd",
    "orchestrator_model", "subagent_model", "guardrails_enabled",
    "human_in_the_loop", "observability_enabled", "audit_logging",
    "prompt_caching_enabled", "cache_hit_rate", "model_routing_enabled",
    "streaming_enabled", "fallback_model_enabled", "context_compression_enabled",
    "metadata",
]


def _enum(cls, val, default):
    if val is None:
        return default
    try:
        return cls(val)
    except ValueError:
        return default


def build_token_context(data: dict[str, Any]) -> TokenUsageContext:
    """Build a ``TokenUsageContext`` from a plain dict (extra/missing keys OK)."""
    kwargs = {k: data[k] for k in _TOKEN_FIELDS if k in data}
    kwargs["application_type"] = _enum(
        ApplicationType, data.get("application_type"), ApplicationType.CUSTOM
    )
    return TokenUsageContext(**kwargs)


def build_agent_context(data: dict[str, Any]) -> AgentTuningContext:
    """Build an ``AgentTuningContext`` from a plain dict (extra/missing keys OK)."""
    kwargs = {k: data[k] for k in _AGENT_FIELDS if k in data}
    kwargs["framework"] = _enum(AgentFramework, data.get("framework"), AgentFramework.CUSTOM)
    kwargs["agent_type"] = _enum(AgentType, data.get("agent_type"), AgentType.SINGLE)
    kwargs["application_type"] = _enum(
        AgentAppType, data.get("application_type"), AgentAppType.CUSTOM
    )
    kwargs["memory_type"] = _enum(MemoryType, data.get("memory_type"), MemoryType.NONE)
    return AgentTuningContext(**kwargs)


def build_enterprise_context(data: dict[str, Any]) -> EnterpriseAutomationContext:
    """Build an ``EnterpriseAutomationContext`` from a plain dict (extra/missing keys OK).

    Accepts either a pre-built ``triggered_rules`` set/list of ``"rule_NNN"``
    strings, or (mirroring ``EnterpriseEvaluateRequest``) a
    ``triggered_rule_indices`` list of 1-based integers (1-100) which are
    converted to the ``"rule_{i:03d}"`` form expected by
    ``EnterpriseAutomationContext.is_triggered``.
    """
    triggered_rules: set[str] = set()
    for idx in data.get("triggered_rule_indices") or []:
        try:
            triggered_rules.add(f"rule_{int(idx):03d}")
        except (TypeError, ValueError):
            continue
    triggered_rules |= {str(r) for r in (data.get("triggered_rules") or [])}

    return EnterpriseAutomationContext(
        automation_enabled=bool(data.get("automation_enabled", False)),
        triggered_rules=triggered_rules,
        metadata=data.get("metadata", {}),
    )


def build_workforce_context(data: dict[str, Any]) -> WorkforceSkillContext:
    """Build a ``WorkforceSkillContext`` from a plain dict (extra/missing keys OK)."""
    return WorkforceSkillContext(
        role=data.get("role", ""),
        skills=dict(data.get("skills", {})),
        certification_status=data.get("certification_status", "none"),
        project_risk_level=data.get("project_risk_level", "low"),
        metadata=data.get("metadata", {}),
    )
