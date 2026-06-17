from fastapi.testclient import TestClient

from rules_engine.api.app import create_app, get_audit_store
from rules_engine.governance import InMemoryAuditStore


def _client_with_audit_store():
    app = create_app()
    audit_store = InMemoryAuditStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    return TestClient(app), audit_store


def test_phase11_optimization_response_includes_rollout_governance_controls():
    client, audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/optimize",
        json={
            "tenant_id": "tenant-a",
            "app_id": "enterprise-rollout",
            "provider": "openai",
            "rule_type": "openai-tuning",
            "facts": {"model_not_gpt55_baseline": True},
            "orchestration_context": {
                "target_environment": "prod",
                "weekly_rule_refresh_enabled": True,
                "changed_rules": 4,
                "diff_report_id": "diff-001",
                "memory_scope": "cross_session",
                "memory_review_status": "scheduled",
                "pending_review_items": 3,
                "fine_tuning_candidate": True,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    rollout = payload["rollout_governance"]
    assert rollout["governance_id"]
    assert rollout["onboarding"]["status"] == "ready"
    assert rollout["app_profile"]["environment"] == "prod"
    assert rollout["weekly_refresh"]["enabled"] is True
    assert rollout["weekly_refresh"]["diff_report"]["changed_rules"] == 4
    assert rollout["memory_review"]["required"] is True
    assert rollout["feedback_api"]["tenant_isolated"] is True
    assert rollout["review_queue"]["pending_items"] == 3
    assert rollout["fine_tuning_candidate"]["privacy_screening_required"] is True
    assert rollout["learning_controls"]["governed"] is True
    assert rollout["learning_controls"]["feedback_can_train_without_review"] is False
    assert payload["validation_result"]["learning_loop_governed"] is True

    record = audit_store.get(payload["run_id"])
    assert record is not None
    assert record.cost_estimate["rollout_governance"]["governance_id"] == rollout["governance_id"]


def test_phase11_rollout_governance_endpoint_returns_controlled_learning_view():
    client, _audit_store = _client_with_audit_store()

    response = client.post(
        "/optimization/rollout-governance",
        json={
            "tenant_id": "tenant-a",
            "app_id": "enterprise-rollout",
            "provider": "openai",
            "rule_type": "token",
            "orchestration_context": {
                "target_environment": "stage",
                "weekly_rule_refresh_enabled": False,
                "memory_scope": "none",
                "fine_tuning_candidate": False,
                "pending_review_items": 1,
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["onboarding"]["sdk_ready"] is True
    assert payload["app_profile"]["environment"] == "stage"
    assert payload["weekly_refresh"]["enabled"] is False
    assert payload["memory_review"]["required"] is False
    assert payload["review_queue"]["human_review_required"] is True
    assert payload["fine_tuning_candidate"]["rollback_required"] is True
    assert payload["learning_controls"]["tenant_isolation_enforced"] is True
