from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_rule_monitor_store
from rules_engine.monitoring import RuleImprovementProposal, RuleMonitorRun


def test_rule_monitor_run_health_research_and_proposals():
    client = TestClient(create_app())

    run = client.post("/rules/review/run")
    assert run.status_code == 200
    body = run.json()
    assert body["run"]["catalog_rule_count"] == 639
    assert body["summary"]["research_update_count"] >= 5
    assert body["summary"]["health"] == {
        "healthy": 639,
        "needs_review": 0,
        "stale": 0,
        "broken": 0,
    }
    assert body["summary"]["proposal_count"] == 0

    health = client.get("/rules/health", params={"limit": 5})
    assert health.status_code == 200
    assert len(health.json()["health"]) == 5
    assert {"healthy", "needs_review", "stale", "broken"} >= {
        health.json()["health"][0]["status"]
    }

    research = client.get("/rules/research-updates")
    assert research.status_code == 200
    assert any("OpenAI" in item["title"] for item in research.json()["updates"])

    proposals = client.get("/rules/proposals")
    assert proposals.status_code == 200
    assert proposals.json()["proposals"] == []

    audit = client.get("/audit/runs", params={"kind": "catalog_operation", "limit": 1})
    assert audit.status_code == 200
    record = audit.json()["runs"][0]
    assert record["request"]["operation"] == "rules_review_run"
    assert record["tool_calls"][0]["name"] == "run_continuous_rule_monitor"


def test_rule_monitor_proposal_decision():
    client = TestClient(create_app())
    proposal = RuleImprovementProposal(
        universal_rule_id="URF-TEST",
        source_rule_id="test-rule",
        rule_type="openai-tuning",
        priority="medium",
        title="Review test rule",
        rationale="Seeded proposal for decision workflow coverage.",
        proposed_change="Confirm reviewer decision state is persisted in the monitor store.",
        evidence_urls=["https://developers.openai.com/api/docs/guides/latest-model"],
    )
    get_rule_monitor_store().replace_snapshot(
        health=[],
        research_updates=[],
        proposals=[proposal],
        run=RuleMonitorRun(
            catalog_rule_count=0,
            healthy_count=0,
            needs_review_count=0,
            stale_count=0,
            broken_count=0,
            proposal_count=1,
            research_update_count=0,
            summary="Seeded proposal decision test.",
        ),
    )

    response = client.post(
        f"/rules/proposals/{proposal.proposal_id}/decision",
        json={"status": "approved", "decided_by": "reviewer@example.com", "reason": "Source verified."},
    )

    assert response.status_code == 200
    decided = response.json()["proposal"]
    assert decided["status"] == "approved"
    assert decided["decided_by"] == "reviewer@example.com"


def test_rule_monitor_unknown_proposal_returns_error_envelope():
    client = TestClient(create_app())

    response = client.post(
        "/rules/proposals/missing/decision",
        json={"status": "rejected", "decided_by": "reviewer@example.com", "reason": "Missing."},
    )

    assert response.status_code == 404
    assert response.json()["error"] == "http_error"
