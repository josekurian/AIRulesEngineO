"""FastAPI application factory for AIRulesEngineO."""

from __future__ import annotations

import os
import hashlib
import json
import time
from pathlib import Path
from typing import Annotated, Any
from uuid import uuid4

from fastapi import Depends, FastAPI, Header, HTTPException, Query, Request
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.openapi.utils import get_openapi
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse

from rules_engine.ai import AgentReportRequest, RuleEngineReportAgent
from rules_engine.api.auth import AuthPrincipal, auth_is_configured, authenticate_headers, supported_auth_matrix
from rules_engine.api.schemas import (
    API_VERSION,
    AgentTuningEvaluateRequest,
    ApprovalDecisionRequest,
    ApprovalResponse,
    ApprovalsResponse,
    AgentEvaluateResponse,
    AuthMethodsResponse,
    AuthWhoAmIResponse,
    AuditRunResponse,
    AuditRunsResponse,
    BenchmarkSummary,
    CatalogImportRequest,
    CatalogImportResponse,
    CatalogRulesResponse,
    CatalogSummary,
    CatalogsResponse,
    CreateApprovalRequest,
    CreateOverrideRequest,
    EnterpriseEvaluateRequest,
    ErrorEnvelope,
    GuardrailCheckRequest,
    GuardrailCheckResponse,
    HealthResponse,
    OverrideResponse,
    OverrideSummary,
    ResearchUpdatesResponse,
    RuleHealthResponse,
    RuleCloneRequest,
    RulePatchRequest,
    RuleMonitorRunResponse,
    RuleProposalDecisionRequest,
    RuleProposalDecisionResponse,
    RuleProposalsResponse,
    SelfTestSummary,
    TokenEvaluateRequest,
    URFEvaluateRequest,
    URFEvaluateResponse,
    WorkforceEvaluateRequest,
)
from rules_engine.catalogs.urf import URFCatalog, evaluate, validate_catalog_source
from rules_engine.core.engine import RulesEngine
from rules_engine.core.rule import Rule
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.selftest import (
    AGENT_SCENARIOS,
    ENTERPRISE_SCENARIOS,
    TOKEN_SCENARIOS,
    WORKFORCE_SCENARIOS,
    run_agent_self_test,
    run_enterprise_self_test,
    run_full_self_test,
    run_token_self_test,
    run_workforce_self_test,
    self_test_ruleset,
)
from rules_engine.governance import (
    ApprovalRecord,
    AuditRunRecord,
    GuardrailPolicy,
    InMemoryAuditStore,
    InMemoryGovernanceStore,
    RuleOverrideRecord,
)
from rules_engine.governance.rule_overrides import (
    add_clone,
    apply_overrides,
    delete_override,
    list_overrides,
    patch_rule,
)
from rules_engine.monitoring import InMemoryRuleMonitorStore, run_continuous_rule_monitor
from rules_engine.optimization import (
    CompatibilityBaselineResponse,
    InMemoryOptimizationJobStore,
    OptimizationJobResponse,
    OptimizationOperation,
    OptimizationRequest,
    OptimizationResponse,
    build_capability_registry,
    build_operations_dashboard,
    build_rollout_governance,
    build_runtime_identity_view,
    compatibility_baseline,
    run_optimization,
)
from rules_engine.rulesets.agent import (
    AgentAppType,
    AgentFramework,
    AgentTuningContext,
    AgentTuningRuleSetRegistry,
    AgentType,
    MemoryType,
)
from rules_engine.rulesets.enterprise import (
    EnterpriseAutomationContext,
    EnterpriseAutomationRuleSetRegistry,
)
from rules_engine.rulesets.token import ApplicationType, TokenRuleSetRegistry, TokenUsageContext
from rules_engine.rulesets.workforce import WorkforceSkillContext, WorkforceSkillRuleSetRegistry
from rules_engine.rulesets.workforce.data import SKILL_LABELS, WORKFORCE_SKILL_RULES

ENGINE_VERSION = "0.5.0-phase5"
RUNTIME_CATALOG_ID = "urf-default"
WORKBENCH_HTML_PATH = Path(__file__).with_name("static") / "workbench.html"
_AUDIT_STORE = InMemoryAuditStore()
_GOVERNANCE_STORE = InMemoryGovernanceStore()
_RULE_MONITOR_STORE = InMemoryRuleMonitorStore()
_OPTIMIZATION_JOB_STORE = InMemoryOptimizationJobStore()


def get_catalog() -> URFCatalog:
    return URFCatalog.load()


def get_report_agent() -> RuleEngineReportAgent:
    return RuleEngineReportAgent()


def get_audit_store() -> InMemoryAuditStore:
    return _AUDIT_STORE


def get_governance_store() -> InMemoryGovernanceStore:
    return _GOVERNANCE_STORE


def get_rule_monitor_store() -> InMemoryRuleMonitorStore:
    return _RULE_MONITOR_STORE


def get_optimization_job_store() -> InMemoryOptimizationJobStore:
    return _OPTIMIZATION_JOB_STORE


def get_guardrail_policy() -> GuardrailPolicy:
    return GuardrailPolicy()


def require_api_key(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
) -> None:
    try:
        authenticate_headers(x_api_key=x_api_key, authorization=authorization)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


def get_current_principal(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
) -> AuthPrincipal | None:
    try:
        return authenticate_headers(x_api_key=x_api_key, authorization=authorization)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


def get_optional_principal(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    authorization: Annotated[str | None, Header(alias="Authorization")] = None,
) -> AuthPrincipal | None:
    if not auth_is_configured() and not x_api_key and not authorization:
        return None
    return get_current_principal(x_api_key=x_api_key, authorization=authorization)


def require_any_scope(*scopes: str):
    def dependency(principal: Annotated[AuthPrincipal | None, Depends(get_optional_principal)]) -> AuthPrincipal | None:
        if principal is None:
            return None
        if scopes and not any(principal.has_scope(scope) for scope in scopes):
            raise HTTPException(
                status_code=403,
                detail=f"Missing required scope. Need one of: {', '.join(scopes)}",
            )
        return principal

    return dependency


def create_app() -> FastAPI:
    _AUDIT_STORE.clear()
    _GOVERNANCE_STORE.clear()
    _RULE_MONITOR_STORE.clear()
    _OPTIMIZATION_JOB_STORE.clear()
    app = FastAPI(
        title="AIRulesEngineO API",
        description="OpenAI-first AI governance and rule evaluation API",
        version=ENGINE_VERSION,
        docs_url=None,
    )

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        detail = exc.detail if isinstance(exc.detail, str) else str(exc.detail)
        request_id = getattr(request.state, "request_id", None)
        response = JSONResponse(
            status_code=exc.status_code,
            content=ErrorEnvelope(
                error="http_error",
                detail=detail,
                request_id=request_id,
            ).model_dump(),
        )
        if request_id:
            response.headers["X-Request-ID"] = request_id
        return response

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        request_id = getattr(request.state, "request_id", None)
        response = JSONResponse(
            status_code=500,
            content=ErrorEnvelope(
                error=type(exc).__name__,
                detail=str(exc),
                request_id=request_id,
            ).model_dump(),
        )
        if request_id:
            response.headers["X-Request-ID"] = request_id
        return response

    @app.middleware("http")
    async def request_id_middleware(request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or f"req_{uuid4().hex}"
        request.state.request_id = request_id
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response

    @app.get("/health", response_model=HealthResponse, tags=["system"])
    def health(catalog: Annotated[URFCatalog, Depends(get_catalog)]) -> HealthResponse:
        return HealthResponse(
            status="ok",
            api_version=API_VERSION,
            engine_version=ENGINE_VERSION,
            catalog_rule_count=len(catalog),
        )

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def root() -> str:
        return _workbench_html()

    @app.get("/docs", response_class=HTMLResponse, include_in_schema=False)
    def swagger_docs() -> HTMLResponse:
        swagger = get_swagger_ui_html(
            openapi_url=app.openapi_url,
            title=f"{app.title} - Swagger UI",
        )
        body = swagger.body.decode("utf-8").replace(
            "<body>",
            """
            <body>
              <div style="position:sticky;top:0;z-index:10000;background:#0f141c;padding:10px 16px;border-bottom:1px solid #263246;font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;">
                <a href="/" style="display:inline-flex;align-items:center;min-height:34px;padding:0 12px;border-radius:6px;background:#2563eb;color:white;text-decoration:none;font-weight:700;">Back to AIRulesEngineO Home</a>
              </div>
            """,
            1,
        )
        return HTMLResponse(body)

    @app.get("/ready", response_model=HealthResponse, tags=["system"])
    def ready(catalog: Annotated[URFCatalog, Depends(get_catalog)]) -> HealthResponse:
        return health(catalog)

    @app.get("/auth/methods", response_model=AuthMethodsResponse, tags=["auth"])
    def auth_methods() -> AuthMethodsResponse:
        return AuthMethodsResponse(strategies=supported_auth_matrix())

    @app.get("/auth/whoami", response_model=AuthWhoAmIResponse, tags=["auth"])
    def auth_whoami(
        principal: Annotated[AuthPrincipal | None, Depends(get_optional_principal)],
    ) -> AuthWhoAmIResponse:
        return AuthWhoAmIResponse(
            authenticated=principal is not None,
            principal=principal.model_dump(mode="json") if principal is not None else None,
        )

    @app.get("/catalogs", response_model=CatalogsResponse, tags=["catalogs"])
    def catalogs(catalog: Annotated[URFCatalog, Depends(get_catalog)]) -> CatalogsResponse:
        return CatalogsResponse(catalogs=[_catalog_summary(catalog)])

    @app.get("/catalogs/{catalog_id}/rules", response_model=CatalogRulesResponse, tags=["catalogs"])
    def catalog_rules(
        catalog_id: str,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        provider: str | None = None,
        rule_type: str | None = None,
        severity: str | None = None,
        category: str | None = None,
        tags: Annotated[list[str] | None, Query()] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> CatalogRulesResponse:
        _require_catalog_id(catalog_id)
        rules = catalog.filter(
            provider=provider,
            rule_type=rule_type,
            severity=severity,
            category=category,
            tags=tags,
        )
        return CatalogRulesResponse(
            catalog_id=catalog_id,
            total_matches=len(rules),
            rules=[rule.model_dump(mode="json") for rule in rules[offset : offset + limit]],
        )

    @app.post(
        "/catalogs/import/validate",
        response_model=CatalogImportResponse,
        tags=["catalogs"],
        dependencies=[Depends(require_any_scope("catalogs.write"))],
    )
    def catalog_import_validate(request: CatalogImportRequest) -> CatalogImportResponse:
        report = validate_catalog_source(request.path)
        return CatalogImportResponse(report=report.as_dict())

    @post_with_idempotency(app, "/evaluate/urf", response_model=URFEvaluateResponse, tags=["evaluate"])
    def evaluate_urf(
        request: URFEvaluateRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> URFEvaluateResponse:
        start = time.perf_counter()
        selected = catalog.filter(
            provider=request.provider,
            rule_type=request.rule_type,
            severity=request.severity,
            category=request.category,
            tags=request.tags or None,
        )
        result = evaluate(selected, request.facts)
        record = _audit_urf_evaluation(
            request=request,
            result=result.as_dict(),
            selected_rule_ids=[rule.universal_rule_id for rule in selected],
            idempotency_key=idempotency_key,
            started_at=start,
            audit_store=audit_store,
        )
        return URFEvaluateResponse(run_id=record.run_id, evaluation=result.as_dict())

    @post_with_idempotency(app, "/evaluate", response_model=URFEvaluateResponse, tags=["evaluate"])
    def evaluate_default(
        request: URFEvaluateRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> URFEvaluateResponse:
        start = time.perf_counter()
        selected = catalog.filter(
            provider=request.provider,
            rule_type=request.rule_type,
            severity=request.severity,
            category=request.category,
            tags=request.tags or None,
        )
        result = evaluate(selected, request.facts)
        record = _audit_urf_evaluation(
            request=request,
            result=result.as_dict(),
            selected_rule_ids=[rule.universal_rule_id for rule in selected],
            idempotency_key=idempotency_key,
            started_at=start,
            audit_store=audit_store,
        )
        return URFEvaluateResponse(run_id=record.run_id, evaluation=result.as_dict())

    @post_with_idempotency(app, "/agents/evaluate", response_model=AgentEvaluateResponse, tags=["agents"])
    def agents_evaluate(
        request: AgentReportRequest,
        agent: Annotated[RuleEngineReportAgent, Depends(get_report_agent)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> AgentEvaluateResponse:
        start = time.perf_counter()
        report = agent.run(request)
        record = _audit_agent_report(
            request=request,
            report=report.model_dump(mode="json"),
            idempotency_key=idempotency_key,
            started_at=start,
            audit_store=audit_store,
        )
        return AgentEvaluateResponse(run_id=record.run_id, report=report)

    @post_with_idempotency(
        app,
        "/agents/{domain}/evaluate",
        response_model=AgentEvaluateResponse,
        tags=["agents"],
    )
    def agent_domain_evaluate(
        domain: str,
        request: AgentReportRequest,
        agent: Annotated[RuleEngineReportAgent, Depends(get_report_agent)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> AgentEvaluateResponse:
        start = time.perf_counter()
        valid_domains = {
            "token",
            "agent",
            "enterprise-automation",
            "workforce-skill",
            "openai-tuning",
            "security-tuning",
        }
        if domain not in valid_domains:
            raise HTTPException(status_code=404, detail=f"Unknown agent domain: {domain}")
        if request.rule_type is None:
            request = request.model_copy(update={"rule_type": domain})
        report = agent.run(request)
        record = _audit_agent_report(
            request=request,
            report=report.model_dump(mode="json"),
            idempotency_key=idempotency_key,
            started_at=start,
            audit_store=audit_store,
        )
        return AgentEvaluateResponse(run_id=record.run_id, report=report)

    @app.get("/overrides", response_model=OverrideSummary, tags=["overrides"])
    def overrides(
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        rule_id: str | None = None,
        active_only: bool = False,
    ) -> OverrideSummary:
        records = store.list_overrides(rule_id=rule_id, active_only=active_only)
        return OverrideSummary(
            status="available",
            overrides=[record.model_dump(mode="json") for record in records],
            total=len(records),
        )

    @app.get("/overrides/{override_id}", response_model=OverrideResponse, tags=["overrides"])
    def get_override(
        override_id: str,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
    ) -> OverrideResponse:
        record = store.get_override(override_id)
        if record is None:
            raise HTTPException(status_code=404, detail=f"Unknown override: {override_id}")
        return OverrideResponse(override=record.model_dump(mode="json"))

    @app.post(
        "/overrides",
        response_model=OverrideResponse,
        tags=["overrides"],
        dependencies=[Depends(require_any_scope("governance.write", "overrides.write"))],
    )
    def create_override(
        request: CreateOverrideRequest,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> OverrideResponse:
        record = store.create_override(RuleOverrideRecord(**request.model_dump(exclude_none=True)))
        audit_store.append(
            AuditRunRecord(
                kind="governance_action",
                status="succeeded",
                request={"operation": "create_override", **request.model_dump(mode="json")},
                response=record.model_dump(mode="json"),
                override_state=record.model_dump(mode="json"),
            )
        )
        return OverrideResponse(override=record.model_dump(mode="json"))

    @app.delete(
        "/overrides/{override_id}",
        response_model=OverrideResponse,
        tags=["overrides"],
        dependencies=[Depends(require_any_scope("governance.write", "overrides.write"))],
    )
    def revoke_override(
        override_id: str,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> OverrideResponse:
        record = store.revoke_override(override_id)
        if record is None:
            raise HTTPException(status_code=404, detail=f"Unknown override: {override_id}")
        audit_store.append(
            AuditRunRecord(
                kind="governance_action",
                status="succeeded",
                request={"operation": "revoke_override", "override_id": override_id},
                response=record.model_dump(mode="json"),
                override_state=record.model_dump(mode="json"),
            )
        )
        return OverrideResponse(override=record.model_dump(mode="json"))

    @app.get("/self-tests", response_model=SelfTestSummary, tags=["operations"])
    def self_tests(catalog: Annotated[URFCatalog, Depends(get_catalog)]) -> SelfTestSummary:
        stats = catalog.stats()
        return SelfTestSummary(
            status="available",
            checks={
                "catalog_loads": True,
                "rule_count": stats.rule_count,
                "enabled_count": stats.enabled_count,
                "operator_count": len(stats.by_operator),
            }
        )

    @app.get("/benchmarks", response_model=BenchmarkSummary, tags=["operations"])
    def benchmarks(catalog: Annotated[URFCatalog, Depends(get_catalog)]) -> BenchmarkSummary:
        start = time.perf_counter()
        result = evaluate(catalog.filter(rule_type="token"), {"max_tokens_set": False})
        elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
        return BenchmarkSummary(
            status="available",
            benchmarks={
                "sample": "token_rules_max_tokens_false",
                "rules_evaluated": result.total_count,
                "elapsed_ms": elapsed_ms,
                "rules_per_second": round(result.total_count / (elapsed_ms / 1000), 2)
                if elapsed_ms
                else None,
            }
        )

    @app.post(
        "/rules/review/run",
        response_model=RuleMonitorRunResponse,
        tags=["rule-monitor"],
        dependencies=[Depends(require_any_scope("rules.write", "governance.write"))],
    )
    def run_rule_review(
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        monitor_store: Annotated[InMemoryRuleMonitorStore, Depends(get_rule_monitor_store)],
        max_proposals: int = 25,
    ) -> RuleMonitorRunResponse:
        start = time.perf_counter()
        run, health, research_updates, proposals = run_continuous_rule_monitor(
            catalog,
            audit_store=audit_store,
            max_proposals=max_proposals,
        )
        monitor_store.replace_snapshot(
            health=health,
            research_updates=research_updates,
            proposals=proposals,
            run=run,
        )
        audit = AuditRunRecord(
            kind="catalog_operation",
            status="succeeded",
            request={"operation": "rules_review_run", "max_proposals": max_proposals},
            selected_rules=[
                record.universal_rule_id for record in health if record.status != "healthy"
            ],
            violations=[
                record.model_dump(mode="json")
                for record in health
                if record.status in {"broken", "stale"}
            ],
            tool_calls=[
                {
                    "name": "run_continuous_rule_monitor",
                    "catalog_rule_count": len(catalog),
                    "research_update_count": len(research_updates),
                    "proposal_count": len(proposals),
                }
            ],
        )
        audit.complete(
            status="succeeded",
            response={
                "run": run.model_dump(mode="json"),
                "summary": {
                    "health": _monitor_health_summary(health),
                    "research_update_count": len(research_updates),
                    "proposal_count": len(proposals),
                },
            },
            latency_ms=_elapsed_ms(start),
        )
        audit_store.append(audit)
        return RuleMonitorRunResponse(
            run=run.model_dump(mode="json"),
            summary={
                "health": _monitor_health_summary(health),
                "research_update_count": len(research_updates),
                "proposal_count": len(proposals),
            },
        )

    @app.get(
        "/rules/health",
        response_model=RuleHealthResponse,
        tags=["rule-monitor"],
        dependencies=[Depends(require_any_scope("rules.read", "governance.read"))],
    )
    def rule_health(
        monitor_store: Annotated[InMemoryRuleMonitorStore, Depends(get_rule_monitor_store)],
        status: str | None = None,
        rule_type: str | None = None,
        limit: int = 200,
    ) -> RuleHealthResponse:
        return RuleHealthResponse(
            health=[
                record.model_dump(mode="json")
                for record in monitor_store.list_health(status=status, rule_type=rule_type, limit=limit)
            ]
        )

    @app.get(
        "/rules/research-updates",
        response_model=ResearchUpdatesResponse,
        tags=["rule-monitor"],
        dependencies=[Depends(require_any_scope("rules.read", "governance.read"))],
    )
    def rule_research_updates(
        monitor_store: Annotated[InMemoryRuleMonitorStore, Depends(get_rule_monitor_store)],
        limit: int = 100,
    ) -> ResearchUpdatesResponse:
        return ResearchUpdatesResponse(
            updates=[record.model_dump(mode="json") for record in monitor_store.list_research_updates(limit=limit)]
        )

    @app.get(
        "/rules/proposals",
        response_model=RuleProposalsResponse,
        tags=["rule-monitor"],
        dependencies=[Depends(require_any_scope("rules.read", "governance.read"))],
    )
    def rule_proposals(
        monitor_store: Annotated[InMemoryRuleMonitorStore, Depends(get_rule_monitor_store)],
        status: str | None = None,
        limit: int = 100,
    ) -> RuleProposalsResponse:
        return RuleProposalsResponse(
            proposals=[
                record.model_dump(mode="json")
                for record in monitor_store.list_proposals(status=status, limit=limit)
            ]
        )

    @app.post(
        "/rules/proposals/{proposal_id}/decision",
        response_model=RuleProposalDecisionResponse,
        tags=["rule-monitor"],
        dependencies=[Depends(require_any_scope("governance.write", "rules.write"))],
    )
    def decide_rule_proposal(
        proposal_id: str,
        request: RuleProposalDecisionRequest,
        monitor_store: Annotated[InMemoryRuleMonitorStore, Depends(get_rule_monitor_store)],
    ) -> RuleProposalDecisionResponse:
        proposal = monitor_store.decide_proposal(
            proposal_id,
            status=request.status,
            decided_by=request.decided_by,
            reason=request.reason,
        )
        if proposal is None:
            raise HTTPException(status_code=404, detail=f"Unknown rule proposal: {proposal_id}")
        return RuleProposalDecisionResponse(proposal=proposal.model_dump(mode="json"))

    @app.get("/api/health", tags=["compat"])
    def compat_health() -> dict:
        return {
            "status": "ok",
            "version": ENGINE_VERSION,
            "token_providers": len(TokenRuleSetRegistry.PROVIDER_IDS),
            "agent_providers": len(AgentTuningRuleSetRegistry.PROVIDER_IDS),
            "catalogs": [RUNTIME_CATALOG_ID],
            "catalog_rule_count": len(get_catalog()),
        }

    @app.get("/api/catalog", tags=["compat"])
    def compat_token_catalog() -> list[dict]:
        return [_ruleset_catalog_item(ruleset) for ruleset in TokenRuleSetRegistry.all()]

    @app.get("/api/agent/catalog", tags=["compat"])
    def compat_agent_catalog() -> list[dict]:
        return [_ruleset_catalog_item(ruleset) for ruleset in AgentTuningRuleSetRegistry.all()]

    @app.get("/api/enterprise/catalog", tags=["compat"])
    def compat_enterprise_catalog() -> list[dict]:
        return [_ruleset_catalog_item(ruleset) for ruleset in EnterpriseAutomationRuleSetRegistry.all()]

    @app.get("/api/workforce/catalog", tags=["compat"])
    def compat_workforce_catalog() -> list[dict]:
        return [_ruleset_catalog_item(ruleset) for ruleset in WorkforceSkillRuleSetRegistry.all()]

    @app.get("/api/providers", tags=["compat"])
    def compat_token_providers() -> list[dict]:
        return [
            {
                "id": ruleset_id.replace("token-", ""),
                "ruleset_id": ruleset_id,
                "name": TokenRuleSetRegistry.get(ruleset_id).ruleset_name,
            }
            for ruleset_id in TokenRuleSetRegistry.PROVIDER_IDS
        ]

    @app.get("/api/agent/providers", tags=["compat"])
    def compat_agent_providers() -> list[dict]:
        return [
            {
                "id": ruleset_id.replace("agent-", ""),
                "ruleset_id": ruleset_id,
                "name": AgentTuningRuleSetRegistry.get(ruleset_id).ruleset_name,
            }
            for ruleset_id in AgentTuningRuleSetRegistry.PROVIDER_IDS
        ]

    @app.get("/api/application-types", tags=["compat"])
    def compat_application_types() -> list[dict]:
        return [_enum_option(item) for item in ApplicationType]

    @app.get("/api/agent/application-types", tags=["compat"])
    def compat_agent_application_types() -> list[dict]:
        return [_enum_option(item) for item in AgentAppType]

    @app.get("/api/agent/frameworks", tags=["compat"])
    def compat_agent_frameworks() -> list[dict]:
        return [_enum_option(item) for item in AgentFramework]

    @app.get("/api/agent/memory-types", tags=["compat"])
    def compat_agent_memory_types() -> list[dict]:
        return [_enum_option(item) for item in MemoryType]

    @app.get("/api/agent/agent-types", tags=["compat"])
    def compat_agent_types() -> list[dict]:
        return [_enum_option(item) for item in AgentType]

    @app.get("/api/workforce/roles", tags=["compat"])
    def compat_workforce_roles() -> list[dict]:
        roles = sorted({entry["role"] for entry in WORKFORCE_SKILL_RULES})
        return [{"value": role, "label": role} for role in roles]

    @app.get("/api/workforce/skills", tags=["compat"])
    def compat_workforce_skills() -> list[dict]:
        return [{"value": key, "label": label} for key, label in SKILL_LABELS.items()]

    @app.get("/api/workforce/test/rule-payloads", tags=["compat"])
    def compat_workforce_rule_payloads() -> list[dict]:
        return [
            {
                "id": entry["id"],
                "name": entry["name"],
                "role": entry["role"],
                "skill_key": entry["skill_key"],
                "threshold": entry["threshold"],
            }
            for entry in WORKFORCE_SKILL_RULES
        ]

    @app.get("/api/rulesets/{ruleset_id}/rules", tags=["compat"])
    def compat_token_rules(ruleset_id: str) -> list[dict]:
        return _compat_rules(TokenRuleSetRegistry, ruleset_id)

    @app.get("/api/agent/rulesets/{ruleset_id}/rules", tags=["compat"])
    def compat_agent_rules(ruleset_id: str) -> list[dict]:
        return _compat_rules(AgentTuningRuleSetRegistry, ruleset_id)

    @app.get("/api/enterprise/rulesets/{ruleset_id}/rules", tags=["compat"])
    def compat_enterprise_rules(ruleset_id: str) -> list[dict]:
        return _compat_rules(EnterpriseAutomationRuleSetRegistry, ruleset_id)

    @app.get("/api/workforce/rulesets/{ruleset_id}/rules", tags=["compat"])
    def compat_workforce_rules(ruleset_id: str) -> list[dict]:
        return _compat_rules(WorkforceSkillRuleSetRegistry, ruleset_id)

    @app.patch("/api/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    def compat_patch_token_rule(ruleset_id: str, rule_id: str, request: RulePatchRequest) -> dict:
        return _compat_patch_rule(TokenRuleSetRegistry, ruleset_id, rule_id, request)

    @app.patch("/api/agent/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    def compat_patch_agent_rule(ruleset_id: str, rule_id: str, request: RulePatchRequest) -> dict:
        return _compat_patch_rule(AgentTuningRuleSetRegistry, ruleset_id, rule_id, request)

    @app.patch("/api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    def compat_patch_enterprise_rule(
        ruleset_id: str, rule_id: str, request: RulePatchRequest
    ) -> dict:
        return _compat_patch_rule(EnterpriseAutomationRuleSetRegistry, ruleset_id, rule_id, request)

    @app.patch("/api/workforce/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    def compat_patch_workforce_rule(
        ruleset_id: str, rule_id: str, request: RulePatchRequest
    ) -> dict:
        return _compat_patch_rule(WorkforceSkillRuleSetRegistry, ruleset_id, rule_id, request)

    @app.post("/api/rulesets/{ruleset_id}/rules/clone", tags=["compat"])
    def compat_clone_token_rule(ruleset_id: str, request: RuleCloneRequest) -> dict:
        return _compat_clone_rule(TokenRuleSetRegistry, ruleset_id, request)

    @app.post("/api/agent/rulesets/{ruleset_id}/rules/clone", tags=["compat"])
    def compat_clone_agent_rule(ruleset_id: str, request: RuleCloneRequest) -> dict:
        return _compat_clone_rule(AgentTuningRuleSetRegistry, ruleset_id, request)

    @app.post("/api/enterprise/rulesets/{ruleset_id}/rules/clone", tags=["compat"])
    def compat_clone_enterprise_rule(ruleset_id: str, request: RuleCloneRequest) -> dict:
        return _compat_clone_rule(EnterpriseAutomationRuleSetRegistry, ruleset_id, request)

    @app.post("/api/workforce/rulesets/{ruleset_id}/rules/clone", tags=["compat"])
    def compat_clone_workforce_rule(ruleset_id: str, request: RuleCloneRequest) -> dict:
        return _compat_clone_rule(WorkforceSkillRuleSetRegistry, ruleset_id, request)

    @app.delete("/api/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    @app.delete("/api/agent/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    @app.delete("/api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    @app.delete("/api/workforce/rulesets/{ruleset_id}/rules/{rule_id}", tags=["compat"])
    def compat_delete_rule_override(ruleset_id: str, rule_id: str) -> dict:
        if not delete_override(ruleset_id, rule_id):
            raise HTTPException(status_code=404, detail=f"No override found for {rule_id!r}")
        return {"status": "deleted", "rule_id": rule_id}

    @app.post("/api/evaluate", tags=["compat"])
    def compat_token_evaluate(request: TokenEvaluateRequest) -> dict:
        return _evaluate_rulesets(_build_token_context(request), _select_rulesets(
            TokenRuleSetRegistry, request.ruleset_ids, request.provider
        ))

    @app.post("/api/evaluate/all", tags=["compat"])
    def compat_token_evaluate_all(request: TokenEvaluateRequest) -> dict:
        return _evaluate_rulesets(_build_token_context(request), TokenRuleSetRegistry.all())

    @app.post("/api/agent/evaluate", tags=["compat"])
    def compat_agent_evaluate(request: AgentTuningEvaluateRequest) -> dict:
        return _evaluate_rulesets(_build_agent_context(request), _select_rulesets(
            AgentTuningRuleSetRegistry, request.ruleset_ids, request.provider
        ))

    @app.post("/api/agent/evaluate/all", tags=["compat"])
    def compat_agent_evaluate_all(request: AgentTuningEvaluateRequest) -> dict:
        return _evaluate_rulesets(_build_agent_context(request), AgentTuningRuleSetRegistry.all())

    @app.post("/api/enterprise/evaluate", tags=["compat"])
    @app.post("/api/enterprise/evaluate/all", tags=["compat"])
    def compat_enterprise_evaluate(request: EnterpriseEvaluateRequest) -> dict:
        rulesets = (
            [EnterpriseAutomationRuleSetRegistry.get(ruleset_id) for ruleset_id in request.ruleset_ids]
            if request.ruleset_ids
            else EnterpriseAutomationRuleSetRegistry.all()
        )
        return _evaluate_rulesets(_build_enterprise_context(request), rulesets)

    @app.post("/api/workforce/evaluate", tags=["compat"])
    @app.post("/api/workforce/evaluate/all", tags=["compat"])
    def compat_workforce_evaluate(request: WorkforceEvaluateRequest) -> dict:
        rulesets = (
            [WorkforceSkillRuleSetRegistry.get(ruleset_id) for ruleset_id in request.ruleset_ids]
            if request.ruleset_ids
            else WorkforceSkillRuleSetRegistry.all()
        )
        return _evaluate_rulesets(_build_workforce_context(request), rulesets)

    @app.get("/api/test/rules", tags=["compat"])
    def compat_token_self_test(iterations: int = 50, detail: bool = False) -> dict:
        _validate_iterations(iterations)
        return _self_test_summary(run_token_self_test(iterations, detail), detail)

    @app.get("/api/test/rules/all", tags=["compat"])
    def compat_full_self_test(iterations: int = 50, detail: bool = False) -> dict:
        _validate_iterations(iterations)
        return _self_test_summary(run_full_self_test(iterations, detail), detail)

    @app.get("/api/test/rules/{ruleset_id}", tags=["compat"])
    def compat_token_ruleset_self_test(
        ruleset_id: str, iterations: int = 50, detail: bool = True
    ) -> dict:
        _validate_iterations(iterations)
        return _ruleset_self_test_report(
            self_test_ruleset(ruleset_id, TokenRuleSetRegistry, TOKEN_SCENARIOS, iterations, detail),
            detail,
        )

    @app.get("/api/agent/test/rules", tags=["compat"])
    def compat_agent_self_test(iterations: int = 50, detail: bool = False) -> dict:
        _validate_iterations(iterations)
        return _self_test_summary(run_agent_self_test(iterations, detail), detail)

    @app.get("/api/agent/test/rules/{ruleset_id}", tags=["compat"])
    def compat_agent_ruleset_self_test(
        ruleset_id: str, iterations: int = 50, detail: bool = True
    ) -> dict:
        _validate_iterations(iterations)
        return _ruleset_self_test_report(
            self_test_ruleset(ruleset_id, AgentTuningRuleSetRegistry, AGENT_SCENARIOS, iterations, detail),
            detail,
        )

    @app.get("/api/enterprise/test/rules", tags=["compat"])
    def compat_enterprise_self_test(iterations: int = 50, detail: bool = False) -> dict:
        _validate_iterations(iterations)
        return _self_test_summary(run_enterprise_self_test(iterations, detail), detail)

    @app.get("/api/enterprise/test/rules/{ruleset_id}", tags=["compat"])
    def compat_enterprise_ruleset_self_test(
        ruleset_id: str, iterations: int = 50, detail: bool = True
    ) -> dict:
        _validate_iterations(iterations)
        return _ruleset_self_test_report(
            self_test_ruleset(
                ruleset_id, EnterpriseAutomationRuleSetRegistry, ENTERPRISE_SCENARIOS, iterations, detail
            ),
            detail,
        )

    @app.get("/api/workforce/test/rules", tags=["compat"])
    def compat_workforce_self_test(iterations: int = 50, detail: bool = False) -> dict:
        _validate_iterations(iterations)
        return _self_test_summary(run_workforce_self_test(iterations, detail), detail)

    @app.get("/api/workforce/test/rules/{ruleset_id}", tags=["compat"])
    def compat_workforce_ruleset_self_test(
        ruleset_id: str, iterations: int = 50, detail: bool = True
    ) -> dict:
        _validate_iterations(iterations)
        return _ruleset_self_test_report(
            self_test_ruleset(
                ruleset_id, WorkforceSkillRuleSetRegistry, WORKFORCE_SCENARIOS, iterations, detail
            ),
            detail,
        )

    @app.get("/api/test/scenarios", tags=["compat"])
    def compat_token_scenarios() -> dict:
        return {name: str(context) for name, context in TOKEN_SCENARIOS.items()}

    @app.get("/api/agent/test/scenarios", tags=["compat"])
    def compat_agent_scenarios() -> dict:
        return {name: str(context) for name, context in AGENT_SCENARIOS.items()}

    @app.get("/api/enterprise/test/scenarios", tags=["compat"])
    def compat_enterprise_scenarios() -> dict:
        return {name: str(context) for name, context in ENTERPRISE_SCENARIOS.items()}

    @app.get("/api/workforce/test/scenarios", tags=["compat"])
    def compat_workforce_scenarios() -> dict:
        return {name: str(context) for name, context in WORKFORCE_SCENARIOS.items()}

    @app.get("/api/urf/catalog", tags=["compat"])
    def compat_urf_catalog(
        rule_type: str | None = None,
        provider: str | None = None,
        severity: str | None = None,
        category: str | None = None,
        tags: str | None = None,
        enabled: bool | None = None,
    ) -> list[dict]:
        return [
            rule.model_dump(mode="json")
            for rule in get_catalog().filter(
                rule_type=rule_type,
                provider=provider,
                enabled=enabled,
                severity=_split_csv(severity),
                category=_split_csv(category),
                tags=_split_csv(tags),
            )
        ]

    @app.get("/api/urf/catalog/{universal_rule_id}", tags=["compat"])
    def compat_urf_catalog_rule(universal_rule_id: str) -> dict:
        rule = get_catalog().get(universal_rule_id)
        if rule is None:
            raise HTTPException(status_code=404, detail=f"URF rule {universal_rule_id!r} not found")
        return rule.model_dump(mode="json")

    @app.post("/api/urf/evaluate", tags=["compat"])
    def compat_urf_evaluate(request: URFEvaluateRequest) -> dict:
        selected = get_catalog().filter(
            provider=request.provider,
            rule_type=request.rule_type,
            severity=request.severity,
            category=request.category,
            tags=request.tags or None,
        )
        return evaluate(selected, request.facts).as_dict()

    @post_with_idempotency(
        app,
        "/governance/guardrails/check",
        response_model=GuardrailCheckResponse,
        tags=["governance"],
    )
    def guardrail_check(
        request: GuardrailCheckRequest,
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        policy: Annotated[GuardrailPolicy, Depends(get_guardrail_policy)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> GuardrailCheckResponse:
        start = time.perf_counter()
        decision = policy.evaluate_action(request.action_type, request.payload)
        record = AuditRunRecord(
            kind="governance_action",
            status="pending_approval" if decision.approval_required else "succeeded",
            idempotency_key=idempotency_key,
            request=request.model_dump(mode="json"),
            approval_state=decision.model_dump(mode="json"),
        )
        record.complete(
            status=record.status,
            response={"decision": decision.model_dump(mode="json")},
            latency_ms=_elapsed_ms(start),
        )
        audit_store.append(record)
        return GuardrailCheckResponse(
            run_id=record.run_id,
            decision=decision.model_dump(mode="json"),
        )

    @app.get("/approvals", response_model=ApprovalsResponse, tags=["governance"])
    def approvals(
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        status: str | None = None,
    ) -> ApprovalsResponse:
        return ApprovalsResponse(
            approvals=[
                record.model_dump(mode="json")
                for record in store.list_approvals(status=status)  # type: ignore[arg-type]
            ]
        )

    @app.post(
        "/approvals",
        response_model=ApprovalResponse,
        tags=["governance"],
        dependencies=[Depends(require_any_scope("governance.write", "approvals.write"))],
    )
    def create_approval(
        request: CreateApprovalRequest,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> ApprovalResponse:
        record = store.create_approval(ApprovalRecord(**request.model_dump()))
        audit_store.append(
            AuditRunRecord(
                kind="governance_action",
                status="pending_approval",
                request={"operation": "create_approval", **request.model_dump(mode="json")},
                response=record.model_dump(mode="json"),
                approval_state=record.model_dump(mode="json"),
            )
        )
        return ApprovalResponse(approval=record.model_dump(mode="json"))

    @app.post(
        "/approvals/{approval_id}/decision",
        response_model=ApprovalResponse,
        tags=["governance"],
        dependencies=[Depends(require_any_scope("governance.write", "approvals.write"))],
    )
    def decide_approval(
        approval_id: str,
        request: ApprovalDecisionRequest,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> ApprovalResponse:
        existing = store.get_approval(approval_id)
        if existing is None:
            raise HTTPException(status_code=404, detail=f"Unknown approval: {approval_id}")
        if not existing.is_pending():
            raise HTTPException(status_code=409, detail=f"Approval already decided: {approval_id}")
        record = store.decide_approval(
            approval_id,
            status=request.status,
            decided_by=request.decided_by,
            reason=request.reason,
        )
        assert record is not None
        audit_store.append(
            AuditRunRecord(
                kind="governance_action",
                status="succeeded",
                request={
                    "operation": "decide_approval",
                    "approval_id": approval_id,
                    **request.model_dump(mode="json"),
                },
                response=record.model_dump(mode="json"),
                approval_state=record.model_dump(mode="json"),
            )
        )
        return ApprovalResponse(approval=record.model_dump(mode="json"))

    @app.post(
        "/governance/approvals/{approval_id}/approve",
        response_model=ApprovalResponse,
        tags=["governance"],
        dependencies=[Depends(require_any_scope("governance.write", "approvals.write"))],
    )
    def approve_approval(
        approval_id: str,
        request: ApprovalDecisionRequest,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> ApprovalResponse:
        request = request.model_copy(update={"status": "approved"})
        return decide_approval(approval_id, request, store, audit_store)

    @app.post(
        "/governance/approvals/{approval_id}/reject",
        response_model=ApprovalResponse,
        tags=["governance"],
        dependencies=[Depends(require_any_scope("governance.write", "approvals.write"))],
    )
    def reject_approval(
        approval_id: str,
        request: ApprovalDecisionRequest,
        store: Annotated[InMemoryGovernanceStore, Depends(get_governance_store)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> ApprovalResponse:
        request = request.model_copy(update={"status": "rejected"})
        return decide_approval(approval_id, request, store, audit_store)

    @app.get(
        "/audit/runs",
        response_model=AuditRunsResponse,
        tags=["audit"],
        dependencies=[Depends(require_any_scope("audit.read", "governance.read"))],
    )
    def audit_runs(
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        kind: str | None = None,
        limit: int = 100,
    ) -> AuditRunsResponse:
        return AuditRunsResponse(
            runs=[record.model_dump(mode="json") for record in audit_store.list_runs(kind=kind, limit=limit)]
        )

    @app.get(
        "/audit/runs/{run_id}",
        response_model=AuditRunResponse,
        tags=["audit"],
        dependencies=[Depends(require_any_scope("audit.read", "governance.read"))],
    )
    def audit_run(
        run_id: str,
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
    ) -> AuditRunResponse:
        record = audit_store.get(run_id)
        if record is None:
            raise HTTPException(status_code=404, detail=f"Unknown audit run: {run_id}")
        return AuditRunResponse(run=record.model_dump(mode="json"))

    @app.get(
        "/optimization/compatibility-baseline",
        response_model=CompatibilityBaselineResponse,
        tags=["optimization"],
    )
    def optimization_compatibility_baseline() -> CompatibilityBaselineResponse:
        return compatibility_baseline()

    @app.post(
        "/optimization/capabilities",
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_capabilities(request: OptimizationRequest) -> dict[str, Any]:
        return build_capability_registry(request)

    @app.post(
        "/optimization/runtime-identity",
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_runtime_identity(request: OptimizationRequest) -> dict[str, Any]:
        return build_runtime_identity_view(request)

    @app.post(
        "/optimization/operations-dashboard",
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_operations_dashboard(request: OptimizationRequest) -> dict[str, Any]:
        return build_operations_dashboard(request)

    @app.post(
        "/optimization/rollout-governance",
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_rollout_governance(request: OptimizationRequest) -> dict[str, Any]:
        return build_rollout_governance(request)

    @post_with_idempotency(
        app,
        "/optimization/optimize",
        response_model=OptimizationResponse | OptimizationJobResponse,
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.write", "governance.write"))],
    )
    def optimization_optimize(
        request: OptimizationRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> OptimizationResponse | OptimizationJobResponse:
        return _run_optimization_operation(
            operation="optimize",
            request=request,
            catalog=catalog,
            audit_store=audit_store,
            job_store=job_store,
            idempotency_key=idempotency_key,
        )

    @post_with_idempotency(
        app,
        "/optimization/validate",
        response_model=OptimizationResponse | OptimizationJobResponse,
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.write", "governance.write"))],
    )
    def optimization_validate(
        request: OptimizationRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> OptimizationResponse | OptimizationJobResponse:
        return _run_optimization_operation(
            operation="validate",
            request=request,
            catalog=catalog,
            audit_store=audit_store,
            job_store=job_store,
            idempotency_key=idempotency_key,
        )

    @post_with_idempotency(
        app,
        "/optimization/simulate",
        response_model=OptimizationResponse | OptimizationJobResponse,
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.write", "governance.write"))],
    )
    def optimization_simulate(
        request: OptimizationRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> OptimizationResponse | OptimizationJobResponse:
        return _run_optimization_operation(
            operation="simulate",
            request=request,
            catalog=catalog,
            audit_store=audit_store,
            job_store=job_store,
            idempotency_key=idempotency_key,
        )

    @post_with_idempotency(
        app,
        "/optimization/certify",
        response_model=OptimizationResponse | OptimizationJobResponse,
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.write", "governance.write"))],
    )
    def optimization_certify(
        request: OptimizationRequest,
        catalog: Annotated[URFCatalog, Depends(get_catalog)],
        audit_store: Annotated[InMemoryAuditStore, Depends(get_audit_store)],
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
        idempotency_key: Annotated[str | None, Header(alias="Idempotency-Key")] = None,
    ) -> OptimizationResponse | OptimizationJobResponse:
        return _run_optimization_operation(
            operation="certify",
            request=request,
            catalog=catalog,
            audit_store=audit_store,
            job_store=job_store,
            idempotency_key=idempotency_key,
        )

    @app.get(
        "/optimization/jobs/{job_id}",
        response_model=OptimizationJobResponse,
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_job(
        job_id: str,
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
    ) -> OptimizationJobResponse:
        job = job_store.get(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail=f"Unknown optimization job: {job_id}")
        return job

    @app.get(
        "/optimization/jobs/{job_id}/events",
        tags=["optimization"],
        dependencies=[Depends(require_any_scope("optimization.read", "governance.read"))],
    )
    def optimization_job_events(
        job_id: str,
        job_store: Annotated[InMemoryOptimizationJobStore, Depends(get_optimization_job_store)],
    ) -> StreamingResponse:
        job = job_store.get(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail=f"Unknown optimization job: {job_id}")

        def stream_events():
            for event in job.progress:
                yield f"event: {event.stage}\n"
                yield f"data: {event.model_dump_json()}\n\n"

        return StreamingResponse(stream_events(), media_type="text/event-stream")

    @app.get("/workbench", response_class=HTMLResponse, tags=["operations"])
    def workbench() -> str:
        return _workbench_html()

    _install_openapi_enrichment(app)
    return app


def post_with_idempotency(app: FastAPI, path: str, **kwargs):
    """Register a POST route and document idempotency header support."""
    return app.post(
        path,
        openapi_extra={
            "parameters": [
                {
                    "name": "Idempotency-Key",
                    "in": "header",
                    "required": False,
                    "schema": {"type": "string"},
                    "description": "Optional idempotency key for mutation-safe clients.",
                }
            ]
        },
        **kwargs,
    )


def _catalog_summary(catalog: URFCatalog) -> CatalogSummary:
    stats = catalog.stats()
    return CatalogSummary(
        id=RUNTIME_CATALOG_ID,
        version=catalog.catalog.version,
        generated_from=catalog.catalog.generated_from,
        rule_count=stats.rule_count,
        enabled_count=stats.enabled_count,
        by_type=stats.by_type,
        by_provider=stats.by_provider,
        by_severity=stats.by_severity,
    )


def _monitor_health_summary(health: list) -> dict[str, int]:
    counts = {"healthy": 0, "needs_review": 0, "stale": 0, "broken": 0}
    for record in health:
        counts[record.status] = counts.get(record.status, 0) + 1
    return counts


def _require_catalog_id(catalog_id: str) -> None:
    if catalog_id != RUNTIME_CATALOG_ID:
        raise HTTPException(status_code=404, detail=f"Unknown catalog: {catalog_id}")


def _audit_urf_evaluation(
    *,
    request: URFEvaluateRequest,
    result: dict,
    selected_rule_ids: list[str],
    idempotency_key: str | None,
    started_at: float,
    audit_store: InMemoryAuditStore,
) -> AuditRunRecord:
    findings = result.get("findings", [])
    violated_ids = {finding.get("universal_rule_id") for finding in findings}
    skipped_rules = [rule_id for rule_id in selected_rule_ids if rule_id not in violated_ids]
    record = AuditRunRecord(
        kind="urf_evaluation",
        status="succeeded",
        idempotency_key=idempotency_key,
        request=request.model_dump(mode="json", exclude_none=True),
        selected_rules=selected_rule_ids,
        skipped_rules=skipped_rules,
        violations=findings,
    )
    record.complete(status="succeeded", response=result, latency_ms=_elapsed_ms(started_at))
    return audit_store.append(record)


def _audit_agent_report(
    *,
    request: AgentReportRequest,
    report: dict,
    idempotency_key: str | None,
    started_at: float,
    audit_store: InMemoryAuditStore,
) -> AuditRunRecord:
    record = AuditRunRecord(
        kind="agent_report",
        status="succeeded",
        idempotency_key=idempotency_key,
        request=request.model_dump(mode="json", exclude_none=True),
        response=report,
        violations=report.get("findings", []),
        tool_calls=report.get("tool_calls", []),
    )
    record.complete(status="succeeded", response=report, latency_ms=_elapsed_ms(started_at))
    return audit_store.append(record)


def _run_optimization_operation(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    catalog: URFCatalog,
    audit_store: InMemoryAuditStore,
    job_store: InMemoryOptimizationJobStore,
    idempotency_key: str | None,
) -> OptimizationResponse | OptimizationJobResponse:
    _require_catalog_id(request.catalog_id)
    request_fingerprint = _optimization_request_fingerprint(operation, request)
    if idempotency_key:
        existing = audit_store.get_by_idempotency_key("optimization", idempotency_key)
        if existing is not None and existing.response:
            if existing.request.get("fingerprint") != request_fingerprint:
                raise HTTPException(
                    status_code=409,
                    detail=(
                        "Idempotency-Key has already been used for a different "
                        "optimization request"
                    ),
                )
            if request.response_mode in {"async", "stream"} and existing.response.get("job_id"):
                return OptimizationJobResponse.model_validate(existing.response)
            return OptimizationResponse.model_validate(existing.response)

    started_at = time.perf_counter()
    run_id = f"opt_{new_optimization_run_suffix()}"
    if request.response_mode in {"async", "stream"}:
        job = job_store.submit(
            operation=operation,
            request=request,
            catalog=catalog,
            run_id=run_id,
        )
        response_payload = job.model_dump(mode="json")
        record = AuditRunRecord(
            run_id=run_id,
            kind="optimization",
            status=_audit_status_for_job(job),
            idempotency_key=idempotency_key,
            request={
                "operation": operation,
                "fingerprint": request_fingerprint,
                "body": request.model_dump(mode="json", exclude_none=True),
                "job_id": job.job_id,
            },
            response=response_payload,
            selected_rules=(
                job.response.audit_report["selected_rules"] if job.response is not None else []
            ),
            violations=(
                [rule.model_dump(mode="json") for rule in job.response.matched_rules]
                if job.response is not None
                else []
            ),
            tool_calls=[
                {
                    "name": "optimization_job_orchestrator",
                    "operation": operation,
                    "job_id": job.job_id,
                    "progress_stages": [event.stage for event in job.progress],
                    "webhook": job.webhook,
                }
            ],
            approval_state={
                "requirements": (
                    job.response.approval_requirements if job.response is not None else []
                )
            },
            cost_estimate=(
                {
                    "provider_model_policy": job.response.provider_model_policy,
                    "cache_metadata": job.response.cache_metadata,
                    "memory_metadata": job.response.memory_metadata,
                    "cost_metadata": job.response.cost_metadata,
                    "final_ruleset_digest": job.response.final_ruleset_digest,
                    "capability_registry": job.response.capability_registry,
                    "agent_identity": job.response.agent_identity,
                    "runtime_enforcement": job.response.runtime_enforcement,
                    "operations_dashboard": job.response.operations_dashboard,
                    "rollout_governance": job.response.rollout_governance,
                    "shadow_comparison": job.response.shadow_comparison,
                    "prompt_diff": job.response.prompt_diff,
                    "promotion_readiness": job.response.promotion_readiness,
                }
                if job.response is not None
                else {}
            ),
        )
        record.complete(
            status=_audit_status_for_job(job),
            response=response_payload,
            latency_ms=_elapsed_ms(started_at),
        )
        audit_store.append(record)
        return job

    response = run_optimization(
        operation=operation,
        request=request,
        catalog=catalog,
        run_id=run_id,
    )
    record = AuditRunRecord(
        run_id=run_id,
        kind="optimization",
        status="pending_approval" if response.status == "needs_approval" else response.status,
        idempotency_key=idempotency_key,
        request={
            "operation": operation,
            "fingerprint": request_fingerprint,
            "body": request.model_dump(mode="json", exclude_none=True),
        },
        response=response.model_dump(mode="json"),
        selected_rules=response.audit_report["selected_rules"],
        violations=[rule.model_dump(mode="json") for rule in response.matched_rules],
        tool_calls=[
            {
                "name": "run_optimization",
                "operation": operation,
                "trace_id": response.trace_id,
                "ruleset_hash": response.ruleset_hash,
            }
        ],
        approval_state={"requirements": response.approval_requirements},
        cost_estimate={
            "provider_model_policy": response.provider_model_policy,
            "cache_metadata": response.cache_metadata,
            "memory_metadata": response.memory_metadata,
            "cost_metadata": response.cost_metadata,
            "final_ruleset_digest": response.final_ruleset_digest,
            "capability_registry": response.capability_registry,
            "agent_identity": response.agent_identity,
            "runtime_enforcement": response.runtime_enforcement,
            "operations_dashboard": response.operations_dashboard,
            "rollout_governance": response.rollout_governance,
            "shadow_comparison": response.shadow_comparison,
            "prompt_diff": response.prompt_diff,
            "promotion_readiness": response.promotion_readiness,
        },
    )
    record.complete(
        status="pending_approval" if response.status == "needs_approval" else response.status,
        response=response.model_dump(mode="json"),
        latency_ms=_elapsed_ms(started_at),
    )
    audit_store.append(record)
    return response


def _audit_status_for_job(job: OptimizationJobResponse) -> str:
    if job.status == "blocked":
        return "blocked"
    if job.status == "failed":
        return "failed"
    return "succeeded"


def _optimization_request_fingerprint(
    operation: OptimizationOperation, request: OptimizationRequest
) -> str:
    payload = {
        "operation": operation,
        "request": request.model_dump(mode="json", exclude_none=False),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def new_optimization_run_suffix() -> str:
    return os.urandom(8).hex()


def _elapsed_ms(started_at: float) -> float:
    return round((time.perf_counter() - started_at) * 1000, 3)


class _RuntimeRuleSet(BaseRuleSet):
    """Ruleset wrapper used to evaluate patched/cloned compatibility rules."""

    def __init__(self, source: BaseRuleSet, rules: list[Rule]) -> None:
        self.ruleset_id = source.ruleset_id
        self.ruleset_name = source.ruleset_name
        self.provider = source.provider
        self.metadata = dict(source.metadata)
        self._runtime_rules = rules
        super().__init__()

    def _build_rules(self) -> list[Rule]:
        return list(self._runtime_rules)


def _enum_value(enum_class, value: str, default):
    try:
        return enum_class(value)
    except ValueError:
        return default


def _build_token_context(request: TokenEvaluateRequest) -> TokenUsageContext:
    return TokenUsageContext(
        provider=request.provider,
        model=request.model,
        input_tokens=request.input_tokens,
        output_tokens=request.output_tokens,
        system_prompt_tokens=request.system_prompt_tokens,
        conversation_turns=request.conversation_turns,
        context_window_size=request.context_window_size,
        prompt_caching_enabled=request.prompt_caching_enabled,
        cache_hit_rate=request.cache_hit_rate,
        batch_processing=request.batch_processing,
        extended_thinking=request.extended_thinking,
        rag_enabled=request.rag_enabled,
        full_document_in_context=request.full_document_in_context,
        max_tokens_set=request.max_tokens_set,
        max_tokens_value=request.max_tokens_value,
        structured_output=request.structured_output,
        streaming=request.streaming,
        model_routing_enabled=request.model_routing_enabled,
        application_type=_enum_value(ApplicationType, request.application_type, ApplicationType.CUSTOM),
        daily_requests=request.daily_requests,
        monthly_budget_usd=request.monthly_budget_usd,
        retry_rate=request.retry_rate,
        error_rate=request.error_rate,
        fine_tuning_available=request.fine_tuning_available,
        metadata=request.metadata,
    )


def _build_agent_context(request: AgentTuningEvaluateRequest) -> AgentTuningContext:
    return AgentTuningContext(
        provider=request.provider,
        model=request.model,
        framework=_enum_value(AgentFramework, request.framework, AgentFramework.CUSTOM),
        agent_type=_enum_value(AgentType, request.agent_type, AgentType.SINGLE),
        application_type=_enum_value(AgentAppType, request.application_type, AgentAppType.CUSTOM),
        tool_count=request.tool_count,
        avg_tool_calls_per_run=request.avg_tool_calls_per_run,
        parallel_tool_calls=request.parallel_tool_calls,
        dynamic_tool_selection=request.dynamic_tool_selection,
        structured_tool_output=request.structured_tool_output,
        tool_timeout_ms=request.tool_timeout_ms,
        retry_on_tool_failure=request.retry_on_tool_failure,
        max_iterations=request.max_iterations,
        memory_type=_enum_value(MemoryType, request.memory_type, MemoryType.NONE),
        memory_compression_enabled=request.memory_compression_enabled,
        checkpoint_enabled=request.checkpoint_enabled,
        agent_state_tokens=request.agent_state_tokens,
        planning_enabled=request.planning_enabled,
        reflection_enabled=request.reflection_enabled,
        goal_decomposition=request.goal_decomposition,
        extended_thinking=request.extended_thinking,
        token_budget_per_run=request.token_budget_per_run,
        avg_input_tokens_per_run=request.avg_input_tokens_per_run,
        avg_output_tokens_per_run=request.avg_output_tokens_per_run,
        avg_tool_response_tokens=request.avg_tool_response_tokens,
        daily_agent_runs=request.daily_agent_runs,
        monthly_budget_usd=request.monthly_budget_usd,
        orchestrator_model=request.orchestrator_model,
        subagent_model=request.subagent_model,
        guardrails_enabled=request.guardrails_enabled,
        human_in_the_loop=request.human_in_the_loop,
        observability_enabled=request.observability_enabled,
        audit_logging=request.audit_logging,
        prompt_caching_enabled=request.prompt_caching_enabled,
        cache_hit_rate=request.cache_hit_rate,
        model_routing_enabled=request.model_routing_enabled,
        streaming_enabled=request.streaming_enabled,
        fallback_model_enabled=request.fallback_model_enabled,
        context_compression_enabled=request.context_compression_enabled,
        metadata=request.metadata,
    )


def _build_enterprise_context(request: EnterpriseEvaluateRequest) -> EnterpriseAutomationContext:
    return EnterpriseAutomationContext(
        automation_enabled=request.automation_enabled,
        triggered_rules={f"rule_{index:03d}" for index in request.triggered_rule_indices},
        metadata=request.metadata,
    )


def _build_workforce_context(request: WorkforceEvaluateRequest) -> WorkforceSkillContext:
    return WorkforceSkillContext(
        role=request.role,
        skills=dict(request.skills),
        certification_status=request.certification_status,
        project_risk_level=request.project_risk_level,
        metadata=request.metadata,
    )


def _select_rulesets(registry, ruleset_ids: list[str], provider: str) -> list[BaseRuleSet]:
    if ruleset_ids:
        return [registry.get(ruleset_id) for ruleset_id in ruleset_ids]
    if provider:
        return [registry.get(provider)]
    raise HTTPException(status_code=400, detail="Provide provider or ruleset_ids")


def _with_overrides(ruleset: BaseRuleSet) -> BaseRuleSet:
    return _RuntimeRuleSet(ruleset, apply_overrides(ruleset.ruleset_id, ruleset.rules))


def _evaluate_rulesets(context, rulesets: list[BaseRuleSet]) -> dict:
    engine = RulesEngine()
    for ruleset in rulesets:
        engine.register_ruleset(_with_overrides(ruleset))
    return engine.evaluate(context, context_label=str(context)).as_dict()


def _ruleset_catalog_item(ruleset: BaseRuleSet) -> dict:
    return {
        "ruleset_id": ruleset.ruleset_id,
        "ruleset_name": ruleset.ruleset_name,
        "provider": ruleset.provider,
        "rule_count": len(apply_overrides(ruleset.ruleset_id, ruleset.rules)),
        "metadata": ruleset.metadata,
    }


def _rule_to_compat(rule: Rule, ruleset_id: str, base_ids: set[str], clone_ids: set[str]) -> dict:
    return {
        "id": rule.id,
        "name": rule.name,
        "description": rule.description,
        "severity": rule.severity.value,
        "category": rule.category,
        "tags": rule.tags,
        "enabled": rule.enabled,
        "recommendation": rule.action.recommendation,
        "estimated_savings": rule.action.estimated_savings,
        "implementation_hint": rule.action.implementation_hint,
        "documentation_url": rule.action.documentation_url,
        "is_patched": bool(list_overrides(ruleset_id).get("patches", {}).get(rule.id)),
        "is_clone": rule.id in clone_ids and rule.id not in base_ids,
    }


def _compat_rules(registry, ruleset_id: str) -> list[dict]:
    try:
        ruleset = registry.get(ruleset_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    overrides = list_overrides(ruleset_id)
    base_ids = {rule.id for rule in ruleset.rules}
    clone_ids = {clone["id"] for clone in overrides.get("clones", [])}
    return [
        _rule_to_compat(rule, ruleset_id, base_ids, clone_ids)
        for rule in apply_overrides(ruleset_id, ruleset.rules)
    ]


def _compat_patch_rule(registry, ruleset_id: str, rule_id: str, request: RulePatchRequest) -> dict:
    ruleset = registry.get(ruleset_id)
    if not any(rule.id == rule_id for rule in apply_overrides(ruleset_id, ruleset.rules)):
        raise HTTPException(status_code=404, detail=f"Rule {rule_id!r} not found")
    patch_rule(ruleset_id, rule_id, request.model_dump(exclude_none=True))
    return next(rule for rule in _compat_rules(registry, ruleset_id) if rule["id"] == rule_id)


def _compat_clone_rule(registry, ruleset_id: str, request: RuleCloneRequest) -> dict:
    ruleset = registry.get(ruleset_id)
    if ruleset.get_rule(request.based_on) is None:
        raise HTTPException(status_code=404, detail=f"Source rule {request.based_on!r} not found")
    existing_ids = {rule.id for rule in apply_overrides(ruleset_id, ruleset.rules)}
    if request.new_rule_id in existing_ids:
        raise HTTPException(status_code=409, detail=f"Rule {request.new_rule_id!r} already exists")
    add_clone(
        ruleset_id,
        {
            "id": request.new_rule_id,
            "based_on": request.based_on,
            "name": request.name,
            "description": request.description,
            "severity": request.severity,
            "category": request.category,
            "recommendation": request.recommendation,
            "estimated_savings": request.estimated_savings,
            "implementation_hint": request.implementation_hint,
            "documentation_url": request.documentation_url,
            "tags": request.tags,
            "enabled": request.enabled,
        },
    )
    return next(rule for rule in _compat_rules(registry, ruleset_id) if rule["id"] == request.new_rule_id)


def _enum_option(item) -> dict:
    return {"value": item.value, "label": item.value.replace("_", " ").title()}


def _validate_iterations(iterations: int) -> None:
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")


def _self_test_summary(summary, include_rule_detail: bool) -> dict:
    return {
        "domain": summary.domain,
        "total_rulesets": summary.total_rulesets,
        "total_rules": summary.total_rules,
        "total_enabled_rules": summary.total_enabled_rules,
        "total_covered_rules": summary.total_covered_rules,
        "overall_coverage_pct": summary.overall_coverage_pct,
        "iterations": summary.iterations,
        "total_evaluations": summary.total_evaluations,
        "total_eval_time_ms": summary.total_eval_time_ms,
        "overall_evaluations_per_second": summary.overall_evaluations_per_second,
        "overall_rules_per_second": summary.overall_rules_per_second,
        "rulesets": [
            _ruleset_self_test_report(report, include_rule_detail) for report in summary.rulesets
        ],
    }


def _ruleset_self_test_report(report, include_rule_detail: bool) -> dict:
    return {
        "ruleset_id": report.ruleset_id,
        "ruleset_name": report.ruleset_name,
        "provider": report.provider,
        "total_rules": report.total_rules,
        "enabled_rules": report.enabled_rules,
        "covered_rules": report.covered_rules,
        "coverage_pct": report.coverage_pct,
        "uncovered_rule_ids": report.uncovered_rule_ids,
        "scenarios_used": report.scenarios_used,
        "iterations": report.iterations,
        "total_evaluations": report.total_evaluations,
        "eval_time_ms_total": report.eval_time_ms_total,
        "eval_time_ms_avg": report.eval_time_ms_avg,
        "evaluations_per_second": report.evaluations_per_second,
        "rules_per_second": report.rules_per_second,
        "rule_checks": [
            {
                "rule_id": check.rule_id,
                "name": check.name,
                "severity": check.severity,
                "category": check.category,
                "enabled": check.enabled,
                "covered": check.covered,
                "fired_in": check.fired_in,
            }
            for check in report.rule_checks
        ]
        if include_rule_detail
        else [],
    }


def _split_csv(value: str | None) -> list[str] | None:
    if value is None:
        return None
    return [item.strip() for item in value.split(",") if item.strip()]


def _install_openapi_enrichment(app: FastAPI) -> None:
    """Attach richer request/response examples to the generated Swagger UI."""

    def custom_openapi() -> dict:
        if app.openapi_schema:
            return app.openapi_schema
        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=(
                "AIRulesEngineO exposes deterministic URF rule evaluation, "
                "Claude-compatible ruleset APIs, agent report orchestration, "
                "catalog lifecycle validation, governance approvals, overrides, "
                "audit trails, and rule self-test benchmarks."
            ),
            routes=app.routes,
        )
        schema["tags"] = _openapi_tags()
        for path, path_item in schema.get("paths", {}).items():
            for method, operation in path_item.items():
                if method not in {"get", "post", "patch", "delete"}:
                    continue
                _enrich_operation(path, method, operation)
        app.openapi_schema = schema
        return app.openapi_schema

    app.openapi = custom_openapi


def _openapi_tags() -> list[dict[str, str]]:
    return [
        {"name": "system", "description": "Runtime health, readiness, and frontend entrypoints."},
        {"name": "catalogs", "description": "Catalog inventory, rule browsing, and source import validation."},
        {"name": "evaluate", "description": "Deterministic URF rule evaluation APIs."},
        {"name": "agents", "description": "OpenAI-assisted reports and specialist domain evaluation."},
        {"name": "governance", "description": "Guardrail checks, approvals, and high-impact action control."},
        {"name": "overrides", "description": "Rule override lifecycle APIs."},
        {"name": "audit", "description": "Persistent run records for evaluation, agents, catalog, and governance actions."},
        {"name": "operations", "description": "Self-tests, benchmarks, and the operator workbench."},
        {"name": "compat", "description": "Claude AIRulesEngineA-compatible API routes."},
    ]


def _enrich_operation(path: str, method: str, operation: dict) -> None:
    doc = _operation_doc(path, method)
    operation["summary"] = doc["summary"]
    operation["description"] = doc["description"]

    for parameter in operation.get("parameters", []):
        name = parameter.get("name", "")
        parameter["description"] = _parameter_description(name, path)

    request_example = _request_example(path, method)
    if request_example is not None:
        content = operation.setdefault("requestBody", {}).setdefault("content", {})
        json_content = content.setdefault("application/json", {})
        json_content["example"] = request_example
        operation["requestBody"].setdefault(
            "description",
            "JSON payload accepted by this endpoint. Use the example as a known-good starting point.",
        )

    responses = operation.setdefault("responses", {})
    for status_code, response in responses.items():
        response.setdefault("description", _response_description(path, method, status_code))
    success_code = "200" if method != "post" or "200" in responses else "201"
    success_response = responses.setdefault(success_code, {"description": "Successful response."})
    example = _response_example(path, method)
    if example is not None:
        json_content = success_response.setdefault("content", {}).setdefault("application/json", {})
        json_content["example"] = example


def _operation_doc(path: str, method: str) -> dict[str, str]:
    route_purpose = _route_purpose(path, method)
    request_text = (
        "Request: send the documented JSON body and optional query/path parameters shown below."
        if method in {"post", "patch"}
        else "Request: use the path and query parameters shown below; no JSON body is required."
    )
    response_text = "Response: returns JSON shaped like the example in the Responses section."
    return {
        "summary": route_purpose["summary"],
        "description": f"{route_purpose['description']}\n\n{request_text}\n\n{response_text}",
    }


def _route_purpose(path: str, method: str) -> dict[str, str]:
    if path in {"/health", "/ready", "/api/health"}:
        return {
            "summary": "Check API health and readiness",
            "description": "Confirms the service is running and reports catalog/ruleset availability.",
        }
    if path == "/catalogs":
        return {
            "summary": "List configured catalogs",
            "description": "Returns the runtime catalog inventory. AIRulesEngineO currently serves one catalog: urf-default.",
        }
    if path == "/catalogs/{catalog_id}/rules":
        return {
            "summary": "Browse executable URF rules",
            "description": "Lists rules from a catalog with filters for provider, domain, severity, category, tags, limit, and offset.",
        }
    if path == "/catalogs/import/validate":
        return {
            "summary": "Validate catalog lifecycle source",
            "description": "Validates JSON, Markdown, or DOCX catalog sources and reports unsupported URF operators.",
        }
    if path in {"/evaluate/urf", "/evaluate", "/api/urf/evaluate"}:
        return {
            "summary": "Evaluate URF rules",
            "description": "Runs deterministic Universal Rule Format rules against a flat facts dictionary.",
        }
    if path.startswith("/agents/") or path.startswith("/api/agents/"):
        return {
            "summary": "Run agent-assisted rule reporting",
            "description": "Builds a structured report using deterministic findings and the configured AI reporting layer.",
        }
    if "/guardrails/check" in path:
        return {
            "summary": "Check governance guardrails",
            "description": "Evaluates whether a high-impact action is allowed, blocked, or requires approval.",
        }
    if path.startswith("/overrides"):
        return {
            "summary": "Manage rule overrides",
            "description": "Lists, creates, or revokes scoped governance overrides.",
        }
    if path.startswith("/approvals"):
        return {
            "summary": "Manage approval workflow",
            "description": "Creates approval requests, lists approvals, and records approval decisions.",
        }
    if path.startswith("/audit/runs"):
        return {
            "summary": "Inspect audit runs",
            "description": "Returns durable audit records for evaluations, reports, catalog operations, and governance actions.",
        }
    if "/test/rules" in path:
        return {
            "summary": "Run rule coverage and benchmark self-test",
            "description": "Executes curated scenarios to measure rule coverage and evaluation throughput.",
        }
    if path.endswith("/test/scenarios"):
        return {
            "summary": "List self-test scenarios",
            "description": "Returns the named scenarios used by coverage and benchmark tests.",
        }
    if "rulesets" in path and method == "get":
        return {
            "summary": "List deterministic ruleset rules",
            "description": "Returns all rules in a provider/domain ruleset, including persisted patches and clones.",
        }
    if "rulesets" in path and method == "patch":
        return {
            "summary": "Patch deterministic rule metadata",
            "description": "Persists editable rule metadata such as name, severity, category, recommendation, tags, and enabled status.",
        }
    if "rulesets" in path and path.endswith("/clone"):
        return {
            "summary": "Clone deterministic rule",
            "description": "Creates a new rule that reuses an existing rule condition but has editable metadata.",
        }
    if "rulesets" in path and method == "delete":
        return {
            "summary": "Delete persisted rule override",
            "description": "Deletes a persisted patch or clone. Base source rules are not removed.",
        }
    if path.endswith("/catalog") or path in {
        "/api/catalog",
        "/api/agent/catalog",
        "/api/enterprise/catalog",
        "/api/workforce/catalog",
    }:
        return {
            "summary": "List provider/domain rulesets",
            "description": "Returns deterministic Python rulesets for the selected domain.",
        }
    if path.endswith("/evaluate") or path.endswith("/evaluate/all"):
        return {
            "summary": "Evaluate deterministic Python rulesets",
            "description": "Runs a domain context against one or more deterministic Python rulesets.",
        }
    return {
        "summary": operation_name_from_path(path, method),
        "description": "AIRulesEngineO API operation.",
    }


def operation_name_from_path(path: str, method: str) -> str:
    return f"{method.upper()} {path}".replace("{", "").replace("}", "")


def _parameter_description(name: str, path: str) -> str:
    descriptions = {
        "catalog_id": "Catalog identifier. Use urf-default for the configured runtime catalog.",
        "universal_rule_id": "Universal Rule Format rule identifier, for example URF-0018.",
        "ruleset_id": "Deterministic Python ruleset identifier, for example token-openai.",
        "rule_id": "Source rule identifier, for example TOK-U-001.",
        "provider": "Provider filter such as openai, anthropic, microsoft, universal, or xai.",
        "rule_type": "Rule domain: token, agent, enterprise-automation, workforce-skill, openai-tuning, or security-tuning.",
        "severity": "Severity filter: critical, warning, optimization, or info. Compatibility routes accept comma-separated values where documented.",
        "category": "Rule category filter such as output-control or governance.",
        "tags": "Tag filter. Repeat query values for native routes or use comma-separated values on compatibility routes.",
        "limit": "Maximum number of records to return.",
        "offset": "Zero-based pagination offset.",
        "kind": "Audit run kind filter such as urf_evaluation, agent_report, catalog_operation, or governance_action.",
        "iterations": "Benchmark repeat count. Use 1 for a quick smoke test; higher values produce steadier throughput numbers.",
        "detail": "When true, include per-rule coverage detail in self-test responses.",
        "status": "Approval status filter: pending, approved, or rejected.",
    }
    return descriptions.get(name, f"Parameter used by {path}.")


def _response_description(path: str, method: str, status_code: str) -> str:
    if status_code.startswith("2"):
        return f"Successful {method.upper()} response for {path}."
    if status_code == "404":
        return "Requested rule, catalog, approval, override, or audit run was not found."
    if status_code == "422":
        return "Validation error. Check required fields, enums, and request body shape."
    return "Error response with an error code and detail message."


def _request_example(path: str, method: str):
    if method == "patch":
        return {
            "name": "Patched max token rule",
            "severity": "warning",
            "recommendation": "Set max_tokens for this workload class.",
            "tags": ["token", "override"],
            "enabled": True,
        }
    if method != "post":
        return None
    if path in {"/evaluate/urf", "/evaluate", "/api/urf/evaluate"}:
        return {
            "provider": "openai",
            "rule_type": "token",
            "facts": {"max_tokens_set": False, "structured_output": False},
            "tags": ["universal"],
        }
    if path == "/api/evaluate":
        return {"provider": "openai", "model": "gpt-5.5", "max_tokens_set": False}
    if path == "/api/agent/evaluate":
        return {"provider": "openai", "max_iterations": 0, "guardrails_enabled": False}
    if path == "/api/enterprise/evaluate":
        return {"automation_enabled": True, "triggered_rule_indices": [1, 2, 10]}
    if path == "/api/workforce/evaluate":
        return {"role": "AI Product Manager", "skills": {"ai_strategy": 0}}
    if path.endswith("/clone"):
        return {
            "new_rule_id": "TOK-U-001-CUSTOM",
            "based_on": "TOK-U-001",
            "name": "Custom max token control",
            "description": "Custom clone for local policy testing.",
            "severity": "warning",
            "category": "output-control",
            "recommendation": "Set a workload-specific output cap.",
            "tags": ["custom", "token"],
            "enabled": True,
        }
    if path == "/agents/evaluate" or path.startswith("/agents/"):
        return {
            "request_text": "Review this OpenAI chatbot for token controls.",
            "facts": {"max_tokens_set": False},
            "provider": "openai",
            "rule_type": "token",
        }
    if path == "/catalogs/import/validate":
        return {"path": "docs/tuning/rules/latest/universal_rules.json"}
    if path == "/governance/guardrails/check":
        return {
            "action_type": "disable_rule",
            "payload": {"rule_id": "TOK-U-001", "reason": "maintenance window"},
        }
    if path == "/overrides":
        return {
            "rule_id": "TOK-U-001",
            "reason": "Temporary exception during migration.",
            "requested_by": "ops@example.com",
            "scope": {"environment": "staging"},
        }
    if path == "/approvals":
        return {
            "action_type": "disable_rule",
            "requested_by": "ops@example.com",
            "payload": {"rule_id": "TOK-U-001"},
        }
    if path.endswith("/decision"):
        return {"status": "approved", "decided_by": "lead@example.com", "reason": "Approved change window."}
    return None


def _response_example(path: str, method: str):
    if path in {"/health", "/ready", "/api/health"}:
        return {"status": "ok", "api_version": API_VERSION, "engine_version": ENGINE_VERSION, "catalog_rule_count": 639}
    if path == "/catalogs":
        return {
            "api_version": API_VERSION,
            "catalogs": [
                {
                    "id": RUNTIME_CATALOG_ID,
                    "version": "1.0",
                    "generated_from": "AIRulesEngineO",
                    "rule_count": 639,
                    "enabled_count": 639,
                    "by_type": {
                        "token": 144,
                        "agent": 215,
                        "enterprise-automation": 100,
                        "workforce-skill": 100,
                        "openai-tuning": 40,
                        "security-tuning": 40,
                    },
                    "by_provider": {"openai": 79, "universal": 200},
                    "by_severity": {"critical": 157, "warning": 295, "optimization": 99, "info": 8},
                }
            ],
        }
    if path == "/catalogs/{catalog_id}/rules" or path == "/api/urf/catalog":
        return {
            "api_version": API_VERSION,
            "catalog_id": RUNTIME_CATALOG_ID,
            "total_matches": 1,
            "rules": [
                {
                    "universal_rule_id": "URF-0018",
                    "source_rule_id": "TOK-U-001",
                    "name": "max_tokens not set",
                    "rule_type": "token",
                    "provider": "openai",
                    "severity": "critical",
                    "category": "output-control",
                }
            ],
        }
    if "evaluate" in path:
        return {
            "api_version": API_VERSION,
            "run_id": "run_example",
            "evaluation": {
                "total_count": 17,
                "passed_count": 16,
                "violation_count": 1,
                "score": 94.12,
                "findings": [{"universal_rule_id": "URF-0018", "source_rule_id": "TOK-U-001", "severity": "critical"}],
            },
        }
    if "/test/rules" in path:
        return {
            "domain": "all",
            "total_rulesets": 21,
            "total_rules": 559,
            "overall_coverage_pct": 99.6,
            "overall_rules_per_second": 100000.0,
            "rulesets": [],
        }
    if "rulesets" in path and method == "get":
        return [
            {
                "id": "TOK-U-001",
                "name": "max_tokens not set",
                "severity": "critical",
                "category": "output-control",
                "enabled": True,
                "is_patched": False,
                "is_clone": False,
            }
        ]
    if "rulesets" in path and method in {"patch", "post"}:
        return {
            "id": "TOK-U-001-CUSTOM",
            "name": "Custom max token control",
            "severity": "warning",
            "category": "output-control",
            "enabled": True,
            "is_patched": method == "patch",
            "is_clone": method == "post",
        }
    if "rulesets" in path and method == "delete":
        return {"status": "deleted", "rule_id": "TOK-U-001-CUSTOM"}
    if path.startswith("/audit/runs"):
        return {"api_version": API_VERSION, "runs": [{"run_id": "run_example", "kind": "urf_evaluation", "status": "succeeded"}]}
    if path.startswith("/overrides"):
        return {"api_version": API_VERSION, "status": "available", "overrides": []}
    if path.startswith("/approvals"):
        return {"api_version": API_VERSION, "approvals": [{"approval_id": "apr_example", "status": "pending"}]}
    if path == "/governance/guardrails/check":
        return {"api_version": API_VERSION, "run_id": "run_example", "decision": {"allowed": False, "approval_required": True}}
    if path.endswith("/roles"):
        return [{"value": "AI Product Manager", "label": "AI Product Manager"}]
    if path.endswith("/skills"):
        return [{"value": "ai_strategy", "label": "AI Strategy"}]
    if path.endswith("/rule-payloads"):
        return [{"id": "WRK-001", "role": "AI Product Manager", "skill_key": "ai_strategy", "threshold": 2}]
    if path.endswith("/catalog") or path in {"/api/catalog", "/api/agent/catalog", "/api/enterprise/catalog", "/api/workforce/catalog"}:
        return [{"ruleset_id": "token-openai", "ruleset_name": "OpenAI Token Optimization", "provider": "openai", "rule_count": 39}]
    return None


def _workbench_html() -> str:
    return WORKBENCH_HTML_PATH.read_text()


app = create_app()
