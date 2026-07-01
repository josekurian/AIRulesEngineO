import base64
from datetime import UTC, datetime, timedelta
import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from rules_engine.api.app import create_app


def _b64url(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def _jwt(secret: str, claims: dict) -> str:
    header = {"alg": "HS256", "typ": "JWT"}
    header_b64 = _b64url(json.dumps(header, separators=(",", ":")).encode())
    payload_b64 = _b64url(json.dumps(claims, separators=(",", ":")).encode())
    signed = f"{header_b64}.{payload_b64}".encode()
    sig = _b64url(hmac.new(secret.encode(), signed, hashlib.sha256).digest())
    return f"{header_b64}.{payload_b64}.{sig}"


def test_auth_methods_route_exposes_api_key_jwt_and_oauth_matrix():
    client = TestClient(create_app())

    response = client.get("/auth/methods")

    assert response.status_code == 200
    body = response.json()
    assert set(body["strategies"]) == {"api_key", "jwt", "oauth"}
    assert "delegated authorization" in body["strategies"]["oauth"]["core_purpose"]
    assert "stateless" in body["strategies"]["jwt"]["core_purpose"]
    assert "static shared secret" in body["strategies"]["api_key"]["authentication_type"]


def test_auth_whoami_allows_anonymous_when_auth_not_configured():
    client = TestClient(create_app())

    response = client.get("/auth/whoami")

    assert response.status_code == 200
    assert response.json()["authenticated"] is False
    assert response.json()["principal"] is None


def test_api_key_auth_and_scope_enforcement(monkeypatch):
    monkeypatch.setenv(
        "AIRULESENGINE_API_KEYS_JSON",
        json.dumps(
            [
                {
                    "key": "key-governance",
                    "subject": "ops-service",
                    "scopes": ["governance.write"],
                    "key_id": "key_ops",
                }
            ]
        ),
    )
    client = TestClient(create_app())

    missing = client.post(
        "/approvals",
        json={"action_type": "disable_rule", "requested_by": "ops", "payload": {"rule_id": "TOK-U-001"}},
    )
    wrong_scope = client.post(
        "/catalogs/import/validate",
        json={"path": "/tmp/missing.json"},
        headers={"X-API-Key": "key-governance"},
    )
    ok = client.post(
        "/approvals",
        json={"action_type": "disable_rule", "requested_by": "ops", "payload": {"rule_id": "TOK-U-001"}},
        headers={"X-API-Key": "key-governance"},
    )

    assert missing.status_code == 401
    assert wrong_scope.status_code == 403
    assert ok.status_code == 200


def test_sensitive_supervision_routes_require_scoped_auth_when_configured(monkeypatch):
    monkeypatch.setenv(
        "AIRULESENGINE_API_KEYS_JSON",
        json.dumps(
            [
                {
                    "key": "supervisor-key",
                    "subject": "supervisor-service",
                    "scopes": ["audit.read", "optimization.write", "rules.write"],
                    "key_id": "key_supervisor",
                },
                {
                    "key": "audit-only-key",
                    "subject": "audit-service",
                    "scopes": ["audit.read"],
                    "key_id": "key_audit",
                },
            ]
        ),
    )
    client = TestClient(create_app())
    optimization_request = {
        "tenant_id": "tenant-a",
        "app_id": "chatbot-a",
        "provider": "openai",
        "rule_type": "token",
        "facts": {"max_tokens_set": True},
    }

    assert client.get("/audit/runs").status_code == 401
    assert client.post("/optimization/validate", json=optimization_request).status_code == 401
    assert client.post("/rules/review/run").status_code == 401

    wrong_scope = client.post(
        "/optimization/validate",
        json=optimization_request,
        headers={"X-API-Key": "audit-only-key"},
    )
    audit = client.get("/audit/runs", headers={"X-API-Key": "supervisor-key"})
    optimization = client.post(
        "/optimization/validate",
        json=optimization_request,
        headers={"X-API-Key": "supervisor-key"},
    )
    monitor = client.post("/rules/review/run", headers={"X-API-Key": "supervisor-key"})

    assert wrong_scope.status_code == 403
    assert audit.status_code == 200
    assert optimization.status_code == 200
    assert monitor.status_code == 200


def test_jwt_auth_supports_scoped_governance_access(monkeypatch):
    secret = "jwt-secret"
    monkeypatch.setenv("AIRULESENGINE_JWT_SECRET", secret)
    token = _jwt(
        secret,
        {
            "sub": "user-123",
            "scope": "approvals.write",
            "jti": "jwt-1",
            "exp": int((datetime.now(UTC) + timedelta(minutes=10)).timestamp()),
        },
    )
    client = TestClient(create_app())

    whoami = client.get("/auth/whoami", headers={"Authorization": f"Bearer {token}"})
    create = client.post(
        "/approvals",
        json={"action_type": "disable_rule", "requested_by": "lead", "payload": {"rule_id": "TOK-U-001"}},
        headers={"Authorization": f"Bearer {token}"},
    )

    assert whoami.status_code == 200
    assert whoami.json()["principal"]["auth_type"] == "jwt"
    assert whoami.json()["principal"]["subject"] == "user-123"
    assert create.status_code == 200


def test_oauth_bearer_token_supports_delegated_access(monkeypatch):
    monkeypatch.setenv(
        "AIRULESENGINE_OAUTH_TOKENS_JSON",
        json.dumps(
            [
                {
                    "access_token": "oauth-token-1",
                    "subject": "alice@example.com",
                    "client_id": "portal-app",
                    "scopes": ["overrides.write"],
                    "grant_type": "authorization_code",
                    "expires_at": (datetime.now(UTC) + timedelta(minutes=5)).isoformat(),
                    "refresh_token": "refresh-token-1",
                }
            ]
        ),
    )
    client = TestClient(create_app())

    whoami = client.get("/auth/whoami", headers={"Authorization": "Bearer oauth-token-1"})
    create = client.post(
        "/overrides",
        json={"rule_id": "TOK-U-001", "reason": "temporary change", "requested_by": "alice"},
        headers={"Authorization": "Bearer oauth-token-1"},
    )

    assert whoami.status_code == 200
    assert whoami.json()["principal"]["auth_type"] == "oauth"
    assert whoami.json()["principal"]["issued_to"] == "portal-app"
    assert create.status_code == 200
