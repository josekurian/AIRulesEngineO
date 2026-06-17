from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase10_optimization_response_includes_operations_dashboard():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "ops-agent",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "cost_budget": {"monthly_usd": 1000.0},
            "orchestration_context": {
                "cache_hit_rate": 0.72,
                "latency_p99_ms": 880,
                "adapter_error_rate": 0.007,
                "release_pass_rate": 0.95,
                "monthly_token_burn": 1200000,
                "load_tests_configured": True,
                "load_test_result": "pass",
                "rollback_drills_configured": True,
                "rollback_drill_result": "pass",
                "rollback_drill_run_id": "rb-001",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    ops = payload["operations_dashboard"]
    assert ops["dashboard_id"]
    assert ops["slo_dashboard"]["observable"] is True
    assert ops["cache_efficiency"]["hit_rate"] == 0.72
    assert ops["cache_efficiency"]["miss_rate"] == 0.28
    assert ops["adapter_health"]["adapter_error_rate"] == 0.007
    assert ops["release_governance"]["release_pass_rate"] == 0.95
    assert ops["release_governance"]["audit_export"]["available"] is True
    assert ops["release_governance"]["load_tests"]["configured"] is True
    assert ops["release_governance"]["rollback_drills"]["last_run_id"] == "rb-001"
    assert payload["validation_result"]["operations_observable"] is True

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["operations_dashboard"]["dashboard_id"] == ops["dashboard_id"]


def test_phase10_operations_dashboard_endpoint_returns_cost_governance_view():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/operations-dashboard",
        json={
            "tenant_id": "tenant-a",
            "app_id": "ops-agent",
            "provider": "openai",
            "rule_type": "token",
            "cost_budget": {"monthly_usd": 150.0},
            "orchestration_context": {
                "monthly_requests": 10000,
                "estimated_input_tokens": 12000,
                "estimated_output_tokens": 2000,
                "estimated_reasoning_tokens": 1000,
                "estimated_retrieval_tokens": 1000,
                "estimated_memory_tokens": 1000,
                "latency_p99_ms": 1400,
                "adapter_error_rate": 0.03,
                "release_pass_rate": 0.7,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["slo_dashboard"]["current"]["latency_p99_ms"] == 1400
    assert payload["adapter_health"]["adapter_error_rate"] == 0.03
    assert payload["cost_forecast"]["monthly_usd"] > payload["cost_forecast"]["budget_usd"]
    assert payload["cost_forecast"]["within_budget"] is False
    assert payload["release_governance"]["audit_export"]["format"] == "json"
