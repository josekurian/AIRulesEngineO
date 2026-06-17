"""Declarative URF evaluator — Phase 6.

This module is a **second, declarative evaluation engine** that runs
*alongside* the existing Python-lambda ``RulesEngine``
(``rules_engine.core.engine``), per
``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` §6 and the architecture note in
§7. It does **not** replace the existing engine — that remains the source of
truth (~2.4M rules/sec, 99.4% test coverage). This module instead lets
external tools/services that only understand the portable
``universal_rules.json`` (URF) format evaluate the same rules without
embedding Python.

It implements the 6-step execution pattern (plan §6):

1. **Load** — :func:`load_catalog` / :class:`URFCatalog`
2. **Filter** — :meth:`URFCatalog.filter` (provider / enabled / rule_type /
   severity / category / tags)
3. **Evaluate condition** — :func:`evaluate_condition` against a flat facts
   dict (see ``rules_engine.core.facts``)
4. **THEN actions interpreter** — :func:`run_then_actions`
5. **ELSE actions interpreter** — :func:`run_else_actions`
6. **Persist findings/audit log** — :class:`URFEvaluationResult` /
   :meth:`URFEvaluationResult.to_dict` (caller decides where to write this)

Operator semantics mirror the original ``rules_engine.rulesets.*`` Python
lambdas exactly (see ``rules_engine.tools.condition_translations`` for the
rule-by-rule translation notes), and any evaluation error is swallowed and
treated as "condition not met" — matching ``Rule.evaluate``'s
``except Exception: return False``.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable, Optional, Union

from rules_engine.core.urf import (
    Action,
    ConditionGroup,
    ConditionLeaf,
    UniversalRule,
    UniversalRuleCatalog,
)

ConditionItem = Union[ConditionLeaf, ConditionGroup]

#: Sentinel distinguishing "fact not present in the facts dict" from a
#: present-but-falsy value (``0``, ``""``, ``False``, ``None``).
_MISSING = object()

#: Default location of the generated catalog (see
#: ``rules_engine/tools/generate_urf_catalog.py``).
DEFAULT_CATALOG_PATH = (
    Path(__file__).resolve().parents[2] / "docs" / "tuning" / "rules" / "latest" / "universal_rules.json"
)


# ──────────────────────────────────────────────────────────────────────────
#  Step 3: condition evaluation
# ──────────────────────────────────────────────────────────────────────────


def _eval_leaf(leaf: ConditionLeaf, facts: dict[str, Any]) -> bool:
    value = facts.get(leaf.fact, _MISSING)
    expected = leaf.value
    op = leaf.operator

    if op == "equals":
        return value == expected
    if op == "not_equals":
        return value != expected
    if op == "greater_than":
        return value is not _MISSING and value > expected
    if op == "greater_than_or_equal":
        return value is not _MISSING and value >= expected
    if op == "less_than":
        return value is not _MISSING and value < expected
    if op == "less_than_or_equal":
        return value is not _MISSING and value <= expected
    if op == "in":
        return value is not _MISSING and value in expected
    if op == "not_in":
        return value is _MISSING or value not in expected
    if op == "is_true":
        return value is not _MISSING and bool(value) is True
    if op == "is_false_or_missing":
        return value is _MISSING or not bool(value)
    if op == "contains":
        return value is not _MISSING and expected in value
    if op == "not_contains":
        return value is _MISSING or expected not in value
    if op == "contains_any":
        return value is not _MISSING and any(item in value for item in expected)
    if op == "not_contains_any":
        return value is _MISSING or not any(item in value for item in expected)

    raise ValueError(f"Unsupported URF operator: {op!r}")


def evaluate_condition(condition: Union[ConditionItem, dict], facts: dict[str, Any]) -> bool:
    """Recursively evaluate a URF ``condition`` tree against a flat facts dict.

    ``condition`` may be a :class:`ConditionGroup` / :class:`ConditionLeaf`
    (as found on a loaded :class:`UniversalRule`) or a raw ``dict`` (e.g.
    ``{"all": [...]}``), which will be validated into the appropriate model
    first.
    """
    if isinstance(condition, dict):
        condition = ConditionGroup.model_validate(condition)

    if isinstance(condition, ConditionGroup):
        if condition.all is not None:
            return all(evaluate_condition(item, facts) for item in condition.all)
        if condition.any is not None:
            return any(evaluate_condition(item, facts) for item in condition.any)
        # An empty/degenerate group (`{}`) is vacuously true, mirroring
        # Python's `all([]) is True`.
        return True

    if isinstance(condition, ConditionLeaf):
        return _eval_leaf(condition, facts)

    raise TypeError(f"Unsupported condition node type: {type(condition)!r}")


def evaluate_rule(rule: UniversalRule, facts: dict[str, Any]) -> bool:
    """Return ``True`` if *rule* is violated for *facts*.

    Any exception during evaluation (e.g. a missing/mistyped fact) is
    swallowed and treated as "not violated", matching
    ``rules_engine.core.rule.Rule.evaluate``.
    """
    if not rule.enabled:
        return False
    try:
        return evaluate_condition(rule.condition, facts)
    except Exception:
        return False


# ──────────────────────────────────────────────────────────────────────────
#  Step 1 & 2: load + filter
# ──────────────────────────────────────────────────────────────────────────


def load_catalog(path: Optional[Union[str, Path]] = None) -> UniversalRuleCatalog:
    """Load ``universal_rules.json`` (or *path*) into a :class:`UniversalRuleCatalog`."""
    catalog_path = Path(path) if path is not None else DEFAULT_CATALOG_PATH
    data = json.loads(catalog_path.read_text())
    return UniversalRuleCatalog.model_validate(data)


class URFCatalog:
    """In-memory, filterable view over a :class:`UniversalRuleCatalog`."""

    def __init__(self, catalog: UniversalRuleCatalog):
        self._catalog = catalog

    @classmethod
    def load(cls, path: Optional[Union[str, Path]] = None) -> "URFCatalog":
        return cls(load_catalog(path))

    @property
    def catalog(self) -> UniversalRuleCatalog:
        return self._catalog

    @property
    def rules(self) -> list[UniversalRule]:
        return list(self._catalog.rules)

    def __len__(self) -> int:
        return len(self._catalog.rules)

    def __iter__(self) -> Iterable[UniversalRule]:
        return iter(self._catalog.rules)

    def get(self, universal_rule_id: str) -> Optional[UniversalRule]:
        return next((r for r in self._catalog.rules if r.universal_rule_id == universal_rule_id), None)

    def get_by_source_id(self, source_rule_id: str, provider: Optional[str] = None) -> list[UniversalRule]:
        return [
            r
            for r in self._catalog.rules
            if r.source_rule_id == source_rule_id and (provider is None or r.provider == provider)
        ]

    def filter(
        self,
        *,
        provider: Optional[str] = None,
        rule_type: Optional[str] = None,
        enabled: Optional[bool] = True,
        severity: Optional[Union[str, Iterable[str]]] = None,
        category: Optional[Union[str, Iterable[str]]] = None,
        tags: Optional[Iterable[str]] = None,
    ) -> list[UniversalRule]:
        """Filter rules (step 2 of the 6-step execution pattern, plan §6).

        - ``provider``: match exact provider, or ``"*"``-provider (universal)
          rules are included whenever a concrete provider is requested.
        - ``rule_type``: ``"token"`` or ``"agent"``.
        - ``enabled``: defaults to ``True`` (only enabled rules). Pass
          ``None`` to include disabled rules too.
        - ``severity`` / ``category``: a single value or an iterable of
          allowed values.
        - ``tags``: rule must have at least one matching tag.
        """
        severities = _as_set(severity)
        categories = _as_set(category)
        tag_set = set(tags) if tags is not None else None

        result = []
        for rule in self._catalog.rules:
            if enabled is not None and rule.enabled != enabled:
                continue
            if rule_type is not None and rule.rule_type != rule_type:
                continue
            if provider is not None and rule.provider not in (provider, "*"):
                continue
            if severities is not None and rule.severity not in severities:
                continue
            if categories is not None and rule.category not in categories:
                continue
            if tag_set is not None and not (tag_set & set(rule.tags)):
                continue
            result.append(rule)
        return result


def _as_set(value: Optional[Union[str, Iterable[str]]]) -> Optional[set[str]]:
    if value is None:
        return None
    if isinstance(value, str):
        return {value}
    return set(value)


# ──────────────────────────────────────────────────────────────────────────
#  Steps 4 & 5: THEN / ELSE action interpreters
# ──────────────────────────────────────────────────────────────────────────


def run_then_actions(rule: UniversalRule) -> list[dict[str, Any]]:
    """Interpret ``rule.then_actions`` for a violated rule (step 4).

    Returns a list of plain-dict "effects" — ``emit_finding``,
    ``recommend_remediation`` (with the matching :class:`RemediationItem`
    inlined), and ``tag_run``.
    """
    effects: list[dict[str, Any]] = []
    for action in rule.then_actions:
        effects.append(_interpret_action(rule, action))
    return effects


def run_else_actions(rule: UniversalRule) -> list[dict[str, Any]]:
    """Interpret ``rule.else_actions`` for a non-violated rule (step 5)."""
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
        # Forward-compatible: pass through any extra fields verbatim.
        effect.update(action.model_dump(exclude={"type"}, exclude_none=True))

    return effect


# ──────────────────────────────────────────────────────────────────────────
#  Findings / evaluation result
# ──────────────────────────────────────────────────────────────────────────


@dataclass
class URFFinding:
    """A single violated rule's evaluation outcome."""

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
    """Result of evaluating a (filtered) set of URF rules against one facts dict."""

    findings: list[URFFinding] = field(default_factory=list)
    passed_count: int = 0
    total_count: int = 0

    @property
    def violation_count(self) -> int:
        return len(self.findings)

    @property
    def score(self) -> float:
        """0-100 score: percentage of evaluated rules that did *not* fire."""
        if self.total_count == 0:
            return 100.0
        return round(100.0 * self.passed_count / self.total_count, 2)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_count": self.total_count,
            "passed_count": self.passed_count,
            "violation_count": self.violation_count,
            "score": self.score,
            "findings": [f.as_dict() for f in self.findings],
        }


def evaluate(
    rules: Union[URFCatalog, Iterable[UniversalRule]],
    facts: dict[str, Any],
    **filter_kwargs: Any,
) -> URFEvaluationResult:
    """Run the full 6-step pattern (steps 2-5) over *rules* for one facts dict.

    ``rules`` may be a :class:`URFCatalog` (in which case ``filter_kwargs``
    are forwarded to :meth:`URFCatalog.filter`) or any iterable of
    :class:`UniversalRule`.
    """
    if isinstance(rules, URFCatalog):
        rule_list = rules.filter(**filter_kwargs)
    else:
        rule_list = list(rules)

    findings: list[URFFinding] = []
    passed = 0

    for rule in rule_list:
        if evaluate_rule(rule, facts):
            findings.append(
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
            passed += 1
            run_else_actions(rule)  # interpreted for parity; result not persisted

    return URFEvaluationResult(findings=findings, passed_count=passed, total_count=len(rule_list))
