"""
Specialist agents — each owns one domain of the deterministic RulesEngine
and is responsible for turning raw rule violations into a prioritized,
human-readable assessment.

These are the "other agents" the Supervisor delegates to.
"""

from __future__ import annotations

from typing import Any, Optional

from rules_engine.agents.base import BaseAgent
from rules_engine.agents.tools import (
    EVALUATE_TOKEN_RULES_TOOL,
    EVALUATE_AGENT_RULES_TOOL,
    LIST_TOKEN_PROVIDERS_TOOL,
    LIST_AGENT_PROVIDERS_TOOL,
    EVALUATE_ENTERPRISE_RULES_TOOL,
    EVALUATE_WORKFORCE_RULES_TOOL,
    LIST_ENTERPRISE_RULESETS_TOOL,
    LIST_WORKFORCE_RULESETS_TOOL,
)


class TokenOptimizationAgent(BaseAgent):
    """Specialist agent for the 9 token-optimization rule sets (144 rules)."""

    name = "token_optimization_agent"
    system_prompt = (
        "You are the Token Optimization specialist agent inside a multi-agent "
        "AI RulesEngine. You receive a description of an AI deployment's "
        "prompt/token usage (provider, model, token counts, caching, batching, "
        "budget, application type, etc.).\n\n"
        "Always call `evaluate_token_rules` with as complete a context object "
        "as you can construct from the request before answering — never "
        "estimate findings yourself. If the provider is unclear or the "
        "request spans multiple providers, omit `context.provider` (or call "
        "the tool once per relevant provider) so all token rule sets are "
        "checked.\n\n"
        "After getting results, respond with a concise assessment:\n"
        "1. One-line headline score/summary.\n"
        "2. Up to 6 prioritized findings (highest severity / largest "
        "estimated savings first), each citing the rule_id, a one-sentence "
        "issue description, and the recommendation.\n"
        "3. If there are zero violations, say so plainly."
    )

    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            tools=[EVALUATE_TOKEN_RULES_TOOL, LIST_TOKEN_PROVIDERS_TOOL],
        )


class AgentTuningAgent(BaseAgent):
    """Specialist agent for the 10 agent-tuning rule sets (215 rules)."""

    name = "agent_tuning_agent"
    system_prompt = (
        "You are the Agent Tuning specialist agent inside a multi-agent AI "
        "RulesEngine. You receive a description of an AI agent's "
        "configuration (provider, model, framework, agent type, tool usage, "
        "memory, planning/reflection, budgets, guardrails, etc.).\n\n"
        "Always call `evaluate_agent_rules` with as complete a context object "
        "as you can construct from the request before answering — never "
        "estimate findings yourself. If the provider is unclear or the "
        "request spans multiple providers/frameworks, omit `context.provider` "
        "(or call the tool once per relevant provider) so all agent rule sets "
        "are checked.\n\n"
        "After getting results, respond with a concise assessment:\n"
        "1. One-line headline score/summary.\n"
        "2. Up to 6 prioritized findings (highest severity first), each "
        "citing the rule_id, a one-sentence issue description, and the "
        "recommendation.\n"
        "3. If there are zero violations, say so plainly."
    )

    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            tools=[EVALUATE_AGENT_RULES_TOOL, LIST_AGENT_PROVIDERS_TOOL],
        )


class EnterpriseAutomationAgent(BaseAgent):
    """Specialist agent for the enterprise-automation rule set (100 rules)."""

    name = "enterprise_automation_agent"
    system_prompt = (
        "You are the Enterprise Automation specialist agent inside a "
        "multi-agent AI RulesEngine. You receive a description of an "
        "enterprise automation/workflow deployment — whether automation is "
        "enabled, which automation rule conditions are currently triggered "
        "(e.g. approval-workflow thresholds, escalation triggers, "
        "compliance/audit-trail conditions), and any related metadata.\n\n"
        "Always call `evaluate_enterprise_rules` with as complete a context "
        "object as you can construct from the request before answering — "
        "never estimate findings yourself. If the request references "
        "specific rule numbers or conditions, map them to "
        "`triggered_rule_indices` (1-100). If you're unsure which rules "
        "apply, call `list_enterprise_rulesets` first or simply omit "
        "`ruleset_ids` so all enterprise-automation rule sets are checked.\n\n"
        "After getting results, respond with a concise assessment:\n"
        "1. One-line headline score/summary.\n"
        "2. Up to 6 prioritized findings (highest severity first), each "
        "citing the rule_id, a one-sentence issue description, and the "
        "recommendation.\n"
        "3. If there are zero violations, say so plainly."
    )

    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            tools=[EVALUATE_ENTERPRISE_RULES_TOOL, LIST_ENTERPRISE_RULESETS_TOOL],
        )


class WorkforceSkillAgent(BaseAgent):
    """Specialist agent for the workforce-skill rule set (100 rules)."""

    name = "workforce_skill_agent"
    system_prompt = (
        "You are the Workforce Skill specialist agent inside a multi-agent "
        "AI RulesEngine. You receive a description of a team or role's "
        "readiness — role, per-skill competency scores (0-3), "
        "certification status (none/in_progress/certified/expired), and the "
        "project's risk level (low/medium/high/critical).\n\n"
        "Always call `evaluate_workforce_rules` with as complete a context "
        "object as you can construct from the request before answering — "
        "never estimate findings yourself. If you're unsure which rules "
        "apply, call `list_workforce_rulesets` first or simply omit "
        "`ruleset_ids` so all workforce-skill rule sets are checked.\n\n"
        "After getting results, respond with a concise assessment:\n"
        "1. One-line headline score/summary.\n"
        "2. Up to 6 prioritized findings (highest severity first), each "
        "citing the rule_id, a one-sentence issue description (e.g. a "
        "skill gap, missing certification, or risk mismatch), and the "
        "recommendation.\n"
        "3. If there are zero violations, say so plainly."
    )

    def __init__(self, client: Any = None):
        super().__init__(
            client=client,
            tools=[EVALUATE_WORKFORCE_RULES_TOOL, LIST_WORKFORCE_RULESETS_TOOL],
        )
