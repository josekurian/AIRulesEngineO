"""
Token RuleSet package.

Exports:
  TokenUsageContext   — context dataclass for token evaluation
  BaseTokenRuleSet    — base class for all provider token rule sets
  TokenRuleSetRegistry — pre-populated registry of all provider token rule sets

Quick start::

    from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext

    ctx = TokenUsageContext(
        provider="openai",
        model="gpt-4.1",
        input_tokens=12000,
        output_tokens=3000,
        prompt_caching_enabled=False,
        batch_processing=False,
    )

    ruleset = TokenRuleSetRegistry.get("token-openai")
    result = ruleset.evaluate(ctx)
    print(result.summary())
"""

from rules_engine.rulesets.token.context import TokenUsageContext, ApplicationType
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.token_registry import TokenRuleSetRegistry

__all__ = [
    "TokenUsageContext",
    "ApplicationType",
    "BaseTokenRuleSet",
    "TokenRuleSetRegistry",
]
