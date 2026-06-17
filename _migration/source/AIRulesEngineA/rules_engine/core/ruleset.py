"""
BaseRuleSet — abstract base class for all rule sets.

To create a new rule set type (e.g. SafetyRuleSet, ComplianceRuleSet):
  1. Subclass BaseRuleSet
  2. Define a matching context dataclass
  3. Populate self._rules in __init__
  4. Register with RuleSetRegistry

The engine calls ruleset.evaluate(context) and receives a RuleSetResult.
"""

from __future__ import annotations

import abc
from typing import Any

from rules_engine.core.rule import Rule, Severity
from rules_engine.core.result import RuleSetResult, RuleViolation


class BaseRuleSet(abc.ABC):
    """
    Abstract base for all rule sets.

    Subclasses must implement:
      - ``ruleset_id``  (class attribute)  unique kebab-case identifier
      - ``ruleset_name`` (class attribute)  human label
      - ``provider``  (class attribute)     e.g. "anthropic", "openai", "*"
      - ``_build_rules()``  returns the list of Rule objects for this set
    """

    ruleset_id: str = ""
    ruleset_name: str = ""
    provider: str = "*"
    # Optional free-form metadata (version, docs URL, etc.)
    metadata: dict[str, Any] = {}

    def __init__(self) -> None:
        self._rules: list[Rule] = self._build_rules()

    @abc.abstractmethod
    def _build_rules(self) -> list[Rule]:
        """Return the list of Rule objects for this rule set."""
        ...

    # ── Public API ────────────────────────────────────────────────────────────

    def evaluate(self, context: Any) -> RuleSetResult:
        """Evaluate all enabled rules against *context* and return a result."""
        violations: list[RuleViolation] = []
        passed = 0

        for rule in self._rules:
            if not rule.enabled:
                continue
            if rule.evaluate(context):
                violations.append(
                    RuleViolation(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        severity=rule.severity,
                        category=rule.category,
                        description=rule.description,
                        action=rule.action,
                        tags=rule.tags,
                    )
                )
            else:
                passed += 1

        return RuleSetResult(
            ruleset_id=self.ruleset_id,
            ruleset_name=self.ruleset_name,
            provider=self.provider,
            violations=violations,
            passed_count=passed,
            total_count=len(self._rules),
            metadata=self.metadata,
        )

    # ── Helpers ───────────────────────────────────────────────────────────────

    @property
    def rules(self) -> list[Rule]:
        return list(self._rules)

    def get_rule(self, rule_id: str) -> Rule | None:
        return next((r for r in self._rules if r.id == rule_id), None)

    def disable_rule(self, rule_id: str) -> None:
        for r in self._rules:
            if r.id == rule_id:
                object.__setattr__(r, "enabled", False)
                return
        raise KeyError(f"Rule {rule_id!r} not found in {self.ruleset_id}")

    def enable_rule(self, rule_id: str) -> None:
        for r in self._rules:
            if r.id == rule_id:
                object.__setattr__(r, "enabled", True)
                return
        raise KeyError(f"Rule {rule_id!r} not found in {self.ruleset_id}")

    def rules_by_severity(self, severity: Severity) -> list[Rule]:
        return [r for r in self._rules if r.severity == severity]

    def rules_by_category(self, category: str) -> list[Rule]:
        return [r for r in self._rules if r.category == category]

    def rules_by_tag(self, tag: str) -> list[Rule]:
        return [r for r in self._rules if tag in r.tags]

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}("
            f"id={self.ruleset_id!r}, rules={len(self._rules)})"
        )
