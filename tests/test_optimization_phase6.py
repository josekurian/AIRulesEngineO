from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase6_final_ruleset_digest_is_emitted_and_auditable():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "codex-agent",
            "provider": "openai",
            "rule_type": "openai-tuning",
            "facts": {
                "model_not_gpt55_baseline": True,
                "cache_prefix_unstable": True,
                "prompt_cache_key_missing": True,
                "cached_tokens_not_logged": True,
            },
            "tool_surface": ["web-search", "mcp"],
            "orchestration_context": {
                "memory_scope": "cross_session",
                "retrieval_lane": "vector",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    digest = payload["final_ruleset_digest"]
    assert digest["digest_id"]
    assert digest["reproducible"] is True
    assert digest["ruleset_hash"] == payload["ruleset_hash"]
    assert digest["rule_count"] == len(payload["matched_rules"])
    assert digest["obligation_count"] == len(payload["obligations"])
    assert digest["required_test_count"] == len(payload["required_tests"])
    assert "openai-tuning" in digest["domain_coverage"]["rule_types"]
    assert "memory" in digest["future_domain_slots"]
    assert payload["validation_result"]["final_ruleset_reproducible"] is True
    assert payload["telemetry_refs"]["final_ruleset_digest_id"] == digest["digest_id"]

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["final_ruleset_digest"]["digest_id"] == digest["digest_id"]


def test_phase6_required_test_mapping_expands_by_category_and_severity():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/simulate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "security-agent",
            "provider": "universal",
            "rule_type": "security-tuning",
            "facts": {
                "untrusted_content_not_isolated": True,
                "training_data_provenance_missing": True,
                "vector_store_access_controls_missing": True,
            },
            "tool_surface": ["mcp", "db-write"],
            "orchestration_context": {
                "memory_scope": "cross_session",
                "memory_source_types": ["retrieval"],
                "tool_trace_available": True,
                "audit_evidence_attached": True,
            },
        },
    )

    assert response.status_code == 200
    required_tests = set(response.json()["required_tests"])
    assert "security_redteam" in required_tests
    assert "control_mapping_review" in required_tests
    assert "tool_permission_review" in required_tests
    assert "tool_trace_simulation" in required_tests
    assert "memory_scope_review" in required_tests
    assert "poisoned_memory_scan" in required_tests
    assert "retrieval_quality_eval" in required_tests
    assert "critical_path_certification" in required_tests
