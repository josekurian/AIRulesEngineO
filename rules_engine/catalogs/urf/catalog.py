"""Catalog loading, validation, filtering, and statistics for URF."""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from pydantic import ValidationError

from rules_engine.catalogs.urf.schema import UniversalRule, UniversalRuleCatalog


DEFAULT_CATALOG_PATH = (
    Path(__file__).resolve().parents[3] / "catalogs" / "urf" / "universal_rules.json"
)


@dataclass(frozen=True)
class CatalogStats:
    """Basic catalog metrics for inventory and health checks."""

    rule_count: int
    enabled_count: int
    disabled_count: int
    by_type: dict[str, int]
    by_provider: dict[str, int]
    by_severity: dict[str, int]
    by_operator: dict[str, int]

    def as_dict(self) -> dict[str, object]:
        return {
            "rule_count": self.rule_count,
            "enabled_count": self.enabled_count,
            "disabled_count": self.disabled_count,
            "by_type": self.by_type,
            "by_provider": self.by_provider,
            "by_severity": self.by_severity,
            "by_operator": self.by_operator,
        }


def load_catalog(path: str | Path | None = None) -> UniversalRuleCatalog:
    """Load and strictly validate a URF catalog file."""
    catalog_path = Path(path) if path is not None else DEFAULT_CATALOG_PATH
    data = json.loads(catalog_path.read_text())
    return UniversalRuleCatalog.model_validate(data)


def validate_catalog_file(path: str | Path) -> tuple[bool, list[str]]:
    """Validate a catalog file and return errors instead of raising."""
    try:
        load_catalog(path)
    except (OSError, json.JSONDecodeError, ValidationError, ValueError) as exc:
        return False, [str(exc)]
    return True, []


class URFCatalog:
    """In-memory, filterable view over a validated URF catalog."""

    def __init__(self, catalog: UniversalRuleCatalog, *, source_path: str | Path | None = None):
        self._catalog = catalog
        self.source_path = Path(source_path) if source_path is not None else None

    @classmethod
    def load(cls, path: str | Path | None = None) -> "URFCatalog":
        catalog_path = Path(path) if path is not None else DEFAULT_CATALOG_PATH
        return cls(load_catalog(catalog_path), source_path=catalog_path)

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

    def get(self, universal_rule_id: str) -> UniversalRule | None:
        return next(
            (rule for rule in self._catalog.rules if rule.universal_rule_id == universal_rule_id),
            None,
        )

    def get_by_source_id(self, source_rule_id: str, provider: str | None = None) -> list[UniversalRule]:
        return [
            rule
            for rule in self._catalog.rules
            if rule.source_rule_id == source_rule_id
            and (provider is None or rule.provider == provider)
        ]

    def filter(
        self,
        *,
        provider: str | None = None,
        rule_type: str | None = None,
        enabled: bool | None = True,
        severity: str | Iterable[str] | None = None,
        category: str | Iterable[str] | None = None,
        tags: Iterable[str] | None = None,
    ) -> list[UniversalRule]:
        severities = _as_set(severity)
        categories = _as_set(category)
        tag_set = set(tags) if tags is not None else None

        result = []
        for rule in self._catalog.rules:
            if enabled is not None and rule.enabled != enabled:
                continue
            if rule_type is not None and rule.rule_type != rule_type:
                continue
            if provider is not None and rule.provider not in (provider, "*", "universal"):
                continue
            if severities is not None and rule.severity not in severities:
                continue
            if categories is not None and rule.category not in categories:
                continue
            if tag_set is not None and not (tag_set & set(rule.tags)):
                continue
            result.append(rule)
        return result

    def stats(self) -> CatalogStats:
        by_type = Counter(rule.rule_type for rule in self._catalog.rules)
        by_provider = Counter(rule.provider for rule in self._catalog.rules)
        by_severity = Counter(rule.severity for rule in self._catalog.rules)
        by_operator: Counter[str] = Counter()
        for rule in self._catalog.rules:
            by_operator.update(_operators_in_condition(rule.condition.model_dump()))

        enabled_count = sum(1 for rule in self._catalog.rules if rule.enabled)
        return CatalogStats(
            rule_count=len(self._catalog.rules),
            enabled_count=enabled_count,
            disabled_count=len(self._catalog.rules) - enabled_count,
            by_type=dict(sorted(by_type.items())),
            by_provider=dict(sorted(by_provider.items())),
            by_severity=dict(sorted(by_severity.items())),
            by_operator=dict(sorted(by_operator.items())),
        )


def _as_set(value: str | Iterable[str] | None) -> set[str] | None:
    if value is None:
        return None
    if isinstance(value, str):
        return {value}
    return set(value)


def _operators_in_condition(condition: object) -> list[str]:
    operators: list[str] = []
    if isinstance(condition, dict):
        operator = condition.get("operator")
        if isinstance(operator, str):
            operators.append(operator)
        for key in ("all", "any"):
            children = condition.get(key) or []
            if isinstance(children, list):
                for child in children:
                    operators.extend(_operators_in_condition(child))
    return operators

