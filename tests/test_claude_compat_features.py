from fastapi.testclient import TestClient

from rules_engine.api.app import create_app


def test_claude_compat_catalogs_and_metadata():
    client = TestClient(create_app())

    assert len(client.get("/api/catalog").json()) == 9
    assert len(client.get("/api/agent/catalog").json()) == 10
    assert client.get("/api/enterprise/catalog").json()[0]["rule_count"] == 100
    assert client.get("/api/workforce/catalog").json()[0]["rule_count"] == 100
    assert client.get("/api/workforce/roles").json()
    assert client.get("/api/workforce/skills").json()
    assert client.get("/api/workforce/test/rule-payloads").json()[0]["id"].startswith("WRK-")


def test_claude_compat_deterministic_evaluate_routes():
    client = TestClient(create_app())

    token = client.post(
        "/api/evaluate",
        json={"provider": "openai", "max_tokens_set": False},
    )
    agent = client.post(
        "/api/agent/evaluate",
        json={"provider": "openai", "max_iterations": 0, "guardrails_enabled": False},
    )
    enterprise = client.post(
        "/api/enterprise/evaluate",
        json={"automation_enabled": True, "triggered_rule_indices": [1]},
    )
    workforce = client.post(
        "/api/workforce/evaluate",
        json={"role": "AI Product Manager", "skills": {"ai_strategy": 0}},
    )

    assert token.status_code == 200
    assert token.json()["total_violations"] >= 1
    assert agent.status_code == 200
    assert agent.json()["rulesets"][0]["total_rules"] > 0
    assert enterprise.status_code == 200
    assert workforce.status_code == 200


def test_claude_compat_self_tests_and_urf_aliases():
    client = TestClient(create_app())

    self_test = client.get("/api/test/rules", params={"iterations": 1})
    all_test = client.get("/api/test/rules/all", params={"iterations": 1})
    urf_catalog = client.get("/api/urf/catalog", params={"rule_type": "token", "provider": "openai"})
    urf_rule = client.get(f"/api/urf/catalog/{urf_catalog.json()[0]['universal_rule_id']}")
    urf_eval = client.post("/api/urf/evaluate", json={"facts": {"max_tokens_set": False}, "rule_type": "token"})

    assert self_test.status_code == 200
    assert self_test.json()["total_rules"] == 144
    assert all_test.json()["total_rules"] == 559
    assert urf_catalog.status_code == 200
    assert urf_rule.status_code == 200
    assert urf_eval.status_code == 200
    assert urf_eval.json()["violation_count"] >= 1


def test_claude_compat_patch_clone_delete_rule_override():
    client = TestClient(create_app())

    patch = client.patch(
        "/api/rulesets/token-openai/rules/TOK-U-001",
        json={"name": "Patched max token rule"},
    )
    clone = client.post(
        "/api/rulesets/token-openai/rules/clone",
        json={
            "new_rule_id": "TOK-U-001-CLONE-TEST",
            "based_on": "TOK-U-001",
            "name": "Clone test",
            "description": "Clone test description",
        },
    )
    rules = client.get("/api/rulesets/token-openai/rules").json()
    delete_patch = client.delete("/api/rulesets/token-openai/rules/TOK-U-001")
    delete_clone = client.delete("/api/rulesets/token-openai/rules/TOK-U-001-CLONE-TEST")

    assert patch.status_code == 200
    assert patch.json()["is_patched"] is True
    assert clone.status_code == 200
    assert clone.json()["is_clone"] is True
    assert any(rule["id"] == "TOK-U-001-CLONE-TEST" for rule in rules)
    assert delete_patch.status_code == 200
    assert delete_clone.status_code == 200
