"""Abstract base class for deterministic rulesets."""

from __future__ import annotations

import abc
from typing import Any

from rules_engine.core.result import RuleEvaluationError, RuleSetResult, RuleViolation
from rules_engine.core.rule import Rule, Severity


class BaseRuleSet(abc.ABC):
    """Base class for all deterministic rulesets."""

    ruleset_id: str = ""
    ruleset_name: str = ""
    provider: str = "*"
    metadata: dict[str, Any] = {}

    def __init__(self) -> None:
        self._rules: list[Rule] = self._build_rules()

    @abc.abstractmethod
    def _build_rules(self) -> list[Rule]:
        """Return the rules owned by this ruleset."""
        ...

    def evaluate(self, context: Any) -> RuleSetResult:
        """Evaluate all enabled rules against ``context``."""
        violations: list[RuleViolation] = []
        errors: list[RuleEvaluationError] = []
        passed = 0

        for rule in self._rules:
            if not rule.enabled:
                continue

            violated, error = rule.evaluate_with_error(context)
            if error is not None:
                errors.append(
                    RuleEvaluationError(
                        rule_id=rule.id,
                        rule_name=rule.name,
                        error_type=type(error).__name__,
                        message=str(error),
                        category=rule.category,
                    )
                )
                passed += 1
                continue

            if violated:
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
            metadata=dict(self.metadata),
            errors=errors,
        )

    @property
    def rules(self) -> list[Rule]:
        return list(self._rules)

    def get_rule(self, rule_id: str) -> Rule | None:
        return next((rule for rule in self._rules if rule.id == rule_id), None)

    def disable_rule(self, rule_id: str) -> None:
        self._set_rule_enabled(rule_id, False)

    def enable_rule(self, rule_id: str) -> None:
        self._set_rule_enabled(rule_id, True)

    def _set_rule_enabled(self, rule_id: str, enabled: bool) -> None:
        rule = self.get_rule(rule_id)
        if rule is None:
            raise KeyError(f"Rule {rule_id!r} not found in {self.ruleset_id}")
        rule.enabled = enabled

    def rules_by_severity(self, severity: Severity) -> list[Rule]:
        return [rule for rule in self._rules if rule.severity == severity]

    def rules_by_category(self, category: str) -> list[Rule]:
        return [rule for rule in self._rules if rule.category == category]

    def rules_by_tag(self, tag: str) -> list[Rule]:
        return [rule for rule in self._rules if tag in rule.tags]

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.ruleset_id!r}, rules={len(self._rules)})"

