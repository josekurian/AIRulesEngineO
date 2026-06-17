"""
TokenRuleSetRegistry — pre-populated registry of all provider token rule sets.

Importing this module auto-registers all provider rule sets.
It also exposes convenience factory methods.
"""

from __future__ import annotations

# Import all providers to trigger @RuleSetRegistry.register decorators
from rules_engine.rulesets.token.providers import (  # noqa: F401
    anthropic,
    openai,
    google,
    microsoft,
    aws,
    cohere,
    xai,
    meta,
    mistral,
)
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.providers.anthropic import AnthropicTokenRuleSet
from rules_engine.rulesets.token.providers.aws import AWSTokenRuleSet
from rules_engine.rulesets.token.providers.cohere import CohereTokenRuleSet
from rules_engine.rulesets.token.providers.google import GoogleTokenRuleSet
from rules_engine.rulesets.token.providers.meta import MetaTokenRuleSet
from rules_engine.rulesets.token.providers.microsoft import MicrosoftTokenRuleSet
from rules_engine.rulesets.token.providers.mistral import MistralTokenRuleSet
from rules_engine.rulesets.token.providers.openai import OpenAITokenRuleSet
from rules_engine.rulesets.token.providers.xai import xAITokenRuleSet


class TokenRuleSetRegistry:
    """
    Convenience wrapper around RuleSetRegistry for token rule sets.

    All token rule set IDs follow the convention: "token-{provider}"
    """

    PROVIDER_IDS = [
        "token-anthropic",
        "token-openai",
        "token-google",
        "token-microsoft",
        "token-aws",
        "token-cohere",
        "token-xai",
        "token-meta",
        "token-mistral",
    ]
    PROVIDER_CLASSES = [
        AnthropicTokenRuleSet,
        OpenAITokenRuleSet,
        GoogleTokenRuleSet,
        MicrosoftTokenRuleSet,
        AWSTokenRuleSet,
        CohereTokenRuleSet,
        xAITokenRuleSet,
        MetaTokenRuleSet,
        MistralTokenRuleSet,
    ]

    @classmethod
    def ensure_registered(cls) -> None:
        for ruleset_class in cls.PROVIDER_CLASSES:
            if ruleset_class.ruleset_id not in RuleSetRegistry.all_ids():
                RuleSetRegistry.register(ruleset_class)

    @classmethod
    def get(cls, provider_or_id: str) -> BaseTokenRuleSet:
        """
        Retrieve a token rule set by provider name or full ruleset_id.

        Examples::
            TokenRuleSetRegistry.get("anthropic")
            TokenRuleSetRegistry.get("token-anthropic")
        """
        cls.ensure_registered()
        key = provider_or_id if provider_or_id.startswith("token-") else f"token-{provider_or_id}"
        return RuleSetRegistry.get(key)  # type: ignore[return-value]

    @classmethod
    def all(cls) -> list[BaseTokenRuleSet]:
        """Return instances of all registered token rule sets."""
        return [cls.get(pid) for pid in cls.PROVIDER_IDS]  # type: ignore[return-value]

    @classmethod
    def for_providers(cls, *providers: str) -> list[BaseTokenRuleSet]:
        """Return token rule sets for the specified providers."""
        return [cls.get(p) for p in providers]  # type: ignore[return-value]

    @classmethod
    def catalog(cls) -> str:
        lines = [f"{'RULESET ID':<30} {'PROVIDER':<15} {'RULES':>5}  NAME"]
        lines.append("─" * 70)
        for pid in cls.PROVIDER_IDS:
            try:
                rs = cls.get(pid)
                lines.append(
                    f"{rs.ruleset_id:<30} {rs.provider:<15} {len(rs.rules):>5}  {rs.ruleset_name}"
                )
            except KeyError:
                lines.append(f"{pid:<30} {'?':<15} {'?':>5}  NOT REGISTERED")
        return "\n".join(lines)
