"""
SupervisorAgent — top-level entry point for the multi-agent RulesEngine.

The Supervisor receives a (possibly free-form) evaluation request describing
an AI deployment, decides which specialist agent(s) are relevant — token
optimization, agent tuning, or both — delegates to them, and synthesizes a
single consolidated, prioritized report.

This implements the Universal Rule Format "Execution Pattern" end-to-end:
  1-2. Specialists load + filter the relevant rule catalogs (via their tools).
  3.   Conditions are evaluated against the supplied context.
  4-5. THEN/ELSE outcomes become each ruleset's violations / "no violation".
  6.   `handle_evaluation_request` returns a full trace (`tool_calls`) of
       every specialist + tool invocation, suitable for persisting as an
       audit log.
"""

from __future__ import annotations

import json
from typing import Any, Optional

from rules_engine.agents.base import BaseAgent, ToolSpec, AgentRunResult
from rules_engine.agents.specialists import (
    TokenOptimizationAgent, AgentTuningAgent,
    EnterpriseAutomationAgent, WorkforceSkillAgent,
)

# Up to 4 specialist consultations may happen in one pass, plus a final
# synthesis turn — give the Supervisor enough tool-use turns to do that.
SUPERVISOR_MAX_TURNS = 10


class SupervisorAgent(BaseAgent):
    """Routes evaluation requests to the Token Optimization, Agent Tuning,
    Enterprise Automation, and/or Workforce Skill specialist agents and
    synthesizes their findings."""

    name = "supervisor_agent"
    system_prompt = (
        "You are the Supervisor agent for a multi-agent AI RulesEngine that "
        "audits AI deployments and the enterprises operating them.\n\n"
        "You have four specialist agents available as tools:\n"
        "  - `consult_token_optimization_agent`: prompt/token cost, caching, "
        "batching, context-window, and budget issues (144 rules, 9 providers).\n"
        "  - `consult_agent_tuning_agent`: agent architecture, tool use, "
        "memory, planning, orchestration, and governance issues (215 rules, "
        "10 providers/frameworks).\n"
        "  - `consult_enterprise_automation_agent`: enterprise workflow "
        "automation — automation triggers, approval workflows, escalation "
        "thresholds, and compliance/audit-trail conditions (100 rules).\n"
        "  - `consult_workforce_skill_agent`: team/role readiness — skill "
        "gaps, certification status, and project-risk vs. competency "
        "mismatches (100 rules).\n\n"
        "Read the request carefully and decide which specialist(s) are "
        "relevant:\n"
        "  - Mentions of token usage, prompts, caching, context windows, "
        "model cost/budget → token optimization.\n"
        "  - Mentions of agent architecture, tools, memory, planning, "
        "orchestration, guardrails → agent tuning.\n"
        "  - Mentions of automation rules/triggers, approval workflows, "
        "escalations, or compliance/audit conditions being on/off or fired "
        "→ enterprise automation.\n"
        "  - Mentions of team members' skills, certifications, role "
        "readiness, or staffing a project given its risk level → workforce "
        "skill.\n"
        "Call EVERY specialist that's relevant — call more than one if the "
        "request spans multiple domains, or if it's ambiguous and could "
        "benefit from several. Pass each specialist a `context` object "
        "containing every field you can extract or reasonably infer from "
        "the request, plus `notes` describing what the user asked.\n\n"
        "Once you have specialist results, produce a single consolidated "
        "report with:\n"
        "1. An executive summary (2-3 sentences, overall posture).\n"
        "2. A 'Token Optimization' section (if consulted) with the "
        "specialist's prioritized findings.\n"
        "3. An 'Agent Tuning' section (if consulted) with the specialist's "
        "prioritized findings.\n"
        "4. An 'Enterprise Automation' section (if consulted) with the "
        "specialist's prioritized findings.\n"
        "5. A 'Workforce Skill' section (if consulted) with the "
        "specialist's prioritized findings.\n"
        "6. A short 'Top 3 Next Steps' list ranked by impact, each citing "
        "the relevant rule_id(s)."
    )

    def __init__(
        self,
        client: Any = None,
        token_agent: Optional[TokenOptimizationAgent] = None,
        agent_tuning_agent: Optional[AgentTuningAgent] = None,
        enterprise_agent: Optional[EnterpriseAutomationAgent] = None,
        workforce_agent: Optional[WorkforceSkillAgent] = None,
    ):
        self.token_agent = token_agent or TokenOptimizationAgent(client=client)
        self.agent_tuning_agent = agent_tuning_agent or AgentTuningAgent(client=client)
        self.enterprise_agent = enterprise_agent or EnterpriseAutomationAgent(client=client)
        self.workforce_agent = workforce_agent or WorkforceSkillAgent(client=client)

        tools = [
            ToolSpec(
                name="consult_token_optimization_agent",
                description=(
                    "Delegate to the Token Optimization specialist agent. It "
                    "will run the deterministic token-rule engine and return a "
                    "prioritized assessment."
                ),
                input_schema={
                    "type": "object",
                    "properties": {
                        "context": {
                            "type": "object",
                            "description": "TokenUsageContext fields (provider, model, input_tokens, output_tokens, prompt_caching_enabled, application_type, daily_requests, monthly_budget_usd, etc.).",
                        },
                        "notes": {
                            "type": "string",
                            "description": "What you want the specialist to focus on / context from the original request.",
                        },
                    },
                    "required": ["context"],
                },
                handler=self._consult_token_agent,
            ),
            ToolSpec(
                name="consult_agent_tuning_agent",
                description=(
                    "Delegate to the Agent Tuning specialist agent. It will run "
                    "the deterministic agent-tuning rule engine and return a "
                    "prioritized assessment."
                ),
                input_schema={
                    "type": "object",
                    "properties": {
                        "context": {
                            "type": "object",
                            "description": "AgentTuningContext fields (provider, model, framework, agent_type, application_type, max_iterations, memory_type, etc.).",
                        },
                        "notes": {
                            "type": "string",
                            "description": "What you want the specialist to focus on / context from the original request.",
                        },
                    },
                    "required": ["context"],
                },
                handler=self._consult_agent_tuning_agent,
            ),
            ToolSpec(
                name="consult_enterprise_automation_agent",
                description=(
                    "Delegate to the Enterprise Automation specialist agent. "
                    "It will run the deterministic enterprise-automation rule "
                    "engine and return a prioritized assessment."
                ),
                input_schema={
                    "type": "object",
                    "properties": {
                        "context": {
                            "type": "object",
                            "description": "EnterpriseAutomationContext fields (automation_enabled, triggered_rule_indices, metadata).",
                        },
                        "notes": {
                            "type": "string",
                            "description": "What you want the specialist to focus on / context from the original request.",
                        },
                    },
                    "required": ["context"],
                },
                handler=self._consult_enterprise_agent,
            ),
            ToolSpec(
                name="consult_workforce_skill_agent",
                description=(
                    "Delegate to the Workforce Skill specialist agent. It "
                    "will run the deterministic workforce-skill rule engine "
                    "and return a prioritized assessment."
                ),
                input_schema={
                    "type": "object",
                    "properties": {
                        "context": {
                            "type": "object",
                            "description": "WorkforceSkillContext fields (role, skills, certification_status, project_risk_level, metadata).",
                        },
                        "notes": {
                            "type": "string",
                            "description": "What you want the specialist to focus on / context from the original request.",
                        },
                    },
                    "required": ["context"],
                },
                handler=self._consult_workforce_agent,
            ),
        ]
        super().__init__(client=client, tools=tools)

    # ── tool handlers (delegate to specialist agents) ──────────────────────────

    def _consult_token_agent(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        context = tool_input.get("context") or {}
        notes = tool_input.get("notes", "")
        message = (
            "Evaluate this AI deployment for token-optimization issues.\n"
            f"Context: {json.dumps(context, default=str)}\n"
            f"Notes: {notes}"
        )
        result = self.token_agent.run(message)
        return {
            "specialist": self.token_agent.name,
            "report": result.final_text,
            "tool_calls": result.tool_calls,
        }

    def _consult_agent_tuning_agent(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        context = tool_input.get("context") or {}
        notes = tool_input.get("notes", "")
        message = (
            "Evaluate this AI agent configuration for agent-tuning issues.\n"
            f"Context: {json.dumps(context, default=str)}\n"
            f"Notes: {notes}"
        )
        result = self.agent_tuning_agent.run(message)
        return {
            "specialist": self.agent_tuning_agent.name,
            "report": result.final_text,
            "tool_calls": result.tool_calls,
        }

    def _consult_enterprise_agent(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        context = tool_input.get("context") or {}
        notes = tool_input.get("notes", "")
        message = (
            "Evaluate this enterprise automation context for enterprise-"
            "automation issues.\n"
            f"Context: {json.dumps(context, default=str)}\n"
            f"Notes: {notes}"
        )
        result = self.enterprise_agent.run(message)
        return {
            "specialist": self.enterprise_agent.name,
            "report": result.final_text,
            "tool_calls": result.tool_calls,
        }

    def _consult_workforce_agent(self, tool_input: dict[str, Any]) -> dict[str, Any]:
        context = tool_input.get("context") or {}
        notes = tool_input.get("notes", "")
        message = (
            "Evaluate this workforce/team context for workforce-skill "
            "readiness issues.\n"
            f"Context: {json.dumps(context, default=str)}\n"
            f"Notes: {notes}"
        )
        result = self.workforce_agent.run(message)
        return {
            "specialist": self.workforce_agent.name,
            "report": result.final_text,
            "tool_calls": result.tool_calls,
        }

    # ── top-level entry point ───────────────────────────────────────────────────

    def handle_evaluation_request(self, payload: dict[str, Any]) -> AgentRunResult:
        """Run a full Supervisor evaluation.

        ``payload``:
          request_text:       free-form description of the deployment / what to check.
          token_context:      optional dict of TokenUsageContext fields.
          agent_context:      optional dict of AgentTuningContext fields.
          enterprise_context: optional dict of EnterpriseAutomationContext fields.
          workforce_context:  optional dict of WorkforceSkillContext fields.
        """
        request_text = payload.get("request_text", "").strip()
        token_context = payload.get("token_context")
        agent_context = payload.get("agent_context")
        enterprise_context = payload.get("enterprise_context")
        workforce_context = payload.get("workforce_context")

        parts = []
        if request_text:
            parts.append(f"Request: {request_text}")
        if token_context:
            parts.append(f"Token usage context: {json.dumps(token_context, default=str)}")
        if agent_context:
            parts.append(f"Agent configuration context: {json.dumps(agent_context, default=str)}")
        if enterprise_context:
            parts.append(f"Enterprise automation context: {json.dumps(enterprise_context, default=str)}")
        if workforce_context:
            parts.append(f"Workforce skill context: {json.dumps(workforce_context, default=str)}")
        if not parts:
            parts.append(
                "Request: Run a general audit using all available token, "
                "agent, enterprise-automation, and workforce-skill rule "
                "sets with default/empty contexts."
            )

        user_message = "\n".join(parts)
        return self.run(user_message, max_turns=SUPERVISOR_MAX_TURNS)
