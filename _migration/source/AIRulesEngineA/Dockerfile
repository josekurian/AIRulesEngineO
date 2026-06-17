# ── Stage 1: builder ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS builder

WORKDIR /build
COPY pyproject.toml ./
RUN pip install --upgrade pip --no-cache-dir && \
    pip install --no-cache-dir "fastapi>=0.111.0" "uvicorn[standard]>=0.29.0" \
        "pydantic>=2.0.0" "pytest>=7.4" "httpx>=0.27.0"

# ── Stage 2: runtime ──────────────────────────────────────────────────────────
FROM python:3.12-slim AS runtime

LABEL org.opencontainers.image.title="RulesEngine" \
      org.opencontainers.image.description="Scalable AI token optimization rules engine + web UI" \
      org.opencontainers.image.version="1.0.0" \
      org.opencontainers.image.authors="jose@hybridgenai.com"

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PORT=8000

WORKDIR /app

COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

COPY rules_engine/ ./rules_engine/
COPY api/           ./api/
COPY static/        ./static/
COPY examples/      ./examples/
COPY tests/         ./tests/
COPY pyproject.toml ./

RUN addgroup --system appgroup && adduser --system --ingroup appgroup appuser
USER appuser

EXPOSE 8000

# Default: run the web server. Override CMD for tests.
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
