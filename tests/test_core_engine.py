import pytest

from rules_engine import BaseRuleSet, Rule, RuleAction, RuleSetRegistry, RulesEngine, Severity
from rules_engine.core.result import RuleSetResult


class Context:
    def __init__(self, value: int):
        self.value = value

    def __repr__(self) -> str:
        return f"Context(value={self.value})"


class DummyRuleSet(BaseRuleSet):
    ruleset_id = "test-dummy"
    ruleset_name = "Dummy Test RuleSet"
    provider = "test"
    metadata = {"domain": "unit-test"}

    def _build_rules(self) -> list[Rule]:
        return [
            Rule(
                id="D-001",
                name="Value too high",
                description="Exceeds threshold",
                severity=Severity.CRITICAL,
                category="threshold",
                condition=lambda ctx: ctx.value > 100,
                action=RuleAction(recommendation="Reduce value"),
                tags=["threshold"],
            ),
            Rule(
                id="D-002",
                name="Value is zero",
                description="Should be non-zero",
                severity=Severity.WARNING,
                category="threshold",
                condition=lambda ctx: ctx.value == 0,
                action=RuleAction(recommendation="Set non-zero"),
                tags=["zero"],
            ),
        ]


class ErrorRuleSet(BaseRuleSet):
    ruleset_id = "test-error"
    ruleset_name = "Error Test RuleSet"
    provider = "test"

    def _build_rules(self) -> list[Rule]:
        def raises(_ctx):
            raise ValueError("bad condition")

        return [
            Rule(
                id="E-001",
                name="Condition raises",
                description="Condition should not crash evaluation",
                severity=Severity.WARNING,
                category="stability",
                condition=raises,
                action=RuleAction(recommendation="Fix condition"),
            )
        ]


def setup_function():
    RuleSetRegistry.clear()


def test_violation_detected():
    engine = RulesEngine().register_ruleset(DummyRuleSet())

    report = engine.evaluate(Context(150))

    assert report.total_violations == 1
    assert report.results[0].violations[0].rule_id == "D-001"
    assert report.results[0].passed_count == 1


def test_no_violations_scores_100():
    engine = RulesEngine().register_ruleset(DummyRuleSet())

    report = engine.evaluate(Context(50))

    assert report.total_violations == 0
    assert report.overall_score == 100.0


def test_chaining_and_registered_ids():
    engine = RulesEngine().register_ruleset(DummyRuleSet())

    assert engine.registered_ids == ["test-dummy"]
    assert engine.total_rules == 2


def test_evaluate_single():
    engine = RulesEngine().register_ruleset(DummyRuleSet())

    result = engine.evaluate_single(Context(200), "test-dummy")

    assert isinstance(result, RuleSetResult)
    assert result.violation_count == 1


def test_evaluate_single_unknown_raises():
    engine = RulesEngine()

    with pytest.raises(KeyError):
        engine.evaluate_single(Context(10), "missing")


def test_empty_engine_score():
    report = RulesEngine().evaluate(Context(10))

    assert report.overall_score == 100.0
    assert report.total_violations == 0


def test_disable_and_enable_rule():
    ruleset = DummyRuleSet()

    ruleset.disable_rule("D-001")
    assert [v.rule_id for v in ruleset.evaluate(Context(200)).violations] == []

    ruleset.enable_rule("D-001")
    assert [v.rule_id for v in ruleset.evaluate(Context(200)).violations] == ["D-001"]


def test_missing_rule_enable_disable_raises():
    ruleset = DummyRuleSet()

    with pytest.raises(KeyError):
        ruleset.disable_rule("missing")

    with pytest.raises(KeyError):
        ruleset.enable_rule("missing")


def test_ruleset_helpers():
    ruleset = DummyRuleSet()

    assert ruleset.get_rule("D-001") is not None
    assert ruleset.get_rule("missing") is None
    assert [r.id for r in ruleset.rules_by_severity(Severity.CRITICAL)] == ["D-001"]
    assert {r.id for r in ruleset.rules_by_category("threshold")} == {"D-001", "D-002"}
    assert [r.id for r in ruleset.rules_by_tag("zero")] == ["D-002"]


def test_condition_errors_are_non_crashing_and_auditable():
    result = ErrorRuleSet().evaluate(Context(1))

    assert result.violation_count == 0
    assert result.passed_count == 1
    assert result.error_count == 1
    assert result.errors[0].rule_id == "E-001"
    assert result.errors[0].error_type == "ValueError"
    assert result.as_dict()["errors"][0]["message"] == "bad condition"


def test_registry_get_and_catalog():
    RuleSetRegistry.register(DummyRuleSet)

    assert isinstance(RuleSetRegistry.get("test-dummy"), DummyRuleSet)
    assert RuleSetRegistry.get_class("test-dummy") is DummyRuleSet
    assert RuleSetRegistry.all_ids() == ["test-dummy"]
    assert "test-dummy" in RuleSetRegistry.catalog()


def test_registry_filters():
    RuleSetRegistry.register(DummyRuleSet)
    RuleSetRegistry.register(ErrorRuleSet)

    assert {rs.ruleset_id for rs in RuleSetRegistry.all_for_provider("TEST")} == {
        "test-dummy",
        "test-error",
    }
    assert [rs.ruleset_id for rs in RuleSetRegistry.all_for_type("test")] == [
        "test-dummy",
        "test-error",
    ]
    assert [rs.ruleset_id for rs in RuleSetRegistry.all_for_tag("zero")] == ["test-dummy"]


def test_registry_missing_raises():
    with pytest.raises(KeyError):
        RuleSetRegistry.get("does-not-exist")

    with pytest.raises(KeyError):
        RuleSetRegistry.get_class("does-not-exist")


def test_registry_rejects_empty_ruleset_id():
    class EmptyIdRuleSet(DummyRuleSet):
        ruleset_id = ""

    with pytest.raises(ValueError):
        RuleSetRegistry.register(EmptyIdRuleSet)


def test_engine_records_ruleset_level_failure():
    class BrokenRuleSet(DummyRuleSet):
        ruleset_id = "broken"

        def evaluate(self, context):
            raise RuntimeError("ruleset failed")

    report = RulesEngine().register_ruleset(BrokenRuleSet()).evaluate(Context(1))

    result = report.get_result("broken")
    assert result is not None
    assert result.metadata["error"] == "ruleset failed"
    assert result.metadata["error_type"] == "RuntimeError"

