"""WorkforceSkillRuleSet — 100 universal AI workforce skill-readiness rules
(WRK-001..100 / URF-0460..0559).

Source catalog: "AI Roles Skills Matrix 2026". All 100 rules share an
identical condition shape (``employee.role == <Role>`` AND
``employee.skills.<skill_key> < <threshold>``), so they are generated
programmatically from :data:`rules_engine.rulesets.workforce.data.WORKFORCE_SKILL_RULES`.
"""
from __future__ import annotations
from typing import Callable
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.workforce.context import WorkforceSkillContext
from rules_engine.rulesets.workforce.data import WORKFORCE_SKILL_RULES

_SEVERITY_MAP = {
    "critical": Severity.CRITICAL,
    "warning": Severity.WARNING,
    "optimization": Severity.OPTIMIZATION,
    "info": Severity.INFO,
}


def _make_condition(role: str, skill_key: str, threshold: int) -> Callable[[WorkforceSkillContext], bool]:
    """Build the condition for a WRK-* rule.

    Mirrors the URF condition::

        {"all": [
            {"fact": "employee.role", "operator": "equals", "value": "<Role>"},
            {"fact": "employee.skills.<skill_key>", "operator": "less_than", "value": <threshold>}
        ]}
    """
    def _condition(ctx: WorkforceSkillContext) -> bool:
        return ctx.role == role and ctx.skill_score(skill_key) < threshold

    return _condition


@RuleSetRegistry.register
class WorkforceSkillRuleSet(BaseRuleSet):
    """100 universal AI workforce skill-readiness / role-competency rules."""

    ruleset_id = "workforce-skill"
    ruleset_name = "AI Workforce Skill Readiness"
    provider = "universal"
    metadata = {
        "version": "3.0",
        "source_catalog": "AI Roles Skills Matrix 2026",
        "rule_count": 100,
    }

    def _build_rules(self) -> list[Rule]:
        rules: list[Rule] = []
        for entry in WORKFORCE_SKILL_RULES:
            role = entry["role"]
            skill_key = entry["skill_key"]
            skill_label = entry["skill_label"]
            threshold = entry["threshold"]
            governance = entry["governance"]

            recommendation = (
                f"{role} requires a {skill_label} competency score >= {threshold}. "
                f"Assign '{skill_label} upskilling for {role}' training, require a "
                f"'{role} {skill_label} readiness' certification review, and restrict "
                "this person from production/high-risk project assignments until ready."
            )
            if governance.get("approval_required"):
                recommendation += " Requires governance approval review."

            implementation_hint = (
                f"remediation.immediate=['assign_{skill_key}_training', "
                "'schedule_certification_review', 'restrict_high_risk_assignment_until_ready']; "
                "remediation.long_term=['quarterly_skill_reassessment', "
                "'role_based_learning_path', 'manager_governance_review']"
            )
            compliance = ", ".join(governance["compliance_domain"])

            rules.append(
                Rule(
                    entry["id"],
                    entry["name"],
                    entry["description"],
                    _SEVERITY_MAP[entry["severity"]],
                    entry["category"],
                    _make_condition(role, skill_key, threshold),
                    RuleAction(
                        recommendation,
                        "",
                        implementation_hint,
                        f"compliance_domain: {compliance}",
                    ),
                    list(entry["tags"]),
                )
            )
        return rules
