"""Persistent metadata patches and clones for deterministic Python rulesets."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from rules_engine.core.rule import Rule, RuleAction, Severity

OVERRIDES_FILE = Path(__file__).resolve().parents[2] / "rule_overrides.json"
_store: dict[str, Any] = {}


def patch_rule(ruleset_id: str, rule_id: str, fields: dict[str, Any]) -> None:
    ruleset = _ruleset_store(ruleset_id)
    ruleset["patches"][rule_id] = fields
    _save()


def add_clone(ruleset_id: str, clone: dict[str, Any]) -> None:
    ruleset = _ruleset_store(ruleset_id)
    ruleset["clones"] = [item for item in ruleset["clones"] if item.get("id") != clone["id"]]
    ruleset["clones"].append(clone)
    _save()


def delete_override(ruleset_id: str, rule_id: str) -> bool:
    _load()
    ruleset = _store.get(ruleset_id, {})
    removed = False
    if rule_id in ruleset.get("patches", {}):
        del ruleset["patches"][rule_id]
        removed = True
    before = len(ruleset.get("clones", []))
    ruleset["clones"] = [item for item in ruleset.get("clones", []) if item.get("id") != rule_id]
    if len(ruleset.get("clones", [])) != before:
        removed = True
    if removed:
        _save()
    return removed


def list_overrides(ruleset_id: str) -> dict[str, Any]:
    _load()
    return _store.get(ruleset_id, {"patches": {}, "clones": []})


def apply_overrides(ruleset_id: str, base_rules: list[Rule]) -> list[Rule]:
    _load()
    ruleset = _store.get(ruleset_id, {})
    patches = ruleset.get("patches", {})
    clones = ruleset.get("clones", [])

    result: list[Rule] = []
    for rule in base_rules:
        patch = patches.get(rule.id)
        result.append(_patched_rule(rule, patch) if patch else rule)

    base_map = {rule.id: rule for rule in base_rules}
    for clone in clones:
        source = base_map.get(clone.get("based_on", ""))
        if source is not None:
            result.append(_clone_rule(source, clone))
    return result


def _patched_rule(rule: Rule, patch: dict[str, Any]) -> Rule:
    return Rule(
        id=rule.id,
        name=patch.get("name", rule.name),
        description=patch.get("description", rule.description),
        severity=Severity(patch.get("severity", rule.severity.value)),
        category=patch.get("category", rule.category),
        condition=rule.condition,
        action=RuleAction(
            recommendation=patch.get("recommendation", rule.action.recommendation),
            estimated_savings=patch.get("estimated_savings", rule.action.estimated_savings),
            implementation_hint=patch.get("implementation_hint", rule.action.implementation_hint),
            documentation_url=patch.get("documentation_url", rule.action.documentation_url),
        ),
        tags=patch.get("tags", rule.tags),
        enabled=patch.get("enabled", rule.enabled),
    )


def _clone_rule(source: Rule, clone: dict[str, Any]) -> Rule:
    return Rule(
        id=clone["id"],
        name=clone.get("name", f"{source.name} (clone)"),
        description=clone.get("description", source.description),
        severity=Severity(clone.get("severity", source.severity.value)),
        category=clone.get("category", source.category),
        condition=source.condition,
        action=RuleAction(
            recommendation=clone.get("recommendation", source.action.recommendation),
            estimated_savings=clone.get("estimated_savings", source.action.estimated_savings),
            implementation_hint=clone.get("implementation_hint", source.action.implementation_hint),
            documentation_url=clone.get("documentation_url", source.action.documentation_url),
        ),
        tags=clone.get("tags", source.tags),
        enabled=clone.get("enabled", True),
    )


def _ruleset_store(ruleset_id: str) -> dict[str, Any]:
    _load()
    if ruleset_id not in _store:
        _store[ruleset_id] = {"patches": {}, "clones": []}
    _store[ruleset_id].setdefault("patches", {})
    _store[ruleset_id].setdefault("clones", [])
    return _store[ruleset_id]


def _load() -> None:
    global _store
    if not OVERRIDES_FILE.exists():
        _store = {}
        return
    try:
        _store = json.loads(OVERRIDES_FILE.read_text())
    except (OSError, json.JSONDecodeError):
        _store = {}


def _save() -> None:
    OVERRIDES_FILE.write_text(json.dumps(_store, indent=2, sort_keys=True))
