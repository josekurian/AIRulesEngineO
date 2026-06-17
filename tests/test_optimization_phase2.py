from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase2_response_includes_provider_policy_and_cache_metadata():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
            "tool_surface": ["search", "calculator"],
            "data_classes": ["internal"],
            "model_policy": {
                "model": "gpt-5.5",
                "routing_lane": "quality",
                "fallback_models": ["gpt-5-mini"],
            },
            "cache_policy": {"semantic_enabled": True, "privacy_approved": True},
            "security_policy_hash": "sec-v1",
            "memory_policy_hash": "mem-v1",
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["provider_model_policy"]["provider"] == "openai"
    assert payload["provider_model_policy"]["model"] == "gpt-5.5"
    assert payload["provider_model_policy"]["routing_lane"] == "quality"
    assert payload["cache_metadata"]["strategy"] == "exact-first"
    assert payload["cache_metadata"]["semantic_cache"]["enabled"] is True
    assert payload["cache_metadata"]["cross_tenant_reuse_allowed"] is False
    assert payload["telemetry_refs"]["exact_cache_key"] == payload["cache_metadata"]["exact_cache_key"]

    audit_record = audit_store.get(payload["run_id"])
    assert audit_record is not None
    assert audit_record.cost_estimate["cache_metadata"]["exact_cache_key"] == payload["cache_metadata"]["exact_cache_key"]
    assert audit_record.cost_estimate["provider_model_policy"]["policy_hash"] == payload["provider_model_policy"]["policy_hash"]


def test_phase2_exact_cache_key_changes_across_tenant_and_policy_boundaries():
    client, _audit_store = _client_with_audit_store()
    base_request = {
        "tenant_id": "tenant-a",
        "app_id": "chatbot-a",
        "provider": "openai",
        "rule_type": "token",
        "facts": {"max_tokens_set": True},
        "tool_surface": ["search"],
        "data_classes": ["internal"],
        "model_policy": {"model": "gpt-5.5"},
        "security_policy_hash": "sec-v1",
        "memory_policy_hash": "mem-v1",
    }

    first = client.post("/optimization/validate", json=base_request).json()
    other_tenant = client.post(
        "/optimization/validate",
        json={**base_request, "tenant_id": "tenant-b"},
    ).json()
    other_security_policy = client.post(
        "/optimization/validate",
        json={**base_request, "security_policy_hash": "sec-v2"},
    ).json()
    other_model_policy = client.post(
        "/optimization/validate",
        json={**base_request, "model_policy": {"model": "gpt-5-mini"}},
    ).json()

    first_key = first["cache_metadata"]["exact_cache_key"]
    assert other_tenant["cache_metadata"]["exact_cache_key"] != first_key
    assert other_security_policy["cache_metadata"]["exact_cache_key"] != first_key
    assert other_model_policy["cache_metadata"]["exact_cache_key"] != first_key


def test_phase2_semantic_cache_requires_privacy_gate_and_safe_data_classes():
    client, _audit_store = _client_with_audit_store()

    no_privacy = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "data_classes": ["internal"],
            "cache_policy": {"semantic_enabled": True, "privacy_approved": False},
        },
    ).json()
    sensitive_data = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "data_classes": ["pii"],
            "cache_policy": {"semantic_enabled": True, "privacy_approved": True},
        },
    ).json()

    assert no_privacy["cache_metadata"]["semantic_cache"]["enabled"] is False
    assert "privacy_approval_missing" in no_privacy["cache_metadata"]["semantic_cache"]["denial_reasons"]
    assert sensitive_data["cache_metadata"]["semantic_cache"]["enabled"] is False
    assert "sensitive_data_class" in sensitive_data["cache_metadata"]["semantic_cache"]["denial_reasons"]
