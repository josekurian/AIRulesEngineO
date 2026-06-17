"""Declarative evaluator for executable Universal Rule Format catalogs."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Iterable

from rules_engine.catalogs.urf.catalog import URFCatalog
from rules_engine.catalogs.urf.schema import Action, ConditionGroup, ConditionLeaf, UniversalRule

ConditionItem = ConditionLeaf | ConditionGroup
_MISSING = object()


def evaluate_condition(condition: ConditionItem | dict[str, Any], facts: dict[str, Any]) -> bool:
    """Evaluate a URF condition tree against a flat facts dictionary."""
    if isinstance(condition, dict):
        condition = ConditionGroup.model_validate(condition)

    if isinstance(condition, ConditionGroup):
        if condition.all is not None:
            return all(evaluate_condition(item, facts) for item in condition.all)
        if condition.any is not None:
            return any(evaluate_condition(item, facts) for item in condition.any)
        return True

    if isinstance(condition, ConditionLeaf):
        return _eval_leaf(condition, facts)

    raise TypeError(f"Unsupported condition node type: {type(condition)!r}")


def evaluate_rule(rule: UniversalRule, facts: dict[str, Any]) -> bool:
    """Return True when a URF rule is violated."""
    if not rule.enabled:
        return False
    try:
        return evaluate_condition(rule.condition, facts)
    except Exception:
        return False


def _eval_leaf(leaf: ConditionLeaf, facts: dict[str, Any]) -> bool:
    value = facts.get(leaf.fact, _MISSING)
    expected = leaf.value
    operator = leaf.operator

    if operator == "equals":
        return value == expected
    if operator == "not_equals":
        return value != expected
    if operator == "greater_than":
        return value is not _MISSING and value > expected
    if operator == "greater_than_or_equal":
        return value is not _MISSING and value >= expected
    if operator == "less_than":
        return value is not _MISSING and value < expected
    if operator == "less_than_or_equal":
        return value is not _MISSING and value <= expected
    if operator == "in":
        return value is not _MISSING and value in expected
    if operator == "not_in":
        return value is _MISSING or value not in expected
    if operator == "is_true":
        return value is not _MISSING and bool(value) is True
    if operator == "is_false_or_missing":
        return value is _MISSING or not bool(value)
    if operator == "contains":
        return value is not _MISSING and expected in value
    if operator == "not_contains":
        return value is _MISSING or expected not in value
    if operator == "contains_any":
        return value is not _MISSING and any(item in value for item in expected)
    if operator == "not_contains_any":
        return value is _MISSING or not any(item in value for item in expected)

    raise ValueError(f"Unsupported URF operator: {operator!r}")


@dataclass
class URFFinding:
    """A single violated URF rule."""

    universal_rule_id: str
    source_rule_id: str
    rule_type: str
    provider: str
    name: str
    severity: str
    category: str
    priority: int
    description: str
    effects: list[dict[str, Any]] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "universal_rule_id": self.universal_rule_id,
            "source_rule_id": self.source_rule_id,
            "rule_type": self.rule_type,
            "provider": self.provider,
            "name": self.name,
            "severity": self.severity,
            "category": self.category,
            "priority": self.priority,
            "description": self.description,
            "effects": self.effects,
            "tags": self.tags,
        }


@dataclass
class URFEvaluationResult:
    """Evaluation result for a filtered URF rule set."""

    findings: list[URFFinding] = field(default_factory=list)
    passed_count: int = 0
    total_count: int = 0

    @property
    def violation_count(self) -> int:
        return len(self.findings)

    @property
    def score(self) -> float:
        if self.total_count == 0:
            return 100.0
        return round(100.0 * self.passed_count / self.total_count, 2)

    def as_dict(self) -> dict[str, Any]:
        return {
            "total_count": self.total_count,
            "passed_count": self.passed_count,
            "violation_count": self.violation_count,
            "score": self.score,
            "findings": [finding.as_dict() for finding in self.findings],
        }

    def to_dict(self) -> dict[str, Any]:
        return self.as_dict()


def evaluate(
    rules: URFCatalog | Iterable[UniversalRule],
    facts: dict[str, Any],
    **filter_kwargs: Any,
) -> URFEvaluationResult:
    """Evaluate URF rules against facts and return findings plus pass counts."""
    selected_rules = rules.filter(**filter_kwargs) if isinstance(rules, URFCatalog) else list(rules)

    result = URFEvaluationResult(total_count=len(selected_rules))
    for rule in selected_rules:
        if evaluate_rule(rule, facts):
            result.findings.append(
                URFFinding(
                    universal_rule_id=rule.universal_rule_id,
                    source_rule_id=rule.source_rule_id,
                    rule_type=rule.rule_type,
                    provider=rule.provider,
                    name=rule.name,
                    severity=rule.severity,
                    category=rule.category,
                    priority=rule.priority,
                    description=rule.description,
                    effects=run_then_actions(rule),
                    tags=list(rule.tags),
                )
            )
        else:
            result.passed_count += 1
            run_else_actions(rule)

    return result


def run_then_actions(rule: UniversalRule) -> list[dict[str, Any]]:
    return [_interpret_action(rule, action) for action in rule.then_actions]


def run_else_actions(rule: UniversalRule) -> list[dict[str, Any]]:
    return [_interpret_action(rule, action) for action in rule.else_actions]


def _interpret_action(rule: UniversalRule, action: Action) -> dict[str, Any]:
    effect: dict[str, Any] = {"type": action.type, "universal_rule_id": rule.universal_rule_id}

    if action.type == "emit_finding":
        effect.update(
            severity=action.severity or rule.severity,
            message=action.message or rule.description,
            category=rule.category,
            source_rule_id=rule.source_rule_id,
        )
    elif action.type == "recommend_remediation":
        effect["action"] = action.action
        if rule.remediation:
            effect["remediation"] = rule.remediation[0].model_dump()
    elif action.type == "tag_run":
        effect["tags"] = action.tags or list(rule.tags)
    elif action.type == "continue":
        effect["message"] = action.message
    else:
        effect.update(action.model_dump(exclude={"type"}, exclude_none=True))

    return effect

