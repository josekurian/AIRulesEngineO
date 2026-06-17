"""AgentTuningRuleSetRegistry — pre-populated registry for all agent tuning rule sets."""
from __future__ import annotations

# Import all providers to trigger @RuleSetRegistry.register decorators
from rules_engine.rulesets.agent.providers import (  # noqa: F401
    anthropic, openai, google, microsoft, aws, meta, mistral, cohere, xai, groq
)
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet


class AgentTuningRuleSetRegistry:
    """Convenience wrapper for agent tuning rule sets.
    IDs follow the "agent-{provider}" convention."""

    PROVIDER_IDS = [
        "agent-anthropic",
        "agent-openai",
        "agent-google",
        "agent-microsoft",
        "agent-aws",
        "agent-meta",
        "agent-mistral",
        "agent-cohere",
        "agent-xai",
        "agent-groq",
    ]

    @classmethod
    def get(cls, provider_or_id: str) -> BaseAgentTuningRuleSet:
        key = provider_or_id if provider_or_id.startswith("agent-") else f"agent-{provider_or_id}"
        return RuleSetRegistry.get(key)  # type: ignore[return-value]

    @classmethod
    def all(cls) -> list[BaseAgentTuningRuleSet]:
        return [cls.get(pid) for pid in cls.PROVIDER_IDS]  # type: ignore[return-value]

    @classmethod
    def for_providers(cls, *providers: str) -> list[BaseAgentTuningRuleSet]:
        return [cls.get(p) for p in providers]  # type: ignore[return-value]

    @classmethod
    def catalog(cls) -> str:
        lines = [f"{'RULESET ID':<30} {'PROVIDER':<15} {'RULES':>5}  NAME", "─" * 75]
        for pid in cls.PROVIDER_IDS:
            try:
                rs = cls.get(pid)
                lines.append(
                    f"{rs.ruleset_id:<30} {rs.provider:<15} {len(rs.rules):>5}  {rs.ruleset_name}"
                )
            except KeyError:
                lines.append(f"{pid:<30} {'?':<15} {'?':>5}  NOT REGISTERED")
        return "\n".join(lines)
