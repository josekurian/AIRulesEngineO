"""Cross-validation tests for the Universal Rule Format (URF) catalog — Phase 5.

Per ``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` §7 step 5, this proves that
the new declarative URF evaluator (``rules_engine.core.urf_evaluator``)
agrees, rule-for-rule, with the existing Python-lambda engine
(``BaseRuleSet.evaluate`` / ``Rule.evaluate``) for every realistic scenario in
``rules_engine.core.selftest`` (``TOKEN_SCENARIOS`` / ``AGENT_SCENARIOS``).

For each ``(ruleset, scenario)`` pair:

  1. The legacy ``ruleset.evaluate(ctx)`` is run to get the set of fired
     ``rule.id`` values.
  2. ``facts_for(ctx)`` builds the flat facts dict for the URF evaluator.
  3. For every ``Rule`` in the ruleset, the matching ``UniversalRule`` (same
     ``source_rule_id`` + ``provider``) is located in the generated
     ``universal_rules.json`` catalog and ``evaluate_rule(universal_rule,
     facts)`` is compared against whether ``rule.id`` fired legacy-side.

Any mismatch indicates either a bad hand-translated condition in
``rules_engine.tools.condition_translations`` or a missing/incorrect fact in
``rules_engine.core.facts``.
"""
from __future__ import annotations

import pytest

from rules_engine.core.facts import facts_for
from rules_engine.core.urf_evaluator import URFCatalog, evaluate_rule
from rules_engine.core.selftest import (
    TOKEN_SCENARIOS,
    AGENT_SCENARIOS,
    ENTERPRISE_SCENARIOS,
    WORKFORCE_SCENARIOS,
)
from rules_engine.rulesets.token.token_registry import TokenRuleSetRegistry
from rules_engine.rulesets.agent.registry import AgentTuningRuleSetRegistry
from rules_engine.rulesets.enterprise import EnterpriseAutomationRuleSetRegistry
from rules_engine.rulesets.workforce import WorkforceSkillRuleSetRegistry


CATALOG = URFCatalog.load()


# ──────────────────────────────────────────────────────────────────────────
#  Catalog shape sanity checks
# ──────────────────────────────────────────────────────────────────────────


def test_catalog_loads_559_rules():
    assert len(CATALOG) == 559
    assert CATALOG.catalog.rule_count == 559


def test_catalog_rule_type_split():
    token_rules = [r for r in CATALOG if r.rule_type == "token"]
    agent_rules = [r for r in CATALOG if r.rule_type == "agent"]
    enterprise_rules = [r for r in CATALOG if r.rule_type == "enterprise-automation"]
    workforce_rules = [r for r in CATALOG if r.rule_type == "workforce-skill"]
    assert len(token_rules) == 144
    assert len(agent_rules) == 215
    assert len(enterprise_rules) == 100
    assert len(workforce_rules) == 100


@pytest.mark.parametrize("ruleset_id", TokenRuleSetRegistry.PROVIDER_IDS)
def test_every_token_rule_has_exactly_one_urf_match(ruleset_id):
    rs = TokenRuleSetRegistry.get(ruleset_id)
    for rule in rs.rules:
        matches = [
            u for u in CATALOG
            if u.source_rule_id == rule.id and u.provider == rs.provider
        ]
        assert len(matches) == 1, (
            f"Expected exactly 1 URF match for {rule.id} ({rs.provider}), got {len(matches)}"
        )


@pytest.mark.parametrize("ruleset_id", AgentTuningRuleSetRegistry.PROVIDER_IDS)
def test_every_agent_rule_has_exactly_one_urf_match(ruleset_id):
    rs = AgentTuningRuleSetRegistry.get(ruleset_id)
    for rule in rs.rules:
        matches = [
            u for u in CATALOG
            if u.source_rule_id == rule.id and u.provider == rs.provider
        ]
        assert len(matches) == 1, (
            f"Expected exactly 1 URF match for {rule.id} ({rs.provider}), got {len(matches)}"
        )


@pytest.mark.parametrize("ruleset_id", EnterpriseAutomationRuleSetRegistry.RULESET_IDS)
def test_every_enterprise_rule_has_exactly_one_urf_match(ruleset_id):
    rs = EnterpriseAutomationRuleSetRegistry.get(ruleset_id)
    for rule in rs.rules:
        matches = [
            u for u in CATALOG
            if u.source_rule_id == rule.id and u.provider == rs.provider
        ]
        assert len(matches) == 1, (
            f"Expected exactly 1 URF match for {rule.id} ({rs.provider}), got {len(matches)}"
        )


@pytest.mark.parametrize("ruleset_id", WorkforceSkillRuleSetRegistry.RULESET_IDS)
def test_every_workforce_rule_has_exactly_one_urf_match(ruleset_id):
    rs = WorkforceSkillRuleSetRegistry.get(ruleset_id)
    for rule in rs.rules:
        matches = [
            u for u in CATALOG
            if u.source_rule_id == rule.id and u.provider == rs.provider
        ]
        assert len(matches) == 1, (
            f"Expected exactly 1 URF match for {rule.id} ({rs.provider}), got {len(matches)}"
        )


# ──────────────────────────────────────────────────────────────────────────
#  Cross-validation: legacy engine vs. URF evaluator
# ──────────────────────────────────────────────────────────────────────────


def _assert_parity(rs, ctx, scenario_name: str) -> None:
    facts = facts_for(ctx)
    legacy_fired = {v.rule_id for v in rs.evaluate(ctx).violations}

    for rule in rs.rules:
        urf_rule = next(
            (u for u in CATALOG if u.source_rule_id == rule.id and u.provider == rs.provider),
            None,
        )
        assert urf_rule is not None, f"No URF rule for {rule.id} ({rs.provider})"

        legacy_result = rule.id in legacy_fired
        urf_result = evaluate_rule(urf_rule, facts)

        assert urf_result == legacy_result, (
            f"Mismatch for {rule.id} ({rs.provider}/{urf_rule.universal_rule_id}) "
            f"in scenario '{scenario_name}': legacy={legacy_result}, urf={urf_result}"
        )


@pytest.mark.parametrize("scenario_name", list(TOKEN_SCENARIOS.keys()))
@pytest.mark.parametrize("ruleset_id", TokenRuleSetRegistry.PROVIDER_IDS)
def test_token_urf_matches_legacy(ruleset_id, scenario_name):
    rs = TokenRuleSetRegistry.get(ruleset_id)
    ctx = TOKEN_SCENARIOS[scenario_name]
    _assert_parity(rs, ctx, scenario_name)


@pytest.mark.parametrize("scenario_name", list(AGENT_SCENARIOS.keys()))
@pytest.mark.parametrize("ruleset_id", AgentTuningRuleSetRegistry.PROVIDER_IDS)
def test_agent_urf_matches_legacy(ruleset_id, scenario_name):
    rs = AgentTuningRuleSetRegistry.get(ruleset_id)
    ctx = AGENT_SCENARIOS[scenario_name]
    _assert_parity(rs, ctx, scenario_name)


@pytest.mark.parametrize("scenario_name", list(ENTERPRISE_SCENARIOS.keys()))
@pytest.mark.parametrize("ruleset_id", EnterpriseAutomationRuleSetRegistry.RULESET_IDS)
def test_enterprise_urf_matches_legacy(ruleset_id, scenario_name):
    rs = EnterpriseAutomationRuleSetRegistry.get(ruleset_id)
    ctx = ENTERPRISE_SCENARIOS[scenario_name]
    _assert_parity(rs, ctx, scenario_name)


@pytest.mark.parametrize("scenario_name", list(WORKFORCE_SCENARIOS.keys()))
@pytest.mark.parametrize("ruleset_id", WorkforceSkillRuleSetRegistry.RULESET_IDS)
def test_workforce_urf_matches_legacy(ruleset_id, scenario_name):
    rs = WorkforceSkillRuleSetRegistry.get(ruleset_id)
    ctx = WORKFORCE_SCENARIOS[scenario_name]
    _assert_parity(rs, ctx, scenario_name)


# ──────────────────────────────────────────────────────────────────────────
#  Per-rule cross-validation: every EAUTO-001..100 / WRK-001..100 rule,
#  exercised both fired and not-fired, legacy vs URF evaluator.
# ──────────────────────────────────────────────────────────────────────────


@pytest.mark.parametrize("rule_index", range(1, 101))
def test_eauto_rule_parity_fired_and_not_fired(rule_index):
    """For EAUTO-{rule_index:03d}: legacy and URF evaluator must agree both
    when ``enterprise.rule_{NNN}.condition_detected`` is True (fires) and
    when it is False (does not fire), with automation enabled in both."""
    from rules_engine.rulesets.enterprise import EnterpriseAutomationContext

    rs = EnterpriseAutomationRuleSetRegistry.get("enterprise-automation")
    rule_id = f"EAUTO-{rule_index:03d}"
    rule = next(r for r in rs.rules if r.id == rule_id)
    urf_rule = next(
        u for u in CATALOG if u.source_rule_id == rule_id and u.provider == rs.provider
    )

    # Fired: automation enabled + this rule's condition flag set.
    ctx_fired = EnterpriseAutomationContext(
        automation_enabled=True, triggered_rules={f"rule_{rule_index:03d}"}
    )
    facts_fired = facts_for(ctx_fired)
    legacy_fired = rule_id in {v.rule_id for v in rs.evaluate(ctx_fired).violations}
    urf_fired = evaluate_rule(urf_rule, facts_fired)
    assert legacy_fired is True and urf_fired is True, (
        f"{rule_id} expected to fire when triggered: legacy={legacy_fired}, urf={urf_fired}"
    )

    # Not fired: automation enabled but no condition flags set.
    ctx_not_fired = EnterpriseAutomationContext(automation_enabled=True, triggered_rules=set())
    facts_not_fired = facts_for(ctx_not_fired)
    legacy_not_fired = rule_id in {v.rule_id for v in rs.evaluate(ctx_not_fired).violations}
    urf_not_fired = evaluate_rule(urf_rule, facts_not_fired)
    assert legacy_not_fired is False and urf_not_fired is False, (
        f"{rule_id} expected not to fire when untriggered: legacy={legacy_not_fired}, urf={urf_not_fired}"
    )


@pytest.mark.parametrize("rule_index", range(1, 101))
def test_wrk_rule_parity_fired_and_not_fired(rule_index):
    """For WRK-{rule_index:03d}: legacy and URF evaluator must agree when the
    employee's role matches and their skill score is below threshold (fires),
    at-or-above threshold (does not fire), and when the role doesn't match
    (does not fire)."""
    from rules_engine.rulesets.workforce import WorkforceSkillContext
    from rules_engine.rulesets.workforce.data import WORKFORCE_SKILL_RULES

    rs = WorkforceSkillRuleSetRegistry.get("workforce-skill")
    rule_id = f"WRK-{rule_index:03d}"
    rule = next(r for r in rs.rules if r.id == rule_id)
    urf_rule = next(
        u for u in CATALOG if u.source_rule_id == rule_id and u.provider == rs.provider
    )
    entry = next(e for e in WORKFORCE_SKILL_RULES if e["id"] == rule_id)
    role, skill_key, threshold = entry["role"], entry["skill_key"], entry["threshold"]

    def fired(ctx) -> tuple[bool, bool]:
        facts = facts_for(ctx)
        legacy = rule_id in {v.rule_id for v in rs.evaluate(ctx).violations}
        urf = evaluate_rule(urf_rule, facts)
        return legacy, urf

    # Below threshold + matching role -> fires.
    legacy_below, urf_below = fired(WorkforceSkillContext(role=role, skills={skill_key: threshold - 1}))
    assert legacy_below is True and urf_below is True, (
        f"{rule_id} expected to fire below threshold: legacy={legacy_below}, urf={urf_below}"
    )

    # At threshold + matching role -> does not fire.
    legacy_at, urf_at = fired(WorkforceSkillContext(role=role, skills={skill_key: threshold}))
    assert legacy_at is False and urf_at is False, (
        f"{rule_id} expected not to fire at threshold: legacy={legacy_at}, urf={urf_at}"
    )

    # Below threshold but non-matching role -> does not fire.
    other_role = "Intern"
    legacy_role, urf_role = fired(WorkforceSkillContext(role=other_role, skills={skill_key: threshold - 1}))
    assert legacy_role is False and urf_role is False, (
        f"{rule_id} expected not to fire for non-matching role: legacy={legacy_role}, urf={urf_role}"
    )

    assert legacy_below == urf_below and legacy_at == urf_at and legacy_role == urf_role


# ──────────────────────────────────────────────────────────────────────────
#  Always-true / always-false fidelity (preserved source-lambda bugs/quirks)
# ──────────────────────────────────────────────────────────────────────────


def test_always_false_rules_never_fire():
    """GOOG-AGT-005 and META-AGT-002 have buggy always-False source lambdas;
    the URF translation preserves this for fidelity."""
    always_false_ids = {"GOOG-AGT-005", "META-AGT-002"}
    for rule in CATALOG:
        if rule.source_rule_id in always_false_ids:
            for ctx in AGENT_SCENARIOS.values():
                facts = facts_for(ctx)
                assert evaluate_rule(rule, facts) is False


def test_always_true_rules_always_fire():
    """MSFT-AGT-002, AWS-AGT-002, MIST-AGT-004 have ``lambda ctx: True``
    source conditions; the URF translation preserves this."""
    always_true_ids = {"MSFT-AGT-002", "AWS-AGT-002", "MIST-AGT-004"}
    for rule in CATALOG:
        if rule.source_rule_id in always_true_ids:
            for ctx in AGENT_SCENARIOS.values():
                facts = facts_for(ctx)
                assert evaluate_rule(rule, facts) is True
