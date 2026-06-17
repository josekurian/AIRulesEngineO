from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase9_optimization_response_includes_signed_agent_identity():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "runtime-agent",
            "provider": "openai",
            "rule_type": "agent",
            "facts": {"max_iterations_exceeded": False},
            "tool_surface": ["search_rules", "mcp"],
            "memory_policy_hash": "mem-v3",
            "security_policy_hash": "sec-v3",
            "orchestration_context": {
                "agent_id": "agent-42",
                "memory_scope": "cross_session",
                "retrieval_lane": "vector",
                "identity_expires_at": "2026-07-01T00:00:00Z",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    identity = payload["agent_identity"]
    assert identity["agent_identity_id"]
    assert identity["signed_token"]
    assert identity["agent_id"] == "agent-42"
    assert identity["tool_scopes"] == ["mcp", "search_rules"]
    assert "cross_session" in identity["memory_scopes"]
    assert identity["autonomy_tier"] in {"bounded", "human-supervised", "read-only"}
    assert identity["policy_hashes"]["security_policy_hash"] == "sec-v3"
    assert payload["runtime_enforcement"]["decision"] == "allow"
    assert payload["validation_result"]["runtime_permissions_enforced"] is True

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["agent_identity"]["agent_identity_id"] == identity["agent_identity_id"]


def test_phase9_runtime_enforcement_rejects_ungranted_scope_or_policy_hash_mismatch():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/runtime-identity",
        json={
            "tenant_id": "tenant-a",
            "app_id": "runtime-agent",
            "provider": "openai",
            "rule_type": "token",
            "tool_surface": ["erp-writeback"],
            "security_policy_hash": "sec-v1",
            "memory_policy_hash": "mem-v1",
            "orchestration_context": {
                "memory_scope": "cross_session",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["runtime_enforcement"]["decision"] == "allow"

    blocked = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "runtime-agent",
            "provider": "openai",
            "rule_type": "token",
            "tool_surface": ["erp-writeback"],
            "security_policy_hash": "sec-v1",
            "memory_policy_hash": "mem-v1",
            "orchestration_context": {
                "memory_scope": "tenant-global",
            },
        },
    )

    assert blocked.status_code == 200
    blocked_payload = blocked.json()
    assert blocked_payload["status"] == "blocked"
    assert blocked_payload["runtime_enforcement"]["decision"] == "reject"
    assert "memory_scope_not_granted" in blocked_payload["runtime_enforcement"]["rejection_reasons"]
