"""Runtime rule overrides — patches and clones persisted to rule_overrides.json.

Patches modify existing rule metadata (name, description, severity, recommendation, etc.).
The Python condition callable is immutable from the UI; clones share their source rule's condition.
Changes survive server restarts via JSON persistence.
"""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any

from rules_engine.core.rule import Rule, RuleAction, Severity

OVERRIDES_FILE = Path(__file__).parent.parent / "rule_overrides.json"

# ── Internal state ────────────────────────────────────────────────────────────
# Structure:
# {
#   "<ruleset_id>": {
#     "patches": { "<rule_id>": { <field overrides> } },
#     "clones":  [ { "id": "...", "based_on": "...", <field overrides> } ]
#   }
# }
_store: dict[str, Any] = {}


def _load() -> None:
    global _store
    if OVERRIDES_FILE.exists():
        try:
            _store = json.loads(OVERRIDES_FILE.read_text())
        except Exception:
            _store = {}
    else:
        _store = {}


def _save() -> None:
    OVERRIDES_FILE.write_text(json.dumps(_store, indent=2))


def _rs(ruleset_id: str) -> dict:
    """Return (creating if absent) the dict for a ruleset."""
    _load()
    if ruleset_id not in _store:
        _store[ruleset_id] = {"patches": {}, "clones": []}
    _store[ruleset_id].setdefault("patches", {})
    _store[ruleset_id].setdefault("clones", [])
    return _store[ruleset_id]


# ── Public API ────────────────────────────────────────────────────────────────

def patch_rule(ruleset_id: str, rule_id: str, fields: dict) -> None:
    """Persist field overrides for an existing rule."""
    rs = _rs(ruleset_id)
    rs["patches"][rule_id] = fields
    _save()


def add_clone(ruleset_id: str, clone: dict) -> None:
    """Persist a new cloned rule (reuses source condition at eval time)."""
    rs = _rs(ruleset_id)
    # Replace if same id already exists
    rs["clones"] = [c for c in rs["clones"] if c.get("id") != clone["id"]]
    rs["clones"].append(clone)
    _save()


def delete_override(ruleset_id: str, rule_id: str) -> bool:
    """Remove a patch or clone. Returns True if something was removed."""
    _load()
    rs = _store.get(ruleset_id, {})
    removed = False
    if rule_id in rs.get("patches", {}):
        del rs["patches"][rule_id]
        removed = True
    before = len(rs.get("clones", []))
    rs["clones"] = [c for c in rs.get("clones", []) if c.get("id") != rule_id]
    if len(rs.get("clones", [])) < before:
        removed = True
    if removed:
        _save()
    return removed


def apply_overrides(ruleset_id: str, base_rules: list[Rule]) -> list[Rule]:
    """Return a new rule list with patches applied and clones appended."""
    _load()
    rs = _store.get(ruleset_id, {})
    patches = rs.get("patches", {})
    clones  = rs.get("clones", [])

    result: list[Rule] = []
    for rule in base_rules:
        p = patches.get(rule.id)
        if p:
            result.append(Rule(
                id=rule.id,
                name=p.get("name", rule.name),
                description=p.get("description", rule.description),
                severity=Severity(p.get("severity", rule.severity.value)),
                category=p.get("category", rule.category),
                condition=rule.condition,
                action=RuleAction(
                    recommendation=p.get("recommendation", rule.action.recommendation),
                    estimated_savings=p.get("estimated_savings", rule.action.estimated_savings),
                    implementation_hint=p.get("implementation_hint", rule.action.implementation_hint),
                    documentation_url=p.get("documentation_url", rule.action.documentation_url),
                ),
                tags=p.get("tags", rule.tags),
                enabled=p.get("enabled", rule.enabled),
            ))
        else:
            result.append(rule)

    # Append clones — reuse condition from their source rule
    rule_map = {r.id: r for r in base_rules}
    for clone in clones:
        source = rule_map.get(clone.get("based_on", ""))
        if not source:
            continue
        result.append(Rule(
            id=clone["id"],
            name=clone.get("name", source.name + " (clone)"),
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
        ))

    return result


def list_overrides(ruleset_id: str) -> dict:
    """Return raw override data for a ruleset."""
    _load()
    return _store.get(ruleset_id, {"patches": {}, "clones": []})
