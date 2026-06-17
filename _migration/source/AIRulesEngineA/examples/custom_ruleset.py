"""
Custom rule set — how to extend the engine with a new rule set type.

This example shows:
  1. Creating a new rule set type (CostBudgetRuleSet) beyond token rules
  2. Defining a matching context dataclass
  3. Registering it and evaluating

Run:
    python examples/custom_ruleset.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from dataclasses import dataclass
from rules_engine import RulesEngine, RuleSetRegistry
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet


# ── 1. Define a new context type ─────────────────────────────────────────────

@dataclass
class CostBudgetContext:
    """Context for cost/budget governance rules."""
    daily_spend_usd: float = 0.0
    monthly_budget_usd: float = 0.0
    budget_alerts_configured: bool = False
    cost_tags_applied: bool = False
    team: str = ""
    environment: str = "production"


# ── 2. Create a new rule set ─────────────────────────────────────────────────

@RuleSetRegistry.register
class CostBudgetRuleSet(BaseRuleSet):
    """
    Cost & budget governance rules — applies to any AI provider.
    Demonstrates how to add a new rule set TYPE beyond token optimization.
    """

    ruleset_id = "cost-governance"
    ruleset_name = "Cost & Budget Governance"
    provider = "*"
    metadata = {"version": "1.0.0", "type": "cost"}

    def _build_rules(self) -> list[Rule]:
        return [
            Rule(
                id="COST-001",
                name="No budget alerts configured",
                description="Monthly budget exists but no automated alerts are set.",
                severity=Severity.CRITICAL,
                category="governance",
                condition=lambda ctx: (
                    ctx.monthly_budget_usd > 0 and not ctx.budget_alerts_configured
                ),
                action=RuleAction(
                    recommendation=(
                        "Configure budget alerts at 50%, 80%, and 100% of monthly budget "
                        "in your provider console or FinOps tool."
                    ),
                    estimated_savings="Prevents unplanned overspend",
                ),
                tags=["budget", "alerts"],
            ),
            Rule(
                id="COST-002",
                name="AI resources not tagged for cost allocation",
                description="Cost allocation tags are missing, making it impossible to attribute spend by team.",
                severity=Severity.WARNING,
                category="governance",
                condition=lambda ctx: not ctx.cost_tags_applied,
                action=RuleAction(
                    recommendation=(
                        "Apply cost-center and team tags to all AI API keys and deployments."
                    ),
                    estimated_savings="Enables 20–40% waste reduction through accurate team attribution",
                    implementation_hint='headers={"X-Cost-Center": "team-id"}',
                ),
                tags=["tagging", "finops"],
            ),
            Rule(
                id="COST-003",
                name="Daily spend approaching monthly budget",
                description="Current daily spend annualized exceeds 80% of the monthly budget.",
                severity=Severity.CRITICAL,
                category="spend",
                condition=lambda ctx: (
                    ctx.monthly_budget_usd > 0
                    and (ctx.daily_spend_usd * 30) > (ctx.monthly_budget_usd * 0.8)
                ),
                action=RuleAction(
                    recommendation=(
                        "Immediate token optimization required. "
                        "Enable batch processing and prompt caching to reduce spend."
                    ),
                    estimated_savings="50–70% through caching and batching",
                ),
                tags=["spend", "budget", "critical"],
            ),
        ]


# ── 3. Register and run ───────────────────────────────────────────────────────

def main() -> None:
    ctx = CostBudgetContext(
        daily_spend_usd=280.0,
        monthly_budget_usd=5_000.0,
        budget_alerts_configured=False,   # → COST-001
        cost_tags_applied=False,           # → COST-002
        team="ml-platform",
        environment="production",
    )

    engine = RulesEngine(name="governance-engine")
    engine.register_ruleset(RuleSetRegistry.get("cost-governance"))

    report = engine.evaluate(ctx, context_label="ML Platform — Cost Governance Audit")
    print(report.summary())

    # Show how the registry catalog looks
    print("\n── Registry Catalog ──")
    print(RuleSetRegistry.catalog())


if __name__ == "__main__":
    main()
