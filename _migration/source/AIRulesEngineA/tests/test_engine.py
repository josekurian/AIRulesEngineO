"""Tests for the core RulesEngine and registry.
Run: cd /Users/josekurian/AIRulesEngine && python -m pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from rules_engine import RulesEngine, Rule, Severity, RuleSetRegistry
from rules_engine.core.rule import RuleAction
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.result import RuleSetResult


class _Ctx:
    def __init__(self, value: int):
        self.value = value


class _DummyRuleSet(BaseRuleSet):
    ruleset_id = "test-dummy"
    ruleset_name = "Dummy Test RuleSet"
    provider = "test"

    def _build_rules(self) -> list:
        return [
            Rule(
                id="D-001", name="Value too high", description="Exceeds threshold",
                severity=Severity.CRITICAL, category="threshold",
                condition=lambda ctx: ctx.value > 100,
                action=RuleAction(recommendation="Reduce value"),
                tags=["threshold"],
            ),
            Rule(
                id="D-002", name="Value is zero", description="Should be non-zero",
                severity=Severity.WARNING, category="threshold",
                condition=lambda ctx: ctx.value == 0,
                action=RuleAction(recommendation="Set non-zero"),
                tags=["zero"],
            ),
        ]


def test_violation_detected():
    engine = RulesEngine()
    engine.register_ruleset(_DummyRuleSet())
    report = engine.evaluate(_Ctx(150))
    assert report.total_violations == 1
    assert report.results[0].violations[0].rule_id == "D-001"


def test_no_violations():
    engine = RulesEngine()
    engine.register_ruleset(_DummyRuleSet())
    report = engine.evaluate(_Ctx(50))
    assert report.total_violations == 0
    assert report.overall_score == 100.0


def test_chaining():
    engine = RulesEngine().register_ruleset(_DummyRuleSet())
    assert "test-dummy" in engine.registered_ids


def test_evaluate_single():
    engine = RulesEngine()
    engine.register_ruleset(_DummyRuleSet())
    result = engine.evaluate_single(_Ctx(200), "test-dummy")
    assert isinstance(result, RuleSetResult)


def test_evaluate_single_unknown_raises():
    engine = RulesEngine()
    with pytest.raises(KeyError):
        engine.evaluate_single(_Ctx(10), "nonexistent")


def test_empty_engine_score():
    report = RulesEngine().evaluate(_Ctx(10))
    assert report.overall_score == 100.0


def test_score_all_pass():
    result = _DummyRuleSet().evaluate(_Ctx(50))
    assert result.score == 100.0


def test_score_decreases_on_violation():
    result = _DummyRuleSet().evaluate(_Ctx(200))
    assert result.score < 100.0


def test_disable_rule():
    rs = _DummyRuleSet()
    rs.disable_rule("D-001")
    ids = [v.rule_id for v in rs.evaluate(_Ctx(200)).violations]
    assert "D-001" not in ids


def test_get_rule():
    assert _DummyRuleSet().get_rule("D-001") is not None


def test_get_rule_missing():
    assert _DummyRuleSet().get_rule("MISSING") is None


def test_registry_get():
    RuleSetRegistry.register(_DummyRuleSet)
    assert isinstance(RuleSetRegistry.get("test-dummy"), _DummyRuleSet)


def test_registry_missing_raises():
    with pytest.raises(KeyError):
        RuleSetRegistry.get("does-not-exist-xyz")


def test_catalog_contains_registered():
    RuleSetRegistry.register(_DummyRuleSet)
    assert "test-dummy" in RuleSetRegistry.catalog()
