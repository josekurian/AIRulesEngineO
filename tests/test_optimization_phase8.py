from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase8_optimization_response_includes_mcp_capability_registry():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "capability-hub",
            "provider": "openai",
            "rule_type": "openai-tuning",
            "facts": {"mcp_policy_missing": True},
            "tool_surface": ["mcp", "db-write"],
            "capability_requirements": ["search_rules", "evaluate_urf_catalog"],
            "orchestration_context": {
                "memory_scope": "cross_session",
                "retrieval_lane": "vector",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    registry = payload["capability_registry"]
    assert registry["mcp_first_class"] is True
    assert registry["openapi_compatibility_preserved"] is True
    assert registry["tool_registry_compatibility_preserved"] is True
    assert registry["registry_id"]
    capability_names = {item["name"] for item in registry["capabilities"]}
    assert "mcp" in capability_names
    assert "search_rules" in capability_names
    mcp_record = next(item for item in registry["capabilities"] if item["name"] == "mcp")
    assert mcp_record["record_type"] == "mcp"
    assert mcp_record["memory_needs"]["memory_scope"] == "cross_session"
    assert payload["validation_result"]["mcp_capability_records_present"] is True

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["capability_registry"]["registry_id"] == registry["registry_id"]


def test_phase8_capabilities_endpoint_returns_additive_registry_view():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/capabilities",
        json={
            "tenant_id": "tenant-a",
            "app_id": "capability-hub",
            "provider": "openai",
            "rule_type": "token",
            "tool_surface": ["mcp", "erp-writeback"],
            "capability_requirements": ["evaluate_urf_catalog"],
            "orchestration_context": {
                "memory_scope": "session",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["mcp_first_class"] is True
    assert payload["openapi_compatibility_preserved"] is True
    names = {item["name"] for item in payload["capabilities"]}
    assert {"mcp", "erp-writeback", "evaluate_urf_catalog"} <= names
    eval_tool = next(item for item in payload["capabilities"] if item["name"] == "evaluate_urf_catalog")
    assert eval_tool["tool_registry_compatible"] is True
    assert eval_tool["input_schema"]["type"] == "object"
