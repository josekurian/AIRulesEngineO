"""Pydantic request/response models for the RulesEngine API."""
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Optional

# ── Shared output models ───────────────────────────────────────────────────────

class EvaluateRequest(BaseModel):
    """Body for POST /api/evaluate and /api/evaluate/all"""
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
    # Which rule sets to evaluate (empty = all token rule sets)
    ruleset_ids: list[str] = Field(default_factory=list)


# ── Rule edit / clone models ───────────────────────────────────────────────────

class RulePatchRequest(BaseModel):
    """PATCH /api/rulesets/{ruleset_id}/rules/{rule_id}  — update rule metadata."""
    name: Optional[str] = None
    description: Optional[str] = None
    severity: Optional[str] = None
    category: Optional[str] = None
    recommendation: Optional[str] = None
    estimated_savings: Optional[str] = None
    implementation_hint: Optional[str] = None
    documentation_url: Optional[str] = None
    tags: Optional[list[str]] = None
    enabled: Optional[bool] = None


class RuleCloneRequest(BaseModel):
    """POST /api/rulesets/{ruleset_id}/rules/clone  — add a similar rule."""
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

class ViolationOut(BaseModel):
    rule_id: str
    rule_name: str
    severity: str
    category: str
    description: str
    recommendation: str
    estimated_savings: str
    implementation_hint: str
    documentation_url: str
    tags: list[str]

class RuleSetResultOut(BaseModel):
    ruleset_id: str
    ruleset_name: str
    provider: str
    score: float
    passed: int
    violations: int
    total_rules: int
    violations_detail: list[ViolationOut]

class EvaluateResponse(BaseModel):
    context: str
    overall_score: float
    total_violations: int
    rulesets: list[RuleSetResultOut]

class RuleOut(BaseModel):
    id: str
    name: str
    description: str
    severity: str
    category: str
    tags: list[str]
    enabled: bool
    recommendation: str = ""
    estimated_savings: str = ""
    implementation_hint: str = ""
    documentation_url: str = ""
    is_patched: bool = False   # True if user has edited this rule
    is_clone: bool = False     # True if user added this rule via clone

class RuleSetCatalogItem(BaseModel):
    ruleset_id: str
    ruleset_name: str
    provider: str
    rule_count: int
    metadata: dict[str, Any]


# ── Agent Tuning models ────────────────────────────────────────────────────────

class AgentEvaluateRequest(BaseModel):
    """Body for POST /api/agent/evaluate and /api/agent/evaluate/all"""
    provider: str = ""
    model: str = ""
    framework: str = "custom"
    agent_type: str = "single"
    application_type: str = "custom"

    # Tool config
    tool_count: int = 0
    avg_tool_calls_per_run: float = 0.0
    parallel_tool_calls: bool = False
    dynamic_tool_selection: bool = False
    structured_tool_output: bool = False
    tool_timeout_ms: int = 0
    retry_on_tool_failure: bool = False
    max_iterations: int = 0

    # Memory
    memory_type: str = "none"
    memory_compression_enabled: bool = False
    checkpoint_enabled: bool = False
    agent_state_tokens: int = 0

    # Planning / reasoning
    planning_enabled: bool = False
    reflection_enabled: bool = False
    goal_decomposition: bool = False
    extended_thinking: bool = False

    # Tokens / cost
    token_budget_per_run: int = 0
    avg_input_tokens_per_run: int = 0
    avg_output_tokens_per_run: int = 0
    avg_tool_response_tokens: int = 0
    daily_agent_runs: int = 0
    monthly_budget_usd: float = 0.0
    orchestrator_model: str = ""
    subagent_model: str = ""

    # Safety / governance
    guardrails_enabled: bool = False
    human_in_the_loop: bool = False
    observability_enabled: bool = False
    audit_logging: bool = False

    # Optimisations
    prompt_caching_enabled: bool = False
    cache_hit_rate: float = 0.0
    model_routing_enabled: bool = False
    streaming_enabled: bool = False
    fallback_model_enabled: bool = False
    context_compression_enabled: bool = False

    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


# ── Enterprise Automation models ───────────────────────────────────────────────

class EnterpriseEvaluateRequest(BaseModel):
    """Body for POST /api/enterprise/evaluate and /api/enterprise/evaluate/all"""
    automation_enabled: bool = True
    # 1-based indices (1-100) of EAUTO rules whose
    # ``enterprise.rule_{NNN}.condition_detected`` flag should be set.
    triggered_rule_indices: list[int] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


# ── Workforce Skill models ─────────────────────────────────────────────────────

class WorkforceEvaluateRequest(BaseModel):
    """Body for POST /api/workforce/evaluate and /api/workforce/evaluate/all"""
    role: str = ""
    # skill_key -> competency score (0-3)
    skills: dict[str, int] = Field(default_factory=dict)
    certification_status: str = "none"
    project_risk_level: str = "low"
    metadata: dict[str, Any] = Field(default_factory=dict)
    ruleset_ids: list[str] = Field(default_factory=list)


# ── Self-test / benchmark models ───────────────────────────────────────────────

class RuleCheckOut(BaseModel):
    rule_id: str
    name: str
    severity: str
    category: str
    enabled: bool
    covered: bool
    fired_in: list[str] = Field(default_factory=list)


class RuleSetSelfTestReportOut(BaseModel):
    ruleset_id: str
    ruleset_name: str
    provider: str
    total_rules: int
    enabled_rules: int
    covered_rules: int
    coverage_pct: float
    uncovered_rule_ids: list[str]
    scenarios_used: list[str]
    iterations: int
    total_evaluations: int
    eval_time_ms_total: float
    eval_time_ms_avg: float
    evaluations_per_second: float
    rules_per_second: float
    rule_checks: list[RuleCheckOut] = Field(default_factory=list)


class SelfTestSummaryOut(BaseModel):
    domain: str
    total_rulesets: int
    total_rules: int
    total_enabled_rules: int
    total_covered_rules: int
    overall_coverage_pct: float
    iterations: int
    total_evaluations: int
    total_eval_time_ms: float
    overall_evaluations_per_second: float
    overall_rules_per_second: float
    rulesets: list[RuleSetSelfTestReportOut] = Field(default_factory=list)


# ── Multi-agent (Supervisor + specialists) models ──────────────────────────────

class AgentEvaluationRequest(BaseModel):
    """Body for POST /api/agents/evaluate, /api/agents/token/evaluate,
    /api/agents/agent-tuning/evaluate, /api/agents/enterprise-automation/evaluate,
    and /api/agents/workforce-skill/evaluate.

    At least one of `request_text`, `token_context`, `agent_context`,
    `enterprise_context`, `workforce_context` should be provided so the
    agent(s) have something to evaluate.

    For external callers that already know which domain(s) they need (e.g.
    they only pass `enterprise_context` and `ruleset_ids`), set `domain` to
    bypass the Supervisor LLM entirely and call the deterministic RulesEngine
    directly via /api/agents/evaluate — this works without ANTHROPIC_API_KEY
    and is faster/cheaper than the LLM-routed path.
    """
    request_text: str = ""
    token_context: dict[str, Any] = Field(default_factory=dict)
    agent_context: dict[str, Any] = Field(default_factory=dict)
    enterprise_context: dict[str, Any] = Field(default_factory=dict)
    workforce_context: dict[str, Any] = Field(default_factory=dict)
    model: Optional[str] = None  # override the Claude model for this request

    # ── Deterministic fast-path (bypasses the Supervisor LLM) ───────────────
    # One of "token", "agent", "enterprise", "workforce". If set, /api/agents/evaluate
    # runs the matching deterministic rule engine directly against the
    # corresponding `*_context` and returns immediately — no LLM call.
    domain: Optional[str] = None
    ruleset_ids: list[str] = Field(default_factory=list)


class AgentToolCallOut(BaseModel):
    agent: str
    tool: str
    input: dict[str, Any]
    result: dict[str, Any] = Field(default_factory=dict)


class AgentEvaluationResponse(BaseModel):
    final_text: str
    tool_calls: list[AgentToolCallOut] = Field(default_factory=list)


class AgentInfoOut(BaseModel):
    name: str
    description: str
    tools: list[str]


class AgentsStatusOut(BaseModel):
    anthropic_api_key_configured: bool
    model: str
    agents: list[AgentInfoOut]


# ── Universal Rule Format (URF) models ─────────────────────────────────────────

class URFEvaluateRequest(BaseModel):
    """Body for POST /api/urf/evaluate.

    Provide exactly one of:
      - ``facts``: a pre-built flat facts dict (see ``rules_engine.core.facts``)
      - ``token_context``: a ``TokenUsageContext``-shaped body (same fields as
        :class:`EvaluateRequest`), converted via ``token_facts``
      - ``agent_context``: an ``AgentTuningContext``-shaped body (same fields
        as :class:`AgentEvaluateRequest`), converted via ``agent_facts``

    The optional filters mirror :meth:`URFCatalog.filter` (step 2 of the
    6-step execution pattern) and narrow which catalog rules are evaluated.
    """
    facts: Optional[dict[str, Any]] = None
    token_context: Optional[EvaluateRequest] = None
    agent_context: Optional[AgentEvaluateRequest] = None

    rule_type: Optional[str] = None
    provider: Optional[str] = None
    severity: Optional[list[str]] = None
    category: Optional[list[str]] = None
    tags: Optional[list[str]] = None
    enabled: Optional[bool] = True


class URFFindingOut(BaseModel):
    universal_rule_id: str
    source_rule_id: str
    rule_type: str
    provider: str
    name: str
    severity: str
    category: str
    priority: int
    description: str
    effects: list[dict[str, Any]] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)


class URFEvaluateResponse(BaseModel):
    total_count: int
    passed_count: int
    violation_count: int
    score: float
    findings: list[URFFindingOut] = Field(default_factory=list)
