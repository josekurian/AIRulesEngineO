"""EnterpriseAutomationRuleSet — 100 universal enterprise agentic automation
governance rules (EAUTO-001..100 / URF-0360..0459).

Source catalog: "100 Enterprise Agentic Automation Rules". All 100 rules
share an identical condition shape (``automation.enabled`` AND
``enterprise.rule_{NNN:03d}.condition_detected``), so they are generated
programmatically from :data:`rules_engine.rulesets.enterprise.data.ENTERPRISE_AUTOMATION_RULES`.
"""
from __future__ import annotations
from typing import Callable
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.enterprise.context import EnterpriseAutomationContext
from rules_engine.rulesets.enterprise.data import ENTERPRISE_AUTOMATION_RULES

_SEVERITY_MAP = {
    "critical": Severity.CRITICAL,
    "warning": Severity.WARNING,
    "optimization": Severity.OPTIMIZATION,
    "info": Severity.INFO,
}


def _make_condition(rule_index: int) -> Callable[[EnterpriseAutomationContext], bool]:
    """Build the condition for EAUTO-{rule_index:03d}.

    Mirrors the URF condition::

        {"all": [
            {"fact": "automation.enabled", "operator": "equals", "value": true},
            {"fact": "enterprise.rule_{NNN}.condition_detected", "operator": "equals", "value": true}
        ]}
    """
    def _condition(ctx: EnterpriseAutomationContext) -> bool:
        return bool(ctx.automation_enabled) and ctx.is_triggered(rule_index)

    return _condition


@RuleSetRegistry.register
class EnterpriseAutomationRuleSet(BaseRuleSet):
    """100 universal enterprise agentic-automation governance rules."""

    ruleset_id = "enterprise-automation"
    ruleset_name = "Enterprise Agentic Automation Governance"
    provider = "universal"
    metadata = {
        "version": "3.0",
        "source_catalog": "100 Enterprise Agentic Automation Rules",
        "rule_count": 100,
    }

    def _build_rules(self) -> list[Rule]:
        rules: list[Rule] = []
        for entry in ENTERPRISE_AUTOMATION_RULES:
            idx = entry["rule_index"]
            nnn = f"{idx:03d}"
            governance = entry["governance"]
            remediation_hint = (
                f"remediation.immediate=['apply_enterprise_automation_optimization_{nnn}']; "
                "remediation.long_term=['add_policy_as_code_validation', "
                "'track_metrics_in_dashboard', 'review_thresholds_quarterly']"
            )
            compliance = ", ".join(governance["compliance_domain"])
            recommendation = (
                f"Apply enterprise automation optimization {nnn} "
                f"(apply_enterprise_automation_optimization_{nnn})."
            )
            if governance.get("approval_required"):
                recommendation += " Requires governance approval before applying."

            rules.append(
                Rule(
                    entry["id"],
                    entry["name"],
                    entry["description"],
                    _SEVERITY_MAP[entry["severity"]],
                    entry["category"],
                    _make_condition(idx),
                    RuleAction(
                        recommendation,
                        "",
                        remediation_hint,
                        f"compliance_domain: {compliance}",
                    ),
                    list(entry["tags"]),
                )
            )
        return rules
