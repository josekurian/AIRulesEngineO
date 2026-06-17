"""Shared optimization API contracts for AIRulesEngineO."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from rules_engine.api.schemas import API_VERSION
from rules_engine.catalogs.urf.schema import RuleType


OptimizationOperation = Literal["optimize", "validate", "simulate", "certify"]
OptimizationStatus = Literal["succeeded", "blocked", "needs_approval"]
OptimizationJobStatus = Literal["queued", "running", "succeeded", "blocked", "failed"]


class OptimizationRequest(BaseModel):
    """Versioned request for the shared optimization control plane."""

    model_config = ConfigDict(extra="forbid")

    tenant_id: str = "local"
    app_id: str = "airulesengineo"
    facts: dict[str, Any] = Field(default_factory=dict)
    provider: str | None = None
    rule_type: RuleType | None = None
    catalog_id: str = "urf-default"
    prompt_profile: str | None = None
    orchestration_context: dict[str, Any] = Field(default_factory=dict)
    experiment_id: str | None = None
    shadow_mode: bool = False
    response_mode: Literal["sync", "async", "stream"] = "sync"
    webhook_url: str | None = None
    cost_budget: dict[str, Any] = Field(default_factory=dict)
    cache_policy: dict[str, Any] = Field(default_factory=dict)
    capability_requirements: list[str] = Field(default_factory=list)
    security_policy_hash: str = "security-policy-local"
    memory_policy_hash: str = "memory-policy-local"
    tool_surface: list[str] = Field(default_factory=list)
    data_classes: list[str] = Field(default_factory=list)
    model_policy: dict[str, Any] = Field(default_factory=dict)


class NormalizedFacts(BaseModel):
    """Facts plus compatibility metadata emitted before rule execution."""

    model_config = ConfigDict(extra="forbid")

    tenant_id: str
    app_id: str
    provider: str | None = None
    rule_type: RuleType | None = None
    catalog_id: str
    fact_count: int
    facts: dict[str, Any]
    policy_hashes: dict[str, str]
    cache_scope: dict[str, Any]


class MatchedRuleDigest(BaseModel):
    """Compact matched-rule record suitable for prompt package metadata."""

    model_config = ConfigDict(extra="forbid")

    universal_rule_id: str
    source_rule_id: str | None = None
    name: str
    rule_type: str
    provider: str
    severity: str
    category: str
    message: str | None = None


class OptimizationObligation(BaseModel):
    """Runtime obligation compiled from a matched rule."""

    model_config = ConfigDict(extra="forbid")

    obligation_id: str
    source_rule_id: str
    severity: str
    category: str
    action: str
    approval_required: bool = False
    audit_required: bool = True


class OptimizationResponse(BaseModel):
    """Shared optimization response used by AIAgentFactory adapters."""

    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run_id: str
    trace_id: str
    operation: OptimizationOperation
    status: OptimizationStatus
    catalog_id: str
    catalog_version: str
    ruleset_hash: str
    normalized_facts: NormalizedFacts
    evaluation: dict[str, Any]
    matched_rules: list[MatchedRuleDigest]
    obligations: list[OptimizationObligation]
    required_tests: list[str]
    model_settings: dict[str, Any]
    provider_model_policy: dict[str, Any]
    cache_metadata: dict[str, Any]
    memory_metadata: dict[str, Any]
    cost_metadata: dict[str, Any]
    final_ruleset_digest: dict[str, Any]
    capability_registry: dict[str, Any]
    agent_identity: dict[str, Any]
    runtime_enforcement: dict[str, Any]
    operations_dashboard: dict[str, Any]
    rollout_governance: dict[str, Any]
    shadow_comparison: dict[str, Any]
    prompt_diff: dict[str, Any]
    promotion_readiness: dict[str, Any]
    guardrail_stages: list[dict[str, Any]]
    guardrail_summary: dict[str, Any]
    approval_requirements: list[dict[str, Any]]
    telemetry_refs: dict[str, Any]
    validation_result: dict[str, Any]
    audit_report: dict[str, Any]


class OptimizationProgressEvent(BaseModel):
    """Deterministic progress event for optimization jobs and SSE streams."""

    model_config = ConfigDict(extra="forbid")

    stage: str
    status: Literal["pending", "running", "complete", "failed"]
    message: str
    sequence: int
    timestamp: str


class OptimizationJobResponse(BaseModel):
    """Async optimization job record returned by polling and async submits."""

    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    job_id: str
    run_id: str | None = None
    operation: OptimizationOperation
    status: OptimizationJobStatus
    polling_url: str
    events_url: str
    webhook: dict[str, Any] = Field(default_factory=dict)
    partial_failure_policy: dict[str, Any]
    progress: list[OptimizationProgressEvent] = Field(default_factory=list)
    response: OptimizationResponse | None = None
    error: str | None = None


class CompatibilityBaselineResponse(BaseModel):
    """Phase 0 compatibility and conflict baseline."""

    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    project: str
    phase: str
    source_documents: list[str]
    stable_interfaces: list[dict[str, Any]]
    conflict_controls: list[dict[str, Any]]
    migration_gates: list[str]
