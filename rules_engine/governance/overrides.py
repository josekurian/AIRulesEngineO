"""Override and approval state management."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


OverrideStatus = Literal["active", "expired", "revoked"]
ApprovalStatus = Literal["pending", "approved", "rejected"]


class RuleOverrideRecord(BaseModel):
    """Temporary rule override with audit-ready justification."""

    model_config = ConfigDict(extra="forbid")

    override_id: str = Field(default_factory=lambda: f"ovr_{uuid4().hex}")
    rule_id: str
    reason: str
    requested_by: str
    status: OverrideStatus = "active"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    expires_at: datetime | None = None
    scope: dict[str, Any] = Field(default_factory=dict)

    def is_active(self, now: datetime | None = None) -> bool:
        current = now or datetime.now(UTC)
        return self.status == "active" and (self.expires_at is None or self.expires_at > current)


class ApprovalRecord(BaseModel):
    """Human approval decision tied to a governed action or run."""

    model_config = ConfigDict(extra="forbid")

    approval_id: str = Field(default_factory=lambda: f"apr_{uuid4().hex}")
    action_type: str
    requested_by: str
    payload: dict[str, Any] = Field(default_factory=dict)
    status: ApprovalStatus = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    decided_at: datetime | None = None
    decided_by: str | None = None
    decision_reason: str | None = None

    def decide(self, *, status: Literal["approved", "rejected"], decided_by: str, reason: str) -> None:
        self.status = status
        self.decided_by = decided_by
        self.decision_reason = reason
        self.decided_at = datetime.now(UTC)

    def is_pending(self) -> bool:
        return self.status == "pending"


class InMemoryGovernanceStore:
    """Process-local override and approval store."""

    def __init__(self) -> None:
        self._overrides: list[RuleOverrideRecord] = []
        self._approvals: list[ApprovalRecord] = []

    def create_override(self, record: RuleOverrideRecord) -> RuleOverrideRecord:
        self._overrides.append(record)
        return record

    def list_overrides(
        self, *, rule_id: str | None = None, active_only: bool = False
    ) -> list[RuleOverrideRecord]:
        records = [
            record for record in self._overrides if rule_id is None or record.rule_id == rule_id
        ]
        if active_only:
            records = [record for record in records if record.is_active()]
        return list(reversed(records))

    def revoke_override(self, override_id: str) -> RuleOverrideRecord | None:
        record = self.get_override(override_id)
        if record is not None:
            record.status = "revoked"
        return record

    def get_override(self, override_id: str) -> RuleOverrideRecord | None:
        return next((record for record in self._overrides if record.override_id == override_id), None)

    def create_approval(self, record: ApprovalRecord) -> ApprovalRecord:
        self._approvals.append(record)
        return record

    def list_approvals(self, *, status: ApprovalStatus | None = None) -> list[ApprovalRecord]:
        return [
            record for record in reversed(self._approvals) if status is None or record.status == status
        ]

    def get_approval(self, approval_id: str) -> ApprovalRecord | None:
        return next((record for record in self._approvals if record.approval_id == approval_id), None)

    def decide_approval(
        self,
        approval_id: str,
        *,
        status: Literal["approved", "rejected"],
        decided_by: str,
        reason: str,
    ) -> ApprovalRecord | None:
        record = self.get_approval(approval_id)
        if record is not None:
            record.decide(status=status, decided_by=decided_by, reason=reason)
        return record

    def clear(self) -> None:
        self._overrides.clear()
        self._approvals.clear()
