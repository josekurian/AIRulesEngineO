"""Storage-swappable audit records for rule and agent runs."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import UTC, datetime
import json
from pathlib import Path
import sqlite3
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

RunKind = Literal[
    "urf_evaluation",
    "agent_report",
    "catalog_operation",
    "governance_action",
    "optimization",
]
RunStatus = Literal["succeeded", "failed", "blocked", "pending_approval"]


def new_run_id(prefix: str = "run") -> str:
    return f"{prefix}_{uuid4().hex}"


class AuditRunRecord(BaseModel):
    """Reproducible audit record for one API/runtime action."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(default_factory=new_run_id)
    kind: RunKind
    status: RunStatus
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    completed_at: datetime | None = None
    idempotency_key: str | None = None
    request: dict[str, Any] = Field(default_factory=dict)
    response: dict[str, Any] = Field(default_factory=dict)
    selected_rules: list[str] = Field(default_factory=list)
    skipped_rules: list[str] = Field(default_factory=list)
    violations: list[dict[str, Any]] = Field(default_factory=list)
    tool_calls: list[dict[str, Any]] = Field(default_factory=list)
    model_usage: dict[str, Any] = Field(default_factory=dict)
    latency_ms: float | None = None
    cost_estimate: dict[str, Any] = Field(default_factory=dict)
    override_state: dict[str, Any] = Field(default_factory=dict)
    approval_state: dict[str, Any] = Field(default_factory=dict)
    error: str | None = None

    def complete(self, *, status: RunStatus, response: dict[str, Any], latency_ms: float) -> None:
        self.status = status
        self.response = response
        self.latency_ms = latency_ms
        self.completed_at = datetime.now(UTC)


class AuditStore(ABC):
    """Persistence interface for audit run records."""

    @abstractmethod
    def append(self, record: AuditRunRecord) -> AuditRunRecord:
        ...

    @abstractmethod
    def list_runs(self, *, kind: RunKind | None = None, limit: int = 100) -> list[AuditRunRecord]:
        ...

    @abstractmethod
    def get(self, run_id: str) -> AuditRunRecord | None:
        ...

    @abstractmethod
    def get_by_idempotency_key(
        self, kind: RunKind, idempotency_key: str
    ) -> AuditRunRecord | None:
        ...

    @abstractmethod
    def clear(self) -> None:
        ...


class InMemoryAuditStore(AuditStore):
    """Simple process-local audit store for Phase 5 and tests."""

    def __init__(self) -> None:
        self._records: list[AuditRunRecord] = []

    def append(self, record: AuditRunRecord) -> AuditRunRecord:
        if record.idempotency_key:
            existing = self.get_by_idempotency_key(record.kind, record.idempotency_key)
            if existing is not None:
                return existing
        self._records.append(record)
        return record

    def list_runs(self, *, kind: RunKind | None = None, limit: int = 100) -> list[AuditRunRecord]:
        records = [record for record in self._records if kind is None or record.kind == kind]
        return list(reversed(records[-limit:]))

    def get(self, run_id: str) -> AuditRunRecord | None:
        return next((record for record in self._records if record.run_id == run_id), None)

    def get_by_idempotency_key(
        self, kind: RunKind, idempotency_key: str
    ) -> AuditRunRecord | None:
        return next(
            (
                record
                for record in self._records
                if record.kind == kind and record.idempotency_key == idempotency_key
            ),
            None,
        )

    def clear(self) -> None:
        self._records.clear()


class SQLiteAuditStore(AuditStore):
    """SQLite-backed audit store for durable local and production deployments."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def append(self, record: AuditRunRecord) -> AuditRunRecord:
        if record.idempotency_key:
            existing = self.get_by_idempotency_key(record.kind, record.idempotency_key)
            if existing is not None:
                return existing
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_runs (run_id, kind, idempotency_key, created_at, payload)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    record.run_id,
                    record.kind,
                    record.idempotency_key,
                    record.created_at.isoformat(),
                    record.model_dump_json(),
                ),
            )
        return record

    def list_runs(self, *, kind: RunKind | None = None, limit: int = 100) -> list[AuditRunRecord]:
        query = "SELECT payload FROM audit_runs"
        params: list[Any] = []
        if kind is not None:
            query += " WHERE kind = ?"
            params.append(kind)
        query += " ORDER BY created_at DESC LIMIT ?"
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [AuditRunRecord.model_validate(json.loads(row[0])) for row in rows]

    def get(self, run_id: str) -> AuditRunRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM audit_runs WHERE run_id = ?", (run_id,)
            ).fetchone()
        return AuditRunRecord.model_validate(json.loads(row[0])) if row else None

    def get_by_idempotency_key(
        self, kind: RunKind, idempotency_key: str
    ) -> AuditRunRecord | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload FROM audit_runs WHERE kind = ? AND idempotency_key = ?",
                (kind, idempotency_key),
            ).fetchone()
        return AuditRunRecord.model_validate(json.loads(row[0])) if row else None

    def clear(self) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM audit_runs")

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS audit_runs (
                    run_id TEXT PRIMARY KEY,
                    kind TEXT NOT NULL,
                    idempotency_key TEXT,
                    created_at TEXT NOT NULL,
                    payload TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS idx_audit_runs_idempotency
                ON audit_runs(kind, idempotency_key)
                WHERE idempotency_key IS NOT NULL
                """
            )

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)
