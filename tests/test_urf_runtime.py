from copy import deepcopy

import pytest
from pydantic import ValidationError

from rules_engine.catalogs.urf import (
    URF_OPERATORS,
    URFCatalog,
    UniversalRuleCatalog,
    diff_catalogs,
    evaluate,
    evaluate_condition,
    evaluate_rule,
    validate_catalog_file,
)
from rules_engine.catalogs.urf.catalog import DEFAULT_CATALOG_PATH


def test_default_catalog_loads_639_rules():
    catalog = URFCatalog.load()

    assert len(catalog) == 639
    assert catalog.catalog.rule_count == 639


def test_default_catalog_stats_match_phase_0_inventory():
    stats = URFCatalog.load().stats()

    assert stats.rule_count == 639
    assert stats.enabled_count == 639
    assert stats.disabled_count == 0
    assert stats.by_type == {
        "agent": 215,
        "enterprise-automation": 100,
        "openai-tuning": 40,
        "security-tuning": 40,
        "token": 144,
        "workforce-skill": 100,
    }
    assert stats.by_operator == {operator: stats.by_operator[operator] for operator in URF_OPERATORS}
    assert set(stats.by_operator) == set(URF_OPERATORS)


def test_catalog_filtering_by_provider_type_severity_and_tags():
    catalog = URFCatalog.load()

    rules = catalog.filter(
        provider="openai",
        rule_type="token",
        severity="critical",
        tags=["cost"],
    )

    assert rules
    assert all(rule.rule_type == "token" for rule in rules)
    assert all(rule.provider in {"openai", "universal", "*"} for rule in rules)
    assert all(rule.severity == "critical" for rule in rules)
    assert all("cost" in rule.tags for rule in rules)


def test_get_and_get_by_source_id():
    catalog = URFCatalog.load()

    rule = catalog.get("URF-0001")

    assert rule is not None
    assert rule.source_rule_id == "TOK-U-001"
    assert catalog.get("missing") is None
    assert catalog.get_by_source_id("TOK-U-001", provider=rule.provider)


@pytest.mark.parametrize(
    ("condition", "facts", "expected"),
    [
        ({"all": [{"fact": "a", "operator": "equals", "value": 1}]}, {"a": 1}, True),
        ({"all": [{"fact": "a", "operator": "not_equals", "value": 1}]}, {"a": 1}, False),
        ({"all": [{"fact": "a", "operator": "greater_than", "value": 2}]}, {"a": 3}, True),
        ({"all": [{"fact": "a", "operator": "greater_than_or_equal", "value": 3}]}, {"a": 3}, True),
        ({"all": [{"fact": "a", "operator": "less_than", "value": 4}]}, {"a": 3}, True),
        ({"all": [{"fact": "a", "operator": "less_than_or_equal", "value": 3}]}, {"a": 3}, True),
        ({"all": [{"fact": "a", "operator": "in", "value": [1, 2]}]}, {"a": 2}, True),
        ({"all": [{"fact": "a", "operator": "not_in", "value": [1, 2]}]}, {"a": 3}, True),
        ({"all": [{"fact": "a", "operator": "is_true", "value": True}]}, {"a": True}, True),
        ({"all": [{"fact": "a", "operator": "is_false_or_missing", "value": True}]}, {}, True),
        ({"all": [{"fact": "a", "operator": "contains", "value": "x"}]}, {"a": ["x"]}, True),
        ({"all": [{"fact": "a", "operator": "not_contains", "value": "x"}]}, {"a": []}, True),
        ({"all": [{"fact": "a", "operator": "contains_any", "value": ["x", "y"]}]}, {"a": ["y"]}, True),
        ({"all": [{"fact": "a", "operator": "not_contains_any", "value": ["x", "y"]}]}, {"a": ["z"]}, True),
        (
            {
                "any": [
                    {"fact": "a", "operator": "equals", "value": 2},
                    {"fact": "b", "operator": "equals", "value": 3},
                ]
            },
            {"a": 1, "b": 3},
            True,
        ),
    ],
)
def test_all_supported_operators(condition, facts, expected):
    assert evaluate_condition(condition, facts) is expected


def test_evaluate_single_catalog_rule():
    catalog = URFCatalog.load()
    rule = catalog.get("URF-0001")

    assert rule is not None
    assert evaluate_rule(rule, {"max_tokens_set": False}) is True
    assert evaluate_rule(rule, {"max_tokens_set": True}) is False


def test_evaluate_catalog_filtered_subset():
    catalog = URFCatalog.load()

    result = evaluate(
        catalog,
        {"max_tokens_set": False},
        provider="openai",
        rule_type="token",
        tags=["universal"],
    )

    assert result.total_count > 0
    assert result.violation_count >= 1
    assert any(finding.source_rule_id == "TOK-U-001" for finding in result.findings)
    assert result.as_dict()["score"] <= 100.0


def test_catalog_validation_rejects_rule_count_mismatch():
    data = URFCatalog.load().catalog.model_dump(mode="json")
    data["rule_count"] = 1

    with pytest.raises(ValidationError):
        UniversalRuleCatalog.model_validate(data)


def test_validate_catalog_file_reports_success():
    ok, errors = validate_catalog_file(DEFAULT_CATALOG_PATH)

    assert ok is True
    assert errors == []


def test_validate_catalog_file_reports_failure(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"rule_count": 1, "rules": []}')

    ok, errors = validate_catalog_file(bad)

    assert ok is False
    assert errors


def test_diff_catalogs_detects_added_removed_and_changed():
    original = URFCatalog.load()
    base_data = original.catalog.model_dump(mode="json")
    changed_data = deepcopy(base_data)

    removed_rule = changed_data["rules"].pop(0)
    changed_data["rules"][0]["severity"] = "critical"
    added_rule = deepcopy(removed_rule)
    added_rule["universal_rule_id"] = "URF-9999"
    added_rule["source_rule_id"] = "TEST-9999"
    changed_data["rules"].append(added_rule)

    changed_catalog = URFCatalog(UniversalRuleCatalog.model_validate(changed_data))
    diff = diff_catalogs(original, changed_catalog)

    assert removed_rule["universal_rule_id"] in diff.removed
    assert "URF-9999" in diff.added
    assert diff.has_changes is True
    assert any(change.field == "severity" for change in diff.changed)
