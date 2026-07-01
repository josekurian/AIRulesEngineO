# Authentication and Authorization

AIRulesEngineO supports three local API authentication patterns:

- API keys for simple service-to-service access.
- JWT bearer tokens for stateless signed identity and scoped claims.
- OAuth-style opaque bearer tokens for delegated access with client and scope context.

## Routes

- `GET /auth/methods`
  Returns the built-in comparison matrix for API keys, JWT, and OAuth,
  including purpose, security profile, use cases, token management,
  scalability, and complexity.
- `GET /auth/whoami`
  Returns the authenticated principal, scopes, token metadata, and auth type
  for the current caller.

## Environment Configuration

- `AIRULESENGINE_API_KEY`
  Single shared API key with full access.
- `AIRULESENGINE_API_KEYS_JSON`
  JSON array of API key records with `key`, `subject`, optional `key_id`,
  optional `expires_at`, and `scopes`.
- `AIRULESENGINE_JWT_SECRET`
  Shared secret for verifying HS256 JWT bearer tokens.
- `AIRULESENGINE_JWT_ISSUER`
  Optional issuer match requirement.
- `AIRULESENGINE_JWT_AUDIENCE`
  Optional audience match requirement.
- `AIRULESENGINE_OAUTH_TOKENS_JSON`
  JSON array of opaque OAuth-style access token records with `access_token`,
  `subject`, `client_id`, optional `expires_at`, optional `refresh_token`,
  `grant_type`, and `scopes`.

## Scope Model

Governed write routes accept any one matching scope from the route policy. The
current write-path scopes are:

- `catalogs.write`
- `governance.write`
- `overrides.write`
- `approvals.write`
- `rules.write`

`governance.*` or `*` may be used for broader local admin access in trusted
deployments.

## Current Boundaries

- When no auth environment variables are configured, the local API remains open
  for development and tests.
- OAuth-style opaque token state is environment-driven, not yet backed by a
  database or external identity provider.
- Read-path authorization is intentionally lighter than governed write-path
  authorization.
