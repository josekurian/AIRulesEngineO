from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase5_memory_metadata_is_machine_enforced_and_tenant_scoped():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "agent-a",
            "provider": "openai",
            "rule_type": "agent",
            "facts": {"max_iterations_exceeded": False},
            "memory_policy_hash": "mem-v2",
            "orchestration_context": {
                "memory_scope": "cross_session",
                "retrieval_lane": "vector",
                "writeback_allowed": True,
                "writeback_mode": "approval_required",
                "memory_source_types": ["conversation", "retrieval", "tool-output"],
                "memory_ttl_hours": 72,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["memory_metadata"]["machine_enforced"] is True
    assert payload["memory_metadata"]["memory_scope"] == "cross_session"
    assert payload["memory_metadata"]["namespace_policy"]["tenant_id"] == "tenant-a"
    assert payload["memory_metadata"]["namespace_policy"]["memory_policy_hash"] == "mem-v2"
    assert payload["memory_metadata"]["retrieval_lane"] == "vector"
    assert payload["memory_metadata"]["writeback_policy"]["allowed"] is True
    assert payload["memory_metadata"]["stale_memory_controls"]["ttl_hours"] == 72
    assert payload["memory_metadata"]["poisoned_memory_controls"]["cross_tenant_reads_allowed"] is False
    assert payload["validation_result"]["memory_scope_enforced"] is True

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["memory_metadata"]["scope_id"] == payload["memory_metadata"]["scope_id"]


def test_phase5_cost_metadata_emits_budget_and_forecast_fields():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/simulate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
            "cost_budget": {"monthly_usd": 200.0, "alert_thresholds": [0.5, 0.75, 1.0]},
            "orchestration_context": {
                "estimated_input_tokens": 9000,
                "estimated_output_tokens": 2500,
                "estimated_reasoning_tokens": 3000,
                "estimated_retrieval_tokens": 1000,
                "estimated_memory_tokens": 500,
                "monthly_requests": 5000,
                "audit_evidence_attached": True,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["cost_metadata"]["token_estimates"]["input_tokens"] == 9000
    assert payload["cost_metadata"]["token_estimates"]["total_tokens"] == 16000
    assert payload["cost_metadata"]["cost_budget"]["monthly_usd"] == 200.0
    assert payload["cost_metadata"]["monthly_forecast_usd"] > 0
    assert payload["cost_metadata"]["within_budget"] is False
    assert payload["validation_result"]["cost_within_budget"] is False
    assert payload["telemetry_refs"]["monthly_forecast_usd"] == payload["cost_metadata"]["monthly_forecast_usd"]

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["cost_metadata"]["monthly_forecast_usd"] == payload["cost_metadata"]["monthly_forecast_usd"]
