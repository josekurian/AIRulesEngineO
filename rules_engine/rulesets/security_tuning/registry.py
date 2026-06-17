"""SecurityTuningRuleSetRegistry convenience wrapper."""
from __future__ import annotations

from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.security_tuning.ruleset import SecurityTuningRuleSet  # noqa: F401


class SecurityTuningRuleSetRegistry:
    """Access helpers for the security-tuning rule set."""

    RULESET_IDS = [
        "security-tuning",
    ]

    @classmethod
    def ensure_registered(cls) -> None:
        if SecurityTuningRuleSet.ruleset_id not in RuleSetRegistry.all_ids():
            RuleSetRegistry.register(SecurityTuningRuleSet)

    @classmethod
    def get(cls, ruleset_id: str = "security-tuning") -> SecurityTuningRuleSet:
        cls.ensure_registered()
        return RuleSetRegistry.get(ruleset_id)  # type: ignore[return-value]

    @classmethod
    def all(cls) -> list[SecurityTuningRuleSet]:
        return [cls.get(rid) for rid in cls.RULESET_IDS]  # type: ignore[return-value]

    @classmethod
    def catalog(cls) -> str:
        lines = [f"{'RULESET ID':<25} {'PROVIDER':<12} {'RULES':>5}  NAME", "-" * 70]
        for rid in cls.RULESET_IDS:
            try:
                rs = cls.get(rid)
                lines.append(
                    f"{rs.ruleset_id:<25} {rs.provider:<12} {len(rs.rules):>5}  {rs.ruleset_name}"
                )
            except KeyError:
                lines.append(f"{rid:<25} {'?':<12} {'?':>5}  NOT REGISTERED")
        return "\n".join(lines)
