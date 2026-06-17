"""Tests for the rule self-test / coverage / performance benchmark module
and its FastAPI endpoints.

Run: cd /Users/josekurian/AIRulesEngine && python -m pytest tests/test_selftest.py -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
from fastapi.testclient import TestClient

from rules_engine.rulesets.token import TokenRuleSetRegistry
from rules_engine.rulesets.agent import AgentTuningRuleSetRegistry
from rules_engine.rulesets.enterprise import EnterpriseAutomationRuleSetRegistry
from rules_engine.rulesets.workforce import WorkforceSkillRuleSetRegistry
from rules_engine.core.selftest import (
    TOKEN_SCENARIOS, AGENT_SCENARIOS,
    self_test_ruleset, run_token_self_test, run_agent_self_test, run_full_self_test,
)

#: Total rule sets across all four domains (token + agent + enterprise + workforce).
TOTAL_RULESET_COUNT = (
    len(TokenRuleSetRegistry.PROVIDER_IDS)
    + len(AgentTuningRuleSetRegistry.PROVIDER_IDS)
    + len(EnterpriseAutomationRuleSetRegistry.RULESET_IDS)
    + len(WorkforceSkillRuleSetRegistry.RULESET_IDS)
)
from api.main import app


# Rules whose conditions can never evaluate True regardless of context (known,
# documented findings — see docs/TESTING.md). Coverage assertions below
# explicitly exclude these two "dead" rules.
KNOWN_DEAD_RULES = {"META-AGT-002", "GOOG-AGT-005"}

# Use a small iteration count for fast test runs; throughput numbers are
# only sanity-checked (>0), not asserted to a specific value.
FAST_ITERATIONS = 5


# ══════════════════════════════════════════════════════════════════════════════
#  Core module — scenario sanity
# ══════════════════════════════════════════════════════════════════════════════

def test_token_scenarios_nonempty():
    assert len(TOKEN_SCENARIOS) > 0
    for name, ctx in TOKEN_SCENARIOS.items():
        assert ctx.provider, f"scenario {name!r} missing provider"
        assert ctx.model, f"scenario {name!r} missing model"


def test_agent_scenarios_nonempty():
    assert len(AGENT_SCENARIOS) > 0
    for name, ctx in AGENT_SCENARIOS.items():
        assert ctx.provider, f"scenario {name!r} missing provider"
        assert ctx.model, f"scenario {name!r} missing model"


# ══════════════════════════════════════════════════════════════════════════════
#  Core module — self_test_ruleset()
# ══════════════════════════════════════════════════════════════════════════════

@pytest.mark.parametrize("ruleset_id", TokenRuleSetRegistry.PROVIDER_IDS)
def test_token_ruleset_self_test_runs(ruleset_id):
    report = self_test_ruleset(
        ruleset_id, TokenRuleSetRegistry, TOKEN_SCENARIOS,
        iterations=FAST_ITERATIONS, include_rule_detail=True,
    )
    assert report.ruleset_id == ruleset_id
    assert report.total_rules > 0
    assert report.enabled_rules > 0
    assert 0 <= report.coverage_pct <= 100
    assert report.total_evaluations == FAST_ITERATIONS * len(TOKEN_SCENARIOS)
    assert report.evaluations_per_second > 0
    assert report.rules_per_second > 0
    assert len(report.rule_checks) == report.total_rules


@pytest.mark.parametrize("ruleset_id", AgentTuningRuleSetRegistry.PROVIDER_IDS)
def test_agent_ruleset_self_test_runs(ruleset_id):
    report = self_test_ruleset(
        ruleset_id, AgentTuningRuleSetRegistry, AGENT_SCENARIOS,
        iterations=FAST_ITERATIONS, include_rule_detail=True,
    )
    assert report.ruleset_id == ruleset_id
    assert report.total_rules > 0
    assert report.enabled_rules > 0
    assert 0 <= report.coverage_pct <= 100
    assert report.total_evaluations == FAST_ITERATIONS * len(AGENT_SCENARIOS)
    assert report.evaluations_per_second > 0
    assert report.rules_per_second > 0
    assert len(report.rule_checks) == report.total_rules


def test_unknown_ruleset_id_raises_keyerror():
    with pytest.raises(KeyError):
        self_test_ruleset("token-doesnotexist", TokenRuleSetRegistry, TOKEN_SCENARIOS,
                          iterations=1, include_rule_detail=False)


# ══════════════════════════════════════════════════════════════════════════════
#  Core module — coverage thresholds
# ══════════════════════════════════════════════════════════════════════════════

def test_token_overall_coverage_is_complete():
    """Every enabled token rule across all 9 providers should fire on at
    least one scenario — there are no known dead rules on the token side."""
    summary = run_token_self_test(iterations=FAST_ITERATIONS, include_rule_detail=True)
    assert summary.domain == "token"
    assert summary.total_rulesets == len(TokenRuleSetRegistry.PROVIDER_IDS)
    for report in summary.rulesets:
        uncovered = set(report.uncovered_rule_ids)
        assert not uncovered, f"{report.ruleset_id} has uncovered rules: {uncovered}"
    assert summary.overall_coverage_pct == 100.0


def test_agent_overall_coverage_excludes_known_dead_rules():
    """Every enabled agent rule should fire on at least one scenario,
    except the two documented dead rules (META-AGT-002, GOOG-AGT-005)."""
    summary = run_agent_self_test(iterations=FAST_ITERATIONS, include_rule_detail=True)
    assert summary.domain == "agent"
    assert summary.total_rulesets == len(AgentTuningRuleSetRegistry.PROVIDER_IDS)
    for report in summary.rulesets:
        uncovered = set(report.uncovered_rule_ids) - KNOWN_DEAD_RULES
        assert not uncovered, f"{report.ruleset_id} has unexpected uncovered rules: {uncovered}"
    # Coverage should be very high, short only of the two known-dead rules.
    assert summary.overall_coverage_pct >= 99.0


def test_full_self_test_combines_both_domains():
    summary = run_full_self_test(iterations=FAST_ITERATIONS, include_rule_detail=False)
    assert summary.domain == "all"
    assert summary.total_rulesets == TOTAL_RULESET_COUNT
    assert summary.total_evaluations > 0
    assert summary.overall_evaluations_per_second > 0
    assert summary.overall_rules_per_second > 0
    # No per-rule detail requested.
    for report in summary.rulesets:
        assert report.rule_checks == []


# ══════════════════════════════════════════════════════════════════════════════
#  API endpoints
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="module")
def client():
    return TestClient(app)


def test_api_test_rules_summary(client):
    r = client.get("/api/test/rules", params={"iterations": FAST_ITERATIONS})
    assert r.status_code == 200
    data = r.json()
    assert data["domain"] == "token"
    assert data["total_rulesets"] == len(TokenRuleSetRegistry.PROVIDER_IDS)
    assert data["overall_coverage_pct"] == 100.0
    assert data["rulesets"][0]["rule_checks"] == []  # detail defaults to False


def test_api_test_rules_detail(client):
    r = client.get("/api/test/rules", params={"iterations": FAST_ITERATIONS, "detail": "true"})
    assert r.status_code == 200
    data = r.json()
    assert all(rs["rule_checks"] for rs in data["rulesets"])


def test_api_test_rules_per_ruleset(client):
    r = client.get("/api/test/rules/token-anthropic", params={"iterations": FAST_ITERATIONS})
    assert r.status_code == 200
    data = r.json()
    assert data["ruleset_id"] == "token-anthropic"
    assert data["coverage_pct"] == 100.0
    assert len(data["rule_checks"]) == data["total_rules"]


def test_api_test_rules_per_ruleset_not_found(client):
    r = client.get("/api/test/rules/token-doesnotexist")
    assert r.status_code == 404


def test_api_test_rules_invalid_iterations(client):
    r = client.get("/api/test/rules", params={"iterations": 0})
    assert r.status_code == 400
    r = client.get("/api/test/rules", params={"iterations": 5000})
    assert r.status_code == 400


def test_api_agent_test_rules_summary(client):
    r = client.get("/api/agent/test/rules", params={"iterations": FAST_ITERATIONS})
    assert r.status_code == 200
    data = r.json()
    assert data["domain"] == "agent"
    assert data["total_rulesets"] == len(AgentTuningRuleSetRegistry.PROVIDER_IDS)
    assert data["overall_coverage_pct"] >= 99.0


def test_api_agent_test_rules_per_ruleset(client):
    r = client.get("/api/agent/test/rules/agent-google", params={"iterations": FAST_ITERATIONS})
    assert r.status_code == 200
    data = r.json()
    assert data["ruleset_id"] == "agent-google"
    assert data["uncovered_rule_ids"] == ["GOOG-AGT-005"]


def test_api_agent_test_rules_per_ruleset_not_found(client):
    r = client.get("/api/agent/test/rules/agent-doesnotexist")
    assert r.status_code == 404


def test_api_test_rules_all_combined(client):
    r = client.get("/api/test/rules/all", params={"iterations": FAST_ITERATIONS})
    assert r.status_code == 200
    data = r.json()
    assert data["domain"] == "all"
    assert data["total_rulesets"] == TOTAL_RULESET_COUNT
    assert data["overall_evaluations_per_second"] > 0
    assert data["overall_rules_per_second"] > 0


def test_api_test_scenarios(client):
    r = client.get("/api/test/scenarios")
    assert r.status_code == 200
    assert set(r.json().keys()) == set(TOKEN_SCENARIOS.keys())


def test_api_agent_test_scenarios(client):
    r = client.get("/api/agent/test/scenarios")
    assert r.status_code == 200
    assert set(r.json().keys()) == set(AGENT_SCENARIOS.keys())
