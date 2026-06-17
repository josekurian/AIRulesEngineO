"""
Multi-agent orchestration layer for AIRulesEngine.

This package adds a Claude-powered "Supervisor + specialist agents" layer
on top of the existing deterministic RulesEngine. The deterministic engine
(``rules_engine.core.engine.RulesEngine``) remains the source of truth for
rule evaluation — it is fast (~2.4M rules/sec) and has full self-test
coverage. The agent layer wraps it as a *tool* that Claude-based agents can
call, then uses Claude to classify incoming requests, route them to the
right specialist(s), and synthesize a prioritized natural-language report.

Architecture::

    SupervisorAgent
      ├─ tool: consult_token_optimization_agent
      │           └─ TokenOptimizationAgent
      │                 └─ tool: evaluate_token_rules → RulesEngine (token-*)
      ├─ tool: consult_agent_tuning_agent
      │           └─ AgentTuningAgent
      │                 └─ tool: evaluate_agent_rules → RulesEngine (agent-*)
      ├─ tool: consult_enterprise_automation_agent
      │           └─ EnterpriseAutomationAgent
      │                 └─ tool: evaluate_enterprise_rules → RulesEngine (enterprise-*)
      └─ tool: consult_workforce_skill_agent
                  └─ WorkforceSkillAgent
                        └─ tool: evaluate_workforce_rules → RulesEngine (workforce-*)

Quick start::

    from rules_engine.agents import SupervisorAgent

    supervisor = SupervisorAgent()  # uses ANTHROPIC_API_KEY from env
    result = supervisor.handle_evaluation_request({
        "request_text": "Review our Anthropic chatbot deployment for cost "
                         "and agent-tuning issues.",
        "token_context": {"provider": "anthropic", "model": "claude-sonnet-4-6",
                           "input_tokens": 8000, "output_tokens": 2000,
                           "prompt_caching_enabled": False},
        "agent_context": {"provider": "anthropic", "model": "claude-sonnet-4-6",
                           "max_iterations": 0},
        "enterprise_context": {"automation_enabled": True,
                                "triggered_rule_indices": [1, 2]},
        "workforce_context": {"role": "developer",
                               "skills": {"python": 2},
                               "certification_status": "in_progress",
                               "project_risk_level": "high"},
    })
    print(result.final_text)

All agent classes accept an injectable ``client`` so they can be tested with
a fake Anthropic client (no network access / API key required).
"""

from rules_engine.agents.base import BaseAgent, ToolSpec, AgentRunResult
from rules_engine.agents.specialists import (
    TokenOptimizationAgent, AgentTuningAgent,
    EnterpriseAutomationAgent, WorkforceSkillAgent,
)
from rules_engine.agents.supervisor import SupervisorAgent

__all__ = [
    "BaseAgent",
    "ToolSpec",
    "AgentRunResult",
    "TokenOptimizationAgent",
    "AgentTuningAgent",
    "EnterpriseAutomationAgent",
    "WorkforceSkillAgent",
    "SupervisorAgent",
]
