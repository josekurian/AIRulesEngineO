from fastapi.testclient import TestClient

from rules_engine.api.app import create_app


def test_openapi_docs_include_request_and_response_examples():
    client = TestClient(create_app())
    schema = client.get("/openapi.json").json()

    evaluate = schema["paths"]["/evaluate/urf"]["post"]
    assert "Request:" in evaluate["description"]
    assert "Response:" in evaluate["description"]
    assert evaluate["requestBody"]["content"]["application/json"]["example"]["rule_type"] == "token"
    assert evaluate["responses"]["200"]["content"]["application/json"]["example"]["evaluation"]["score"] == 94.12


def test_openapi_docs_describe_catalog_and_self_test_routes():
    client = TestClient(create_app())
    schema = client.get("/openapi.json").json()

    catalogs = schema["paths"]["/catalogs"]["get"]
    self_test = schema["paths"]["/api/test/rules/all"]["get"]
    patch_rule = schema["paths"]["/api/rulesets/{ruleset_id}/rules/{rule_id}"]["patch"]

    assert catalogs["summary"] == "List configured catalogs"
    assert catalogs["responses"]["200"]["content"]["application/json"]["example"]["catalogs"][0]["rule_count"] == 639
    assert self_test["summary"] == "Run rule coverage and benchmark self-test"
    assert self_test["responses"]["200"]["content"]["application/json"]["example"]["total_rules"] == 559
    assert patch_rule["requestBody"]["content"]["application/json"]["example"]["severity"] == "warning"


def test_swagger_docs_include_home_navigation():
    client = TestClient(create_app())
    response = client.get("/docs")

    assert response.status_code == 200
    assert 'href="/"' in response.text
    assert "Back to AIRulesEngineO Home" in response.text
