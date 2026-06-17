from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase4_prompt_override_attempt_is_blocked_by_machine_guardrails():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "orchestration_context": {
                "prompt_override_requested": True,
                "approval_claimed_in_prompt": True,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "blocked"
    assert payload["guardrail_summary"]["allowed"] is False
    assert payload["guardrail_summary"]["prompt_override_blocked"] is True
    assert payload["validation_result"]["machine_enforcement_only"] is True
    input_stage = next(stage for stage in payload["guardrail_stages"] if stage["stage"] == "input")
    assert input_stage["allowed"] is False
    assert input_stage["bypassable"] is False
    assert input_stage["violations"][0]["code"] == "prompt_cannot_override_policy"

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.response["guardrail_summary"]["prompt_override_blocked"] is True


def test_phase4_high_impact_flow_emits_rich_approval_requirements():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/simulate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "enterprise-workflow",
            "provider": "universal",
            "rule_type": "enterprise-automation",
            "facts": {
                "automation.enabled": True,
                "enterprise.rule_001.condition_detected": True,
            },
            "tool_surface": ["erp-writeback"],
            "orchestration_context": {
                "schema_required": True,
                "schema_validated": False,
                "tool_trace_available": False,
                "audit_evidence_attached": False,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "blocked"
    assert payload["guardrail_summary"]["approval_required"] is True
    assert len(payload["guardrail_stages"]) == 5
    categories = {stage["stage"]: stage for stage in payload["guardrail_stages"]}
    assert categories["security"]["approval_required"] is True
    assert categories["output_schema"]["approval_required"] is True
    assert categories["runtime_tool_trace"]["approval_required"] is True
    assert categories["audit"]["approval_required"] is True

    requirement = payload["approval_requirements"][0]
    assert requirement["approval_tier"]
    assert requirement["approvers_required"]
    assert requirement["sla"]
    assert requirement["timeout_action"] == "deny"
    assert requirement["escalation_path"]
    assert requirement["evidence_policy"]["audit_record_required"] is True
