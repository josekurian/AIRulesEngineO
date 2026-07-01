"""Small catalog diff utilities for URF migration and release checks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from rules_engine.catalogs.urf.catalog import URFCatalog
from rules_engine.catalogs.urf.schema import UniversalRule


TRACKED_FIELDS = (
    "source_rule_id",
    "name",
    "rule_type",
    "provider",
    "enabled",
    "priority",
    "severity",
    "category",
    "description",
    "condition",
    "then_actions",
    "else_actions",
    "remediation",
    "telemetry",
    "tags",
    "business_impact",
    "governance",
    "agent_scope",
    "runtime",
)


@dataclass(frozen=True)
class RuleChange:
    """A field-level change for one matching rule ID."""

    universal_rule_id: str
    field: str
    before: Any
    after: Any

    def as_dict(self) -> dict[str, Any]:
        return {
            "universal_rule_id": self.universal_rule_id,
            "field": self.field,
            "before": self.before,
            "after": self.after,
        }


@dataclass
class CatalogDiff:
    """Summary of differences between two URF catalogs."""

    added: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    changed: list[RuleChange] = field(default_factory=list)

    @property
    def has_changes(self) -> bool:
        return bool(self.added or self.removed or self.changed)

    def as_dict(self) -> dict[str, Any]:
        return {
            "added": self.added,
            "removed": self.removed,
            "changed": [change.as_dict() for change in self.changed],
        }


def diff_catalogs(before: URFCatalog, after: URFCatalog) -> CatalogDiff:
    """Return added, removed, and changed rules by universal rule ID."""
    before_by_id = {rule.universal_rule_id: rule for rule in before}
    after_by_id = {rule.universal_rule_id: rule for rule in after}

    diff = CatalogDiff(
        added=sorted(set(after_by_id) - set(before_by_id)),
        removed=sorted(set(before_by_id) - set(after_by_id)),
    )

    for rule_id in sorted(set(before_by_id) & set(after_by_id)):
        diff.changed.extend(_diff_rule(before_by_id[rule_id], after_by_id[rule_id]))

    return diff


def _diff_rule(before: UniversalRule, after: UniversalRule) -> list[RuleChange]:
    changes: list[RuleChange] = []
    before_data = before.model_dump(mode="json")
    after_data = after.model_dump(mode="json")

    for field_name in TRACKED_FIELDS:
        if before_data.get(field_name) != after_data.get(field_name):
            changes.append(
                RuleChange(
                    universal_rule_id=before.universal_rule_id,
                    field=field_name,
                    before=before_data.get(field_name),
                    after=after_data.get(field_name),
                )
            )

    return changes
