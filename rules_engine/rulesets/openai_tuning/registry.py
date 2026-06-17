"""OpenAITuningRuleSetRegistry convenience wrapper."""
from __future__ import annotations

from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.openai_tuning.ruleset import OpenAITuningRuleSet  # noqa: F401


class OpenAITuningRuleSetRegistry:
    """Convenience wrapper for the OpenAI tuning rule set."""

    RULESET_IDS = [
        "openai-tuning",
    ]

    @classmethod
    def ensure_registered(cls) -> None:
        if OpenAITuningRuleSet.ruleset_id not in RuleSetRegistry.all_ids():
            RuleSetRegistry.register(OpenAITuningRuleSet)

    @classmethod
    def get(cls, ruleset_id: str = "openai-tuning") -> OpenAITuningRuleSet:
        cls.ensure_registered()
        return RuleSetRegistry.get(ruleset_id)  # type: ignore[return-value]

    @classmethod
    def all(cls) -> list[OpenAITuningRuleSet]:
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

