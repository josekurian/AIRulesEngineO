"""API request and response schemas."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from rules_engine.ai.schemas import AgentReport, AgentReportRequest


API_VERSION = "v1"


class ErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: str
    detail: str
    request_id: str | None = None


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"]
    api_version: str
    engine_version: str
    catalog_rule_count: int


class AuthMethodsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    strategies: dict[str, dict[str, Any]]


class AuthWhoAmIResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    authenticated: bool
    principal: dict[str, Any] | None = None


class CatalogSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    version: str
    generated_from: str
    rule_count: int
    enabled_count: int
    by_type: dict[str, int]
    by_provider: dict[str, int]
    by_severity: dict[str, int]


class CatalogsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    catalogs: list[CatalogSummary]


class CatalogRulesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    catalog_id: str
    total_matches: int
    rules: list[dict[str, Any]]


class URFEvaluateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    facts: dict[str, Any] = Field(default_factory=dict)
    provider: str | None = None
    rule_type: Literal[
        "token",
        "agent",
        "enterprise-automation",
        "workforce-skill",
        "openai-tuning",
        "security-tuning",
    ] | None = None
    severity: str | None = None
    category: str | None = None
    tags: list[str] = Field(default_factory=list)


class URFEvaluateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run_id: str | None = None
    evaluation: dict[str, Any]


class AgentEvaluateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run_id: str | None = None
    report: AgentReport


class OverrideSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    status: Literal["available"]
    overrides: list[dict[str, Any]]
    total: int | None = None


class CreateOverrideRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule_id: str
    reason: str
    requested_by: str
    expires_at: str | None = None
    scope: dict[str, Any] = Field(default_factory=dict)


class OverrideResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    override: dict[str, Any]


class CreateApprovalRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action_type: str
    requested_by: str
    payload: dict[str, Any] = Field(default_factory=dict)


class ApprovalDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["approved", "rejected"]
    decided_by: str
    reason: str


class ApprovalResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    approval: dict[str, Any]


class ApprovalsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    approvals: list[dict[str, Any]]


class CatalogImportRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    path: str


class CatalogImportResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    report: dict[str, Any]


class SelfTestSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    status: Literal["available"]
    checks: dict[str, Any]


class BenchmarkSummary(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    status: Literal["available"]
    benchmarks: dict[str, Any]


class AuditRunsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    runs: list[dict[str, Any]]


class AuditRunResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run: dict[str, Any]


class RuleHealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    health: list[dict[str, Any]]


class ResearchUpdatesResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    updates: list[dict[str, Any]]


class RuleProposalsResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    proposals: list[dict[str, Any]]


class RuleMonitorRunResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run: dict[str, Any]
    summary: dict[str, Any]


class RuleProposalDecisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["approved", "rejected"]
    decided_by: str
    reason: str


class RuleProposalDecisionResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    proposal: dict[str, Any]


class GuardrailCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    action_type: str
    payload: dict[str, Any] = Field(default_factory=dict)


class GuardrailCheckResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_version: str = API_VERSION
    run_id: str
    decision: dict[str, Any]


class AgentDomainEvaluateRequest(AgentReportRequest):
    """Agent request with domain supplied by the path when absent."""


class TokenEvaluateRequest(BaseModel):
    """Claude-compatible token evaluation request."""

    model_config = ConfigDict(extra="forbid")

    provider: str = ""
    model: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    system_prompt_tokens: int = 0
    conversation_turns: int = 0
    context_window_size: int = 0
    prompt_caching_enabled: bool = False
    cache_hit_rate: float = 0.0
    batch_processing: bool = False
    extended_thinking: bool = False
    rag_enabled: bool = False
    full_document_in_context: bool = False
    max_tokens_set: bool = False
    max_tokens_value: int = 0
    structured_output: bool = False
    streaming: bool = False
    model_routing_enabled: bool = False
    application_type: str = "custom"
    daily_requests: int = 0
    monthly_budget_usd: float = 0.0
    retry_rate: float = 0.0
    error_rate: float = 0.0
    fine_tuning_available: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


class AgentTuningEvaluateRequest(BaseModel):
    """Claude-compatible agent tuning evaluation request."""

    model_config = ConfigDict(extra="forbid")

    provider: str = ""
    model: str = ""
    framework: str = "custom"
    agent_type: str = "single"
    application_type: str = "custom"
    tool_count: int = 0
    avg_tool_calls_per_run: float = 0.0
    parallel_tool_calls: bool = False
    dynamic_tool_selection: bool = False
    structured_tool_output: bool = False
    tool_timeout_ms: int = 0
    retry_on_tool_failure: bool = False
    max_iterations: int = 0
    memory_type: str = "none"
    memory_compression_enabled: bool = False
    checkpoint_enabled: bool = False
    agent_state_tokens: int = 0
    planning_enabled: bool = False
    reflection_enabled: bool = False
    goal_decomposition: bool = False
    extended_thinking: bool = False
    token_budget_per_run: int = 0
    avg_input_tokens_per_run: int = 0
    avg_output_tokens_per_run: int = 0
    avg_tool_response_tokens: int = 0
    daily_agent_runs: int = 0
    monthly_budget_usd: float = 0.0
    orchestrator_model: str = ""
    subagent_model: str = ""
    guardrails_enabled: bool = False
    human_in_the_loop: bool = False
    observability_enabled: bool = False
    audit_logging: bool = False
    prompt_caching_enabled: bool = False
    cache_hit_rate: float = 0.0
    model_routing_enabled: bool = False
    streaming_enabled: bool = False
    fallback_model_enabled: bool = False
    context_compression_enabled: bool = False
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


class EnterpriseEvaluateRequest(BaseModel):
    """Claude-compatible enterprise automation evaluation request."""

    model_config = ConfigDict(extra="forbid")

    automation_enabled: bool = True
    triggered_rule_indices: list[int] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


class WorkforceEvaluateRequest(BaseModel):
    """Claude-compatible workforce skill evaluation request."""

    model_config = ConfigDict(extra="forbid")

    role: str = ""
    skills: dict[str, int] = Field(default_factory=dict)
    certification_status: str = "none"
    project_risk_level: str = "low"
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


class RulePatchRequest(BaseModel):
    """Patch editable metadata on a deterministic rule."""

    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    description: str | None = None
    severity: str | None = None
    category: str | None = None
    recommendation: str | None = None
    estimated_savings: str | None = None
    implementation_hint: str | None = None
    documentation_url: str | None = None
    tags: list[str] | None = None
    enabled: bool | None = None


class RuleCloneRequest(BaseModel):
    """Clone an existing deterministic rule while reusing its condition."""

    model_config = ConfigDict(extra="forbid")

    new_rule_id: str
    based_on: str
    name: str
    description: str
    severity: str = "warning"
    category: str = ""
    recommendation: str = ""
    estimated_savings: str = ""
    implementation_hint: str = ""
    documentation_url: str = ""
    tags: list[str] = Field(default_factory=list)
    enabled: bool = True
