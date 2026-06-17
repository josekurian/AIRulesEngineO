from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase7_validate_emits_prompt_diff_and_readiness_metadata():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/validate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "prompt-builder",
            "provider": "openai",
            "rule_type": "openai-tuning",
            "facts": {"model_not_gpt55_baseline": True},
            "orchestration_context": {
                "prompt_version": "v2",
                "parent_prompt_version": "v1",
                "changed_prompt_sections": ["instructions", "guardrails"],
                "eval_score": 0.84,
                "rollback_pointer": "rollback:v1",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["prompt_diff"]["prompt_version"] == "v2"
    assert payload["prompt_diff"]["parent_version"] == "v1"
    assert payload["prompt_diff"]["diff_metadata"]["changed_sections"] == ["guardrails", "instructions"]
    assert payload["promotion_readiness"]["production_promotable"] is False
    assert payload["promotion_readiness"]["promotion_gate_status"] == "shadow_only"
    assert payload["shadow_comparison"]["shadow_mode_active"] is False

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["prompt_diff"]["prompt_version"] == "v2"


def test_phase7_simulate_uses_non_user_visible_shadow_package_and_comparison_report():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/simulate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "prompt-builder",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "shadow_mode": True,
            "orchestration_context": {
                "baseline_ruleset_hash": "baseline_123",
                "audit_evidence_attached": True,
                "release_gate_passed": True,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["shadow_comparison"]["shadow_mode_active"] is True
    assert payload["shadow_comparison"]["shadow_package_visible_to_users"] is False
    assert payload["shadow_comparison"]["shadow_package_id"]
    assert payload["shadow_comparison"]["comparison_report"]["status"] == "shadow-only"
    assert payload["validation_result"]["shadow_mode_active"] is True


def test_phase7_certify_is_required_for_production_promotion():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/certify",
        json={
            "tenant_id": "tenant-a",
            "app_id": "prompt-builder",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "orchestration_context": {
                "schema_validated": True,
                "audit_evidence_attached": True,
                "release_gate_passed": True,
                "eval_score": 0.93,
                "rollback_pointer": "rollback:v1",
                "prompt_version": "v3",
                "parent_prompt_version": "v2",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "succeeded"
    assert payload["promotion_readiness"]["certification_required"] is True
    assert payload["promotion_readiness"]["certification_passed"] is True
    assert payload["promotion_readiness"]["production_promotable"] is True
    assert payload["promotion_readiness"]["promotion_gate_status"] == "approved"
    assert payload["telemetry_refs"]["promotion_gate_status"] == "approved"
