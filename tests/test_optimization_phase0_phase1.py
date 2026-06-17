from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase0_compatibility_baseline_endpoint():
    client, _audit_store = _client_with_audit_store()

    response = client.get("/optimization/compatibility-baseline")

    assert response.status_code == 200
    payload = response.json()
    assert payload["project"] == "AIRulesEngineO"
    assert payload["phase"] == "0"
    assert any(item["name"] == "URF catalog runtime" for item in payload["stable_interfaces"])
    assert any(item["area"] == "API compatibility" for item in payload["conflict_controls"])
    assert any("ruleset_hash" in gate for gate in payload["migration_gates"])


def test_phase1_optimize_returns_digest_obligations_and_audit_record():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "same-opt"},
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
            "tool_surface": ["search"],
            "data_classes": ["internal"],
        },
    )
    duplicate = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "same-opt"},
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
            "tool_surface": ["search"],
            "data_classes": ["internal"],
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert duplicate.json()["run_id"] == payload["run_id"]
    assert payload["operation"] == "optimize"
    assert payload["ruleset_hash"]
    assert payload["catalog_version"]
    assert payload["normalized_facts"]["tenant_id"] == "tenant-a"
    assert payload["matched_rules"]
    assert payload["obligations"]
    assert "approval_gate" in payload["required_tests"]
    assert payload["approval_requirements"]
    assert payload["telemetry_refs"]["span_name"] == "airulesengineo.optimization.optimize"
    assert audit_store.get(payload["run_id"]) is not None


def test_phase1_certify_blocks_when_findings_remain():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/certify",
        json={
            "tenant_id": "tenant-a",
            "app_id": "enterprise-workflow",
            "provider": "universal",
            "rule_type": "enterprise-automation",
            "facts": {
                "automation.enabled": True,
                "enterprise.rule_001.condition_detected": True,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["operation"] == "certify"
    assert payload["status"] == "blocked"
    assert "release_gate" in payload["required_tests"]
    assert payload["validation_result"]["certification_required"] is True


def test_phase1_validate_and_simulate_share_required_contract_fields():
    client, _audit_store = _client_with_audit_store()
    request = {
        "tenant_id": "tenant-a",
        "app_id": "chatbot-a",
        "provider": "openai",
        "rule_type": "token",
        "facts": {"max_tokens_set": True},
    }

    validate_response = client.post("/optimization/validate", json=request)
    simulate_response = client.post("/optimization/simulate", json=request)

    assert validate_response.status_code == 200
    assert simulate_response.status_code == 200
    for payload in [validate_response.json(), simulate_response.json()]:
        assert payload["ruleset_hash"]
        assert payload["catalog_version"]
        assert "normalized_facts" in payload
        assert "matched_rules" in payload
        assert "obligations" in payload
        assert "required_tests" in payload
        assert "approval_requirements" in payload
        assert "telemetry_refs" in payload
        assert "validation_result" in payload
        assert "audit_report" in payload
    assert validate_response.json()["operation"] == "validate"
    assert simulate_response.json()["operation"] == "simulate"
    assert simulate_response.json()["validation_result"]["certification_required"] is True


def test_phase1_idempotency_key_rejects_different_request_reuse():
    client, _audit_store = _client_with_audit_store()

    first = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "collision-key"},
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
        },
    )
    second = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "collision-key"},
        json={
            "tenant_id": "tenant-b",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
        },
    )

    assert first.status_code == 200
    assert second.status_code == 409
