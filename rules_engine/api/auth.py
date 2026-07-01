"""Authentication and authorization helpers for API key, JWT, and OAuth flows."""

from __future__ import annotations

import base64
from datetime import UTC, datetime
import hashlib
import hmac
import json
import os
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


AuthType = Literal["api_key", "jwt", "oauth"]


class AuthPrincipal(BaseModel):
    """Authenticated caller identity plus granted scopes."""

    model_config = ConfigDict(extra="forbid")

    auth_type: AuthType
    subject: str
    scopes: list[str] = Field(default_factory=list)
    issued_to: str | None = None
    token_id: str | None = None
    expires_at: datetime | None = None
    claims: dict[str, Any] = Field(default_factory=dict)

    def has_scope(self, scope: str) -> bool:
        granted = set(self.scopes)
        if "*" in granted or scope in granted:
            return True
        prefix = scope.split(".")[0]
        return f"{prefix}.*" in granted


class ApiKeyRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    key: str
    subject: str = "api-key-client"
    scopes: list[str] = Field(default_factory=lambda: ["*"])
    key_id: str | None = None
    expires_at: datetime | None = None


class OAuthTokenRecord(BaseModel):
    model_config = ConfigDict(extra="forbid")

    access_token: str
    subject: str
    client_id: str
    scopes: list[str] = Field(default_factory=list)
    expires_at: datetime | None = None
    refresh_token: str | None = None
    grant_type: str = "authorization_code"


def auth_is_configured() -> bool:
    return any(
        [
            os.getenv("AIRULESENGINE_API_KEY"),
            os.getenv("AIRULESENGINE_API_KEYS_JSON"),
            os.getenv("AIRULESENGINE_JWT_SECRET"),
            os.getenv("AIRULESENGINE_OAUTH_TOKENS_JSON"),
        ]
    )


def authenticate_headers(
    *,
    x_api_key: str | None = None,
    authorization: str | None = None,
) -> AuthPrincipal | None:
    """Authenticate the request headers when auth is configured."""

    api_keys = _load_api_keys()
    oauth_tokens = _load_oauth_tokens()
    jwt_secret = os.getenv("AIRULESENGINE_JWT_SECRET")

    if not auth_is_configured():
        return None

    bearer = None
    if authorization:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() == "bearer" and token:
            bearer = token.strip()

    if x_api_key:
        principal = _authenticate_api_key(x_api_key, api_keys)
        if principal is not None:
            return principal

    if bearer:
        principal = _authenticate_api_key(bearer, api_keys)
        if principal is not None:
            return principal
        if jwt_secret and bearer.count(".") == 2:
            return _authenticate_jwt(bearer, jwt_secret)
        principal = _authenticate_oauth_token(bearer, oauth_tokens)
        if principal is not None:
            return principal

    raise PermissionError("Missing or invalid credentials.")


def supported_auth_matrix() -> dict[str, Any]:
    """Return a static comparison matrix for supported auth strategies."""

    return {
        "api_key": {
            "core_purpose": "simple request identification and service-to-service access",
            "authentication_type": "static shared secret",
            "security_level": "basic when rotated and scoped; weak if exposed or reused broadly",
            "use_cases": [
                "internal services",
                "low-risk integrations",
                "simple automation entry points",
            ],
            "token_management": [
                "manual rotation",
                "server-side storage of hashed key material recommended",
                "no embedded user identity unless attached by policy",
            ],
            "scalability": "good for small integrations, limited for delegated user context",
            "complexity": "low",
            "best_for": "service accounts and controlled internal APIs",
            "tools_and_platforms": ["custom integrations", "internal automation", "provider API keys"],
        },
        "jwt": {
            "core_purpose": "stateless identity and scoped claims transfer",
            "authentication_type": "signed bearer token",
            "security_level": "strong when signature, expiry, issuer, and audience are validated",
            "use_cases": [
                "microservices",
                "distributed systems",
                "user or workload identity propagation",
            ],
            "token_management": [
                "short-lived tokens",
                "embedded expiry and scopes",
                "no server-side session required for validation",
            ],
            "scalability": "high for distributed and stateless systems",
            "complexity": "medium",
            "best_for": "scoped service or user authorization across systems",
            "tools_and_platforms": ["OIDC providers", "Auth0", "Okta", "Azure AD"],
        },
        "oauth": {
            "core_purpose": "delegated authorization without sharing user credentials",
            "authentication_type": "access token issued by an authorization server",
            "security_level": "strong with grant flow, consent, scope, and expiry controls",
            "use_cases": [
                "third-party integrations",
                "social login",
                "delegated user access",
            ],
            "token_management": [
                "access and refresh tokens",
                "scoped delegated permissions",
                "authorization-code and client-credentials style flows",
            ],
            "scalability": "high with centralized auth servers and delegated trust",
            "complexity": "high",
            "best_for": "external integrations and user-consented delegated access",
            "tools_and_platforms": ["Auth0", "Okta", "Google", "Microsoft Entra", "Supabase Auth"],
        },
    }


def _authenticate_api_key(key: str, records: list[ApiKeyRecord]) -> AuthPrincipal | None:
    current = datetime.now(UTC)
    for record in records:
        if hmac.compare_digest(record.key, key) and (
            record.expires_at is None or record.expires_at > current
        ):
            return AuthPrincipal(
                auth_type="api_key",
                subject=record.subject,
                scopes=record.scopes,
                token_id=record.key_id,
                expires_at=record.expires_at,
                claims={"key_id": record.key_id, "subject": record.subject},
            )
    return None


def _authenticate_oauth_token(token: str, records: list[OAuthTokenRecord]) -> AuthPrincipal | None:
    current = datetime.now(UTC)
    for record in records:
        if hmac.compare_digest(record.access_token, token) and (
            record.expires_at is None or record.expires_at > current
        ):
            return AuthPrincipal(
                auth_type="oauth",
                subject=record.subject,
                issued_to=record.client_id,
                scopes=record.scopes,
                expires_at=record.expires_at,
                claims={
                    "client_id": record.client_id,
                    "grant_type": record.grant_type,
                    "refresh_token_present": bool(record.refresh_token),
                },
            )
    return None


def _authenticate_jwt(token: str, secret: str) -> AuthPrincipal:
    header_b64, payload_b64, signature_b64 = token.split(".")
    signed = f"{header_b64}.{payload_b64}".encode()
    expected = _b64url_encode(hmac.new(secret.encode(), signed, hashlib.sha256).digest())
    if not hmac.compare_digest(expected, signature_b64):
        raise PermissionError("Invalid JWT signature.")

    header = json.loads(_b64url_decode(header_b64))
    if header.get("alg") != "HS256":
        raise PermissionError("Unsupported JWT algorithm.")

    claims = json.loads(_b64url_decode(payload_b64))
    _validate_registered_claims(claims)
    scopes = _extract_scopes(claims)
    return AuthPrincipal(
        auth_type="jwt",
        subject=str(claims.get("sub") or claims.get("client_id") or "jwt-subject"),
        issued_to=claims.get("azp") or claims.get("client_id"),
        scopes=scopes,
        token_id=claims.get("jti"),
        expires_at=_timestamp_to_datetime(claims.get("exp")),
        claims=claims,
    )


def _validate_registered_claims(claims: dict[str, Any]) -> None:
    now = datetime.now(UTC).timestamp()
    exp = claims.get("exp")
    if exp is not None and float(exp) <= now:
        raise PermissionError("JWT expired.")
    nbf = claims.get("nbf")
    if nbf is not None and float(nbf) > now:
        raise PermissionError("JWT not yet valid.")
    issuer = os.getenv("AIRULESENGINE_JWT_ISSUER")
    audience = os.getenv("AIRULESENGINE_JWT_AUDIENCE")
    if issuer and claims.get("iss") != issuer:
        raise PermissionError("JWT issuer mismatch.")
    if audience:
        aud = claims.get("aud")
        if isinstance(aud, list):
            if audience not in aud:
                raise PermissionError("JWT audience mismatch.")
        elif aud != audience:
            raise PermissionError("JWT audience mismatch.")


def _extract_scopes(claims: dict[str, Any]) -> list[str]:
    scopes = claims.get("scopes")
    if isinstance(scopes, list):
        return [str(item) for item in scopes]
    scope = claims.get("scope")
    if isinstance(scope, str):
        return [item for item in scope.split() if item]
    return []


def _load_api_keys() -> list[ApiKeyRecord]:
    raw = os.getenv("AIRULESENGINE_API_KEYS_JSON")
    if raw:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            payload = [payload]
        return [ApiKeyRecord.model_validate(item) for item in payload]
    single = os.getenv("AIRULESENGINE_API_KEY")
    if single:
        return [ApiKeyRecord(key=single)]
    return []


def _load_oauth_tokens() -> list[OAuthTokenRecord]:
    raw = os.getenv("AIRULESENGINE_OAUTH_TOKENS_JSON")
    if not raw:
        return []
    payload = json.loads(raw)
    if isinstance(payload, dict):
        payload = [payload]
    return [OAuthTokenRecord.model_validate(item) for item in payload]


def _b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode()


def _b64url_decode(value: str) -> str:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode((value + padding).encode()).decode()


def _timestamp_to_datetime(value: Any) -> datetime | None:
    if value is None:
        return None
    return datetime.fromtimestamp(float(value), tz=UTC)
