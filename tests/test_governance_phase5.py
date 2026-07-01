from fastapi.testclient import TestClient

from rules_engine.ai.schemas import AgentFinding, AgentReport, AgentReportSummary
from rules_engine.api.app import create_app, get_audit_store, get_governance_store, get_report_agent
from rules_engine.governance import GuardrailPolicy, InMemoryAuditStore
from rules_engine.governance.overrides import InMemoryGovernanceStore


class FakeReportAgent:
    def run(self, request):
        return AgentReport(
            summary=AgentReportSummary(
                headline="Governed report",
                overall_risk="high",
                total_findings=1,
            ),
            findings=[
                AgentFinding(
                    rule_id="TOK-U-001",
                    title="max_tokens not set",
                    severity="critical",
                    category="output-control",
                    rationale="Fake deterministic finding.",
                    recommendation="Set max_tokens.",
                    source="deterministic",
                )
            ],
            next_steps=["Set max_tokens."],
            tool_calls=[],
        )


def make_client(store=None, fake_agent=None):
    app = create_app()
    store = store or InMemoryAuditStore()
    governance_store = InMemoryGovernanceStore()
    app.dependency_overrides[get_audit_store] = lambda: store
    app.dependency_overrides[get_governance_store] = lambda: governance_store
    if fake_agent is not None:
        app.dependency_overrides[get_report_agent] = lambda: fake_agent
    return TestClient(app), store, governance_store


def test_audit_store_append_list_get_and_clear():
    from rules_engine.governance import AuditRunRecord

    store = InMemoryAuditStore()
    record = store.append(
        AuditRunRecord(kind="catalog_operation", status="succeeded", request={"x": 1})
    )

    assert store.get(record.run_id) == record
    assert store.list_runs()[0].run_id == record.run_id

    store.clear()
    assert store.list_runs() == []


def test_urf_evaluation_creates_reproducible_audit_record():
    client, store, _governance_store = make_client()
    payload = {
        "facts": {"max_tokens_set": False},
        "provider": "openai",
        "rule_type": "token",
        "tags": ["universal"],
    }

    response = client.post("/evaluate/urf", json=payload, headers={"Idempotency-Key": "eval-1"})

    assert response.status_code == 200
    run_id = response.json()["run_id"]
    record = store.get(run_id)
    assert record is not None
    assert record.kind == "urf_evaluation"
    assert record.status == "succeeded"
    assert record.idempotency_key == "eval-1"
    assert record.request == payload
    assert record.selected_rules
    assert record.violations
    assert record.latency_ms is not None

    listed = client.get("/audit/runs", params={"kind": "urf_evaluation"}).json()["runs"]
    assert listed[0]["run_id"] == run_id

    detail = client.get(f"/audit/runs/{run_id}")
    assert detail.status_code == 200
    assert detail.json()["run"]["request"] == payload


def test_agent_report_creates_audit_record_with_findings():
    client, store, _governance_store = make_client(fake_agent=FakeReportAgent())

    response = client.post(
        "/agents/evaluate",
        json={
            "request_text": "Check token controls.",
            "facts": {"max_tokens_set": False},
            "provider": "openai",
            "rule_type": "token",
        },
    )

    assert response.status_code == 200
    run_id = response.json()["run_id"]
    record = store.get(run_id)
    assert record is not None
    assert record.kind == "agent_report"
    assert record.violations[0]["rule_id"] == "TOK-U-001"
    assert record.response["summary"]["headline"] == "Governed report"


def test_guardrail_policy_requires_approval_for_high_impact_actions():
    decision = GuardrailPolicy().evaluate_action(
        "change_rule_severity",
        {"rule_id": "TOK-U-001", "before": "warning", "after": "critical"},
    )

    assert decision.allowed is False
    assert decision.approval_required is True
    assert decision.violations[0].code == "severity_change_requires_approval"


def test_guardrail_endpoint_records_pending_approval():
    client, store, _governance_store = make_client()

    response = client.post(
        "/governance/guardrails/check",
        json={
            "action_type": "disable_rule",
            "payload": {"rule_id": "TOK-U-001", "reason": "testing"},
        },
        headers={"Idempotency-Key": "guard-1"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["decision"]["allowed"] is False
    assert body["decision"]["approval_required"] is True
    assert body["run_id"]

    record = store.get(body["run_id"])
    assert record is not None
    assert record.kind == "governance_action"
    assert record.status == "pending_approval"
    assert record.idempotency_key == "guard-1"
    assert record.approval_state["violations"][0]["code"] == "disable_rule_requires_approval"


def test_audit_run_missing_returns_error_envelope():
    client, _store, _governance_store = make_client()

    response = client.get("/audit/runs/missing")

    assert response.status_code == 404
    assert response.json()["error"] == "http_error"
    assert "Unknown audit run" in response.json()["detail"]


def test_override_routes_support_lookup_filter_and_audit():
    client, store, _governance_store = make_client()

    created = client.post(
        "/overrides",
        json={"rule_id": "TOK-U-001", "reason": "maintenance", "requested_by": "ops"},
    )

    assert created.status_code == 200
    override_id = created.json()["override"]["override_id"]

    listed = client.get("/overrides", params={"rule_id": "TOK-U-001", "active_only": "true"})
    detail = client.get(f"/overrides/{override_id}")
    revoked = client.delete(f"/overrides/{override_id}")

    assert listed.status_code == 200
    assert listed.json()["total"] == 1
    assert listed.json()["overrides"][0]["override_id"] == override_id
    assert detail.json()["override"]["override_id"] == override_id
    assert revoked.json()["override"]["status"] == "revoked"
    assert any(run["request"].get("operation") == "revoke_override" for run in client.get("/audit/runs").json()["runs"])
    assert store.list_runs(kind="governance_action")


def test_approval_routes_audit_and_prevent_second_decision():
    client, store, _governance_store = make_client()

    created = client.post(
        "/approvals",
        json={"action_type": "disable_rule", "requested_by": "ops", "payload": {"rule_id": "TOK-U-001"}},
    )
    assert created.status_code == 200
    approval_id = created.json()["approval"]["approval_id"]

    approved = client.post(
        f"/governance/approvals/{approval_id}/approve",
        json={"status": "rejected", "decided_by": "lead", "reason": "approved window"},
    )
    assert approved.status_code == 200
    assert approved.json()["approval"]["status"] == "approved"

    second = client.post(
        f"/approvals/{approval_id}/decision",
        json={"status": "rejected", "decided_by": "lead", "reason": "too late"},
    )
    assert second.status_code == 409
    assert "already decided" in second.json()["detail"]

    runs = store.list_runs(kind="governance_action")
    assert any(run.request.get("operation") == "create_approval" for run in runs)
    assert any(run.request.get("operation") == "decide_approval" for run in runs)
