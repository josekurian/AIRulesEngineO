"""Guardrail checks for high-impact governance actions."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class GuardrailViolation(BaseModel):
    """One policy reason an action should be blocked or require approval."""

    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    severity: Literal["warning", "critical"]


class GuardrailDecision(BaseModel):
    """Decision returned by governance guardrail checks."""

    model_config = ConfigDict(extra="forbid")

    allowed: bool
    approval_required: bool
    violations: list[GuardrailViolation] = Field(default_factory=list)


class GuardrailPolicy:
    """Small policy engine for Phase 5 approval gates."""

    high_impact_actions = {
        "change_rule_severity",
        "disable_rule",
        "enable_automation",
        "apply_enterprise_remediation",
        "workforce_hr_recommendation",
    }

    def evaluate_action(self, action_type: str, payload: dict[str, Any]) -> GuardrailDecision:
        violations: list[GuardrailViolation] = []
        approval_required = action_type in self.high_impact_actions

        if action_type == "change_rule_severity":
            before = payload.get("before")
            after = payload.get("after")
            if before != after:
                approval_required = True
                violations.append(
                    GuardrailViolation(
                        code="severity_change_requires_approval",
                        message="Rule severity changes require human approval.",
                        severity="critical",
                    )
                )

        if action_type == "disable_rule":
            approval_required = True
            violations.append(
                GuardrailViolation(
                    code="disable_rule_requires_approval",
                    message="Disabling a rule requires human approval and audit context.",
                    severity="critical",
                )
            )

        if action_type == "enable_automation" and payload.get("risk_level") in {"high", "critical"}:
            approval_required = True
            violations.append(
                GuardrailViolation(
                    code="high_risk_automation_requires_approval",
                    message="High-risk automation cannot proceed without approval.",
                    severity="critical",
                )
            )

        if action_type == "workforce_hr_recommendation":
            approval_required = True
            violations.append(
                GuardrailViolation(
                    code="hr_impact_requires_review",
                    message="Workforce recommendations with HR impact require human review.",
                    severity="critical",
                )
            )

        return GuardrailDecision(
            allowed=not any(v.severity == "critical" for v in violations),
            approval_required=approval_required,
            violations=violations,
        )

