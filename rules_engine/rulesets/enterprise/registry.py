"""EnterpriseAutomationRuleSetRegistry — convenience wrapper for the
enterprise-automation rule set.

Mirrors the ``AgentTuningRuleSetRegistry`` / ``TokenRuleSetRegistry`` wrapper
pattern, but this domain has a single universal rule set (no per-provider
variants).
"""
from __future__ import annotations

# Import to trigger the @RuleSetRegistry.register decorator.
from rules_engine.rulesets.enterprise.ruleset import EnterpriseAutomationRuleSet  # noqa: F401
from rules_engine.core.registry import RuleSetRegistry


class EnterpriseAutomationRuleSetRegistry:
    """Convenience wrapper for the enterprise-automation rule set."""

    RULESET_IDS = [
        "enterprise-automation",
    ]

    @classmethod
    def ensure_registered(cls) -> None:
        if EnterpriseAutomationRuleSet.ruleset_id not in RuleSetRegistry.all_ids():
            RuleSetRegistry.register(EnterpriseAutomationRuleSet)

    @classmethod
    def get(cls, ruleset_id: str = "enterprise-automation") -> EnterpriseAutomationRuleSet:
        cls.ensure_registered()
        return RuleSetRegistry.get(ruleset_id)  # type: ignore[return-value]

    @classmethod
    def all(cls) -> list[EnterpriseAutomationRuleSet]:
        return [cls.get(rid) for rid in cls.RULESET_IDS]  # type: ignore[return-value]

    @classmethod
    def catalog(cls) -> str:
        lines = [f"{'RULESET ID':<25} {'PROVIDER':<12} {'RULES':>5}  NAME", "─" * 70]
        for rid in cls.RULESET_IDS:
            try:
                rs = cls.get(rid)
                lines.append(
                    f"{rs.ruleset_id:<25} {rs.provider:<12} {len(rs.rules):>5}  {rs.ruleset_name}"
                )
            except KeyError:
                lines.append(f"{rid:<25} {'?':<12} {'?':>5}  NOT REGISTERED")
        return "\n".join(lines)
