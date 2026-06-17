"""
Tool definitions that let Claude agents call the deterministic RulesEngine.

Each tool handler builds a context object from the agent-supplied dict,
runs ``RulesEngine.evaluate()`` against the requested rule set(s), and
returns ``EngineReport.as_dict()`` — the same shape the existing
``/api/evaluate`` and ``/api/agent/evaluate`` endpoints already return.

This is step 1-4 of the Universal Rule Format "Execution Pattern":
load rules into the runtime catalog (registries are pre-populated at import
time), filter by provider/ruleset, evaluate conditions against the supplied
context, and produce findings (violations).
"""

from __future__ import annotations

from typing import Any

from rules_engine import RulesEngine
from rules_engine.rulesets.token import TokenRuleSetRegistry
from rules_engine.rulesets.agent import AgentTuningRuleSetRegistry
from rules_engine.rulesets.enterprise import EnterpriseAutomationRuleSetRegistry
from rules_engine.rulesets.workforce import WorkforceSkillRuleSetRegistry

from rules_engine.agents.base import ToolSpec
from rules_engine.agents.context_builders import (
    build_token_context, build_agent_context,
    build_enterprise_context, build_workforce_context,
)


def evaluate_token_rules(tool_input: dict[str, Any]) -> dict[str, Any]:
    """Run the token-optimization rule engine.

    ``tool_input``:
      context:     dict of TokenUsageContext fields (provider, model,
                    input_tokens, output_tokens, prompt_caching_enabled, ...)
      ruleset_ids: optional list of specific ``token-*`` ruleset ids.
                    If omitted, defaults to the ruleset matching
                    ``context["provider"]``, or ALL token rule sets if
                    ``context["provider"]`` is missing/unknown.
    """
    context = tool_input.get("context") or {}
    ruleset_ids = tool_input.get("ruleset_ids") or []

    ctx = build_token_context(context)
    engine = RulesEngine()

    if ruleset_ids:
        for rid in ruleset_ids:
            try:
                engine.register_ruleset(TokenRuleSetRegistry.get(rid))
            except KeyError:
                return {"error": f"Unknown token ruleset_id: {rid!r}"}
    elif context.get("provider"):
        try:
            engine.register_ruleset(TokenRuleSetRegistry.get(context["provider"]))
        except KeyError:
            for rs in TokenRuleSetRegistry.all():
                engine.register_ruleset(rs)
    else:
        for rs in TokenRuleSetRegistry.all():
            engine.register_ruleset(rs)

    report = engine.evaluate(ctx, context_label=str(ctx))
    return report.as_dict()


def evaluate_agent_rules(tool_input: dict[str, Any]) -> dict[str, Any]:
    """Run the agent-tuning rule engine.

    ``tool_input``:
      context:     dict of AgentTuningContext fields (provider, model,
                    framework, agent_type, application_type, max_iterations,
                    memory_type, ...)
      ruleset_ids: optional list of specific ``agent-*`` ruleset ids.
                    If omitted, defaults to the ruleset matching
                    ``context["provider"]``, or ALL agent rule sets if
                    ``context["provider"]`` is missing/unknown.
    """
    context = tool_input.get("context") or {}
    ruleset_ids = tool_input.get("ruleset_ids") or []

    ctx = build_agent_context(context)
    engine = RulesEngine()

    if ruleset_ids:
        for rid in ruleset_ids:
            try:
                engine.register_ruleset(AgentTuningRuleSetRegistry.get(rid))
            except KeyError:
                return {"error": f"Unknown agent ruleset_id: {rid!r}"}
    elif context.get("provider"):
        try:
            engine.register_ruleset(AgentTuningRuleSetRegistry.get(context["provider"]))
        except KeyError:
            for rs in AgentTuningRuleSetRegistry.all():
                engine.register_ruleset(rs)
    else:
        for rs in AgentTuningRuleSetRegistry.all():
            engine.register_ruleset(rs)

    report = engine.evaluate(ctx, context_label=str(ctx))
    return report.as_dict()


def evaluate_enterprise_rules(tool_input: dict[str, Any]) -> dict[str, Any]:
    """Run the enterprise-automation rule engine.

    ``tool_input``:
      context:     dict of EnterpriseAutomationContext fields
                    (automation_enabled, triggered_rule_indices or
                    triggered_rules, metadata).
      ruleset_ids: optional list of specific ``enterprise-*`` ruleset ids.
                    If omitted, evaluates ALL enterprise-automation rule sets.
    """
    context = tool_input.get("context") or {}
    ruleset_ids = tool_input.get("ruleset_ids") or []

    ctx = build_enterprise_context(context)
    engine = RulesEngine()

    if ruleset_ids:
        for rid in ruleset_ids:
            try:
                engine.register_ruleset(EnterpriseAutomationRuleSetRegistry.get(rid))
            except KeyError:
                return {"error": f"Unknown enterprise ruleset_id: {rid!r}"}
    else:
        for rs in EnterpriseAutomationRuleSetRegistry.all():
            engine.register_ruleset(rs)

    report = engine.evaluate(ctx, context_label=str(ctx))
    return report.as_dict()


def evaluate_workforce_rules(tool_input: dict[str, Any]) -> dict[str, Any]:
    """Run the workforce-skill rule engine.

    ``tool_input``:
      context:     dict of WorkforceSkillContext fields (role, skills,
                    certification_status, project_risk_level, metadata).
      ruleset_ids: optional list of specific ``workforce-*`` ruleset ids.
                    If omitted, evaluates ALL workforce-skill rule sets.
    """
    context = tool_input.get("context") or {}
    ruleset_ids = tool_input.get("ruleset_ids") or []

    ctx = build_workforce_context(context)
    engine = RulesEngine()

    if ruleset_ids:
        for rid in ruleset_ids:
            try:
                engine.register_ruleset(WorkforceSkillRuleSetRegistry.get(rid))
            except KeyError:
                return {"error": f"Unknown workforce ruleset_id: {rid!r}"}
    else:
        for rs in WorkforceSkillRuleSetRegistry.all():
            engine.register_ruleset(rs)

    report = engine.evaluate(ctx, context_label=str(ctx))
    return report.as_dict()


def list_token_providers(_tool_input: dict[str, Any]) -> dict[str, Any]:
    """Return all available token-optimization rule set ids/providers."""
    return {
        "providers": [
            {"ruleset_id": rs.ruleset_id, "provider": rs.provider, "rule_count": len(rs.rules)}
            for rs in TokenRuleSetRegistry.all()
        ]
    }


def list_agent_providers(_tool_input: dict[str, Any]) -> dict[str, Any]:
    """Return all available agent-tuning rule set ids/providers."""
    return {
        "providers": [
            {"ruleset_id": rs.ruleset_id, "provider": rs.provider, "rule_count": len(rs.rules)}
            for rs in AgentTuningRuleSetRegistry.all()
        ]
    }


def list_enterprise_rulesets(_tool_input: dict[str, Any]) -> dict[str, Any]:
    """Return all available enterprise-automation rule sets."""
    return {
        "providers": [
            {"ruleset_id": rs.ruleset_id, "provider": rs.provider, "rule_count": len(rs.rules)}
            for rs in EnterpriseAutomationRuleSetRegistry.all()
        ]
    }


def list_workforce_rulesets(_tool_input: dict[str, Any]) -> dict[str, Any]:
    """Return all available workforce-skill rule sets."""
    return {
        "providers": [
            {"ruleset_id": rs.ruleset_id, "provider": rs.provider, "rule_count": len(rs.rules)}
            for rs in WorkforceSkillRuleSetRegistry.all()
        ]
    }


# ── Tool specs (used by the specialist agents) ─────────────────────────────────

_CONTEXT_SCHEMA_NOTE = (
    "Pass through whatever fields the caller provided (and any you can "
    "reasonably infer from their description); omit fields you don't know "
    "rather than guessing values."
)

EVALUATE_TOKEN_RULES_TOOL = ToolSpec(
    name="evaluate_token_rules",
    description=(
        "Run the deterministic token-optimization rule engine (144 rules across "
        "9 providers) against a usage context and return violations, scores, "
        "and recommendations. " + _CONTEXT_SCHEMA_NOTE
    ),
    input_schema={
        "type": "object",
        "properties": {
            "context": {
                "type": "object",
                "description": (
                    "TokenUsageContext fields: provider, model, input_tokens, "
                    "output_tokens, system_prompt_tokens, conversation_turns, "
                    "context_window_size, prompt_caching_enabled, cache_hit_rate, "
                    "batch_processing, extended_thinking, rag_enabled, "
                    "full_document_in_context, max_tokens_set, max_tokens_value, "
                    "structured_output, streaming, model_routing_enabled, "
                    "application_type, daily_requests, monthly_budget_usd, "
                    "retry_rate, error_rate, fine_tuning_available, metadata."
                ),
            },
            "ruleset_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional explicit list of token-* ruleset ids to evaluate.",
            },
        },
        "required": ["context"],
    },
    handler=evaluate_token_rules,
)

EVALUATE_AGENT_RULES_TOOL = ToolSpec(
    name="evaluate_agent_rules",
    description=(
        "Run the deterministic agent-tuning rule engine (215 rules across "
        "10 providers/frameworks) against an agent configuration context and "
        "return violations, scores, and recommendations. " + _CONTEXT_SCHEMA_NOTE
    ),
    input_schema={
        "type": "object",
        "properties": {
            "context": {
                "type": "object",
                "description": (
                    "AgentTuningContext fields: provider, model, framework, "
                    "agent_type, application_type, tool_count, "
                    "avg_tool_calls_per_run, parallel_tool_calls, "
                    "dynamic_tool_selection, max_iterations, memory_type, "
                    "memory_compression_enabled, checkpoint_enabled, "
                    "agent_state_tokens, planning_enabled, reflection_enabled, "
                    "goal_decomposition, extended_thinking, daily_agent_runs, "
                    "monthly_budget_usd, orchestrator_model, subagent_model, "
                    "guardrails_enabled, human_in_the_loop, observability_enabled, "
                    "audit_logging, prompt_caching_enabled, cache_hit_rate, "
                    "model_routing_enabled, streaming_enabled, "
                    "fallback_model_enabled, context_compression_enabled, metadata."
                ),
            },
            "ruleset_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional explicit list of agent-* ruleset ids to evaluate.",
            },
        },
        "required": ["context"],
    },
    handler=evaluate_agent_rules,
)

LIST_TOKEN_PROVIDERS_TOOL = ToolSpec(
    name="list_token_providers",
    description="List all available token-optimization rule sets (provider + ruleset_id + rule count).",
    input_schema={"type": "object", "properties": {}},
    handler=list_token_providers,
)

LIST_AGENT_PROVIDERS_TOOL = ToolSpec(
    name="list_agent_providers",
    description="List all available agent-tuning rule sets (provider + ruleset_id + rule count).",
    input_schema={"type": "object", "properties": {}},
    handler=list_agent_providers,
)

EVALUATE_ENTERPRISE_RULES_TOOL = ToolSpec(
    name="evaluate_enterprise_rules",
    description=(
        "Run the deterministic enterprise-automation rule engine (100 rules) "
        "against an automation context and return violations, scores, and "
        "recommendations. " + _CONTEXT_SCHEMA_NOTE
    ),
    input_schema={
        "type": "object",
        "properties": {
            "context": {
                "type": "object",
                "description": (
                    "EnterpriseAutomationContext fields: automation_enabled "
                    "(bool), triggered_rule_indices (list of 1-100 ints "
                    "identifying which EAUTO rule conditions are currently "
                    "true), metadata."
                ),
            },
            "ruleset_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional explicit list of enterprise-* ruleset ids to evaluate.",
            },
        },
        "required": ["context"],
    },
    handler=evaluate_enterprise_rules,
)

EVALUATE_WORKFORCE_RULES_TOOL = ToolSpec(
    name="evaluate_workforce_rules",
    description=(
        "Run the deterministic workforce-skill rule engine (100 rules) "
        "against a team/role readiness context and return violations, "
        "scores, and recommendations. " + _CONTEXT_SCHEMA_NOTE
    ),
    input_schema={
        "type": "object",
        "properties": {
            "context": {
                "type": "object",
                "description": (
                    "WorkforceSkillContext fields: role (string), skills "
                    "(dict of skill_key -> competency score 0-3), "
                    "certification_status (none|in_progress|certified|"
                    "expired), project_risk_level (low|medium|high|"
                    "critical), metadata."
                ),
            },
            "ruleset_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Optional explicit list of workforce-* ruleset ids to evaluate.",
            },
        },
        "required": ["context"],
    },
    handler=evaluate_workforce_rules,
)

LIST_ENTERPRISE_RULESETS_TOOL = ToolSpec(
    name="list_enterprise_rulesets",
    description="List all available enterprise-automation rule sets (provider + ruleset_id + rule count).",
    input_schema={"type": "object", "properties": {}},
    handler=list_enterprise_rulesets,
)

LIST_WORKFORCE_RULESETS_TOOL = ToolSpec(
    name="list_workforce_rulesets",
    description="List all available workforce-skill rule sets (provider + ruleset_id + rule count).",
    input_schema={"type": "object", "properties": {}},
    handler=list_workforce_rulesets,
)
