from fastapi.testclient import TestClient

from rules_engine.api.app import (
    create_app,
    get_audit_store,
    get_optimization_job_store,
)
from rules_engine.governance import InMemoryAuditStore
from rules_engine.optimization import InMemoryOptimizationJobStore


def _client_with_stores():
    app = create_app()
    audit_store = InMemoryAuditStore()
    job_store = InMemoryOptimizationJobStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    app.dependency_overrides[get_optimization_job_store] = lambda: job_store
    return TestClient(app), audit_store, job_store


def test_phase3_async_submit_returns_job_and_polling_result():
    client, audit_store, _job_store = _client_with_stores()

    submit = client.post(
        "/optimization/simulate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False},
            "response_mode": "async",
            "webhook_url": "https://example.invalid/hooks/optimization",
        },
    )

    assert submit.status_code == 200
    job = submit.json()
    assert job["job_id"].startswith("optjob_")
    assert job["status"] in {"succeeded", "blocked"}
    assert job["polling_url"] == f"/optimization/jobs/{job['job_id']}"
    assert job["events_url"] == f"/optimization/jobs/{job['job_id']}/events"
    assert job["webhook"]["enabled"] is True
    assert job["partial_failure_policy"]["mode"] == "fail_closed_for_certification"
    assert [event["stage"] for event in job["progress"]] == [
        "validation",
        "security",
        "memory",
        "rules",
        "prompt_compiled",
        "complete",
    ]
    assert job["response"]["operation"] == "simulate"

    polled = client.get(job["polling_url"])
    assert polled.status_code == 200
    assert polled.json()["job_id"] == job["job_id"]
    assert audit_store.get(job["run_id"]) is not None


def test_phase3_sse_events_expose_deterministic_progress_stages():
    client, _audit_store, _job_store = _client_with_stores()

    submit = client.post(
        "/optimization/validate",
        json={
            "tenant_id": "tenant-a",
            "app_id": "chatbot-a",
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": True},
            "response_mode": "stream",
        },
    )
    job = submit.json()

    events = client.get(job["events_url"])

    assert events.status_code == 200
    assert events.headers["content-type"].startswith("text/event-stream")
    body = events.text
    assert "event: validation" in body
    assert "event: prompt_compiled" in body
    assert "event: complete" in body


def test_phase3_async_idempotency_replays_same_job_response():
    client, _audit_store, _job_store = _client_with_stores()
    request = {
        "tenant_id": "tenant-a",
        "app_id": "chatbot-a",
        "provider": "openai",
        "rule_type": "token",
        "facts": {"max_tokens_set": False},
        "response_mode": "async",
    }

    first = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "async-job-1"},
        json=request,
    )
    duplicate = client.post(
        "/optimization/optimize",
        headers={"Idempotency-Key": "async-job-1"},
        json=request,
    )

    assert first.status_code == 200
    assert duplicate.status_code == 200
    assert duplicate.json()["job_id"] == first.json()["job_id"]
    assert duplicate.json()["run_id"] == first.json()["run_id"]
