# Phase 4 API Modernization

## Purpose

Phase 4 exposes the deterministic rule runtime, URF catalog, and OpenAI report agent through a stable FastAPI surface.

## Application Factory

```python
from rules_engine.api import create_app

app = create_app()
```

ASGI entrypoint:

```bash
uvicorn rules_engine.api.app:app --reload
```

## Routes

- `GET /health`
- `GET /catalogs`
- `GET /catalogs/{catalog_id}/rules`
- `POST /evaluate`
- `POST /evaluate/urf`
- `POST /agents/evaluate`
- `POST /agents/{domain}/evaluate`
- `GET /overrides`
- `GET /self-tests`
- `GET /benchmarks`
- `GET /audit/runs`

## Runtime Catalog

Current catalog ID:

- `urf-default`

Runtime catalog file:

- `catalogs/urf/universal_rules.json`

## Error Contract

HTTP and unexpected errors return:

```json
{
  "error": "http_error",
  "detail": "Human readable message",
  "request_id": null
}
```

## Idempotency

POST routes document an optional `Idempotency-Key` header. Durable idempotency storage is planned with Phase 5 audit/governance persistence.

## Verification

Run:

```bash
python3 -m pytest tests -q
```

Expected:

```text
53 passed
```
