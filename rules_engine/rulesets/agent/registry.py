"""AgentTuningRuleSetRegistry — pre-populated registry for all agent tuning rule sets."""
from __future__ import annotations

# Import all providers to trigger @RuleSetRegistry.register decorators
from rules_engine.rulesets.agent.providers import (  # noqa: F401
    anthropic, openai, google, microsoft, aws, meta, mistral, cohere, xai, groq
)
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.anthropic import AnthropicAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.aws import AWSAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.cohere import CohereAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.google import GoogleAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.groq import GroqAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.meta import MetaAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.microsoft import MicrosoftAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.mistral import MistralAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.openai import OpenAIAgentTuningRuleSet
from rules_engine.rulesets.agent.providers.xai import XAIAgentTuningRuleSet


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
    PROVIDER_CLASSES = [
        AnthropicAgentTuningRuleSet,
        OpenAIAgentTuningRuleSet,
        GoogleAgentTuningRuleSet,
        MicrosoftAgentTuningRuleSet,
        AWSAgentTuningRuleSet,
        MetaAgentTuningRuleSet,
        MistralAgentTuningRuleSet,
        CohereAgentTuningRuleSet,
        XAIAgentTuningRuleSet,
        GroqAgentTuningRuleSet,
    ]

    @classmethod
    def ensure_registered(cls) -> None:
        for ruleset_class in cls.PROVIDER_CLASSES:
            if ruleset_class.ruleset_id not in RuleSetRegistry.all_ids():
                RuleSetRegistry.register(ruleset_class)

    @classmethod
    def get(cls, provider_or_id: str) -> BaseAgentTuningRuleSet:
        cls.ensure_registered()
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
