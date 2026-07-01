from fastapi.testclient import TestClient

from rules_engine.ai.schemas import AgentFinding, AgentReport, AgentReportSummary
from rules_engine.api.app import RUNTIME_CATALOG_ID, create_app, get_report_agent


class FakeReportAgent:
    def __init__(self):
        self.requests = []

    def run(self, request):
        self.requests.append(request)
        return AgentReport(
            summary=AgentReportSummary(
                headline="Fake deterministic report",
                overall_risk="high",
                total_findings=1,
            ),
            findings=[
                AgentFinding(
                    rule_id="TOK-U-001",
                    title="max_tokens not set",
                    severity="critical",
                    category="output-control",
                    rationale="Injected fake report for API contract testing.",
                    recommendation="Set max_tokens.",
                    source="deterministic",
                )
            ],
            next_steps=["Set an explicit token cap."],
            tool_calls=[],
        )


def make_client(fake_agent=None):
    app = create_app()
    if fake_agent is not None:
        app.dependency_overrides[get_report_agent] = lambda: fake_agent
    return TestClient(app)


def test_openapi_schema_generates():
    client = make_client()

    response = client.get("/openapi.json")

    assert response.status_code == 200
    paths = response.json()["paths"]
    assert "/health" in paths
    assert "/evaluate/urf" in paths
    assert "/agents/evaluate" in paths


def test_health():
    client = make_client()

    response = client.get("/health", headers={"X-Request-ID": "req-health-test"})

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["api_version"] == "v1"
    assert body["catalog_rule_count"] == 639
    assert response.headers["X-Request-ID"] == "req-health-test"


def test_catalogs():
    client = make_client()

    response = client.get("/catalogs")

    assert response.status_code == 200
    catalog = response.json()["catalogs"][0]
    assert catalog["id"] == RUNTIME_CATALOG_ID
    assert catalog["rule_count"] == 639
    assert catalog["by_type"]["token"] == 144
    assert catalog["by_type"]["openai-tuning"] == 40
    assert catalog["by_type"]["security-tuning"] == 40


def test_catalog_rules_filtering_and_unknown_catalog_error_envelope():
    client = make_client()

    response = client.get(
        f"/catalogs/{RUNTIME_CATALOG_ID}/rules",
        params={"provider": "openai", "rule_type": "token", "severity": "critical", "limit": 5},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["catalog_id"] == RUNTIME_CATALOG_ID
    assert body["total_matches"] >= 1
    assert all(rule["provider"] in {"openai", "universal", "*"} for rule in body["rules"])

    missing = client.get("/catalogs/missing/rules")
    assert missing.status_code == 404
    assert missing.json()["error"] == "http_error"
    assert "Unknown catalog" in missing.json()["detail"]
    assert missing.json()["request_id"]
    assert missing.headers["X-Request-ID"] == missing.json()["request_id"]


def test_evaluate_urf_and_evaluate_alias():
    client = make_client()
    payload = {
        "facts": {"max_tokens_set": False},
        "provider": "openai",
        "rule_type": "token",
        "tags": ["universal"],
    }

    response = client.post("/evaluate/urf", json=payload, headers={"Idempotency-Key": "abc"})
    alias = client.post("/evaluate", json=payload)

    assert response.status_code == 200
    assert alias.status_code == 200
    body = response.json()
    assert body["api_version"] == "v1"
    assert body["evaluation"]["total_count"] > 0
    assert any(
        finding["source_rule_id"] == "TOK-U-001"
        for finding in body["evaluation"]["findings"]
    )


def test_agents_evaluate_uses_dependency_injected_agent():
    fake_agent = FakeReportAgent()
    client = make_client(fake_agent)

    response = client.post(
        "/agents/evaluate",
        json={
            "request_text": "Check token controls.",
            "facts": {"max_tokens_set": False},
            "provider": "openai",
            "rule_type": "token",
            "tags": ["universal"],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["report"]["summary"]["headline"] == "Fake deterministic report"
    assert fake_agent.requests[0].provider == "openai"


def test_agent_domain_evaluate_sets_rule_type_when_absent_and_rejects_unknown_domain():
    fake_agent = FakeReportAgent()
    client = make_client(fake_agent)

    response = client.post(
        "/agents/token/evaluate",
        json={"request_text": "Check token controls.", "facts": {"max_tokens_set": False}},
    )

    assert response.status_code == 200
    assert fake_agent.requests[0].rule_type == "token"

    missing = client.post(
        "/agents/unknown/evaluate",
        json={"request_text": "Check something."},
    )
    assert missing.status_code == 404
    assert "Unknown agent domain" in missing.json()["detail"]


def test_operations_and_placeholders():
    client = make_client()

    overrides = client.get("/overrides")
    self_tests = client.get("/self-tests")
    benchmarks = client.get("/benchmarks")
    audit = client.get("/audit/runs")

    assert overrides.status_code == 200
    assert overrides.json()["status"] == "available"
    assert overrides.json()["overrides"] == []
    assert overrides.json()["total"] == 0
    assert self_tests.json()["checks"]["rule_count"] == 639
    assert benchmarks.json()["benchmarks"]["rules_evaluated"] == 144
    assert audit.json()["runs"] == []
