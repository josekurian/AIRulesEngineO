"""
RulesEngine — Robust, scalable rules evaluation framework.

Quick start:
    from rules_engine import RulesEngine
    from rules_engine.rulesets.token import TokenRuleSetRegistry
    from rules_engine.rulesets.token.context import TokenUsageContext

    engine = RulesEngine()
    engine.register_ruleset(TokenRuleSetRegistry.get("anthropic"))

    ctx = TokenUsageContext(provider="anthropic", model="claude-sonnet-4-6",
                            input_tokens=5000, output_tokens=2000)
    report = engine.evaluate(ctx)
    print(report.summary())
"""

from rules_engine.core.engine import RulesEngine
from rules_engine.core.rule import Rule, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.result import RuleViolation, RuleSetResult, EngineReport
from rules_engine.core.registry import RuleSetRegistry

__all__ = [
    "RulesEngine",
    "Rule",
    "Severity",
    "BaseRuleSet",
    "RuleViolation",
    "RuleSetResult",
    "EngineReport",
    "RuleSetRegistry",
]
