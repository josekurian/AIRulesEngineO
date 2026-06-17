"""RulesEngine FastAPI application.
Start: uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
"""
from __future__ import annotations

import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from rules_engine import RulesEngine
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.agent import (
    AgentTuningRuleSetRegistry, AgentTuningContext,
    AgentAppType, AgentType, MemoryType, AgentFramework,
)
from rules_engine.rulesets.enterprise import (
    EnterpriseAutomationRuleSetRegistry, EnterpriseAutomationContext,
)
from rules_engine.rulesets.workforce import (
    WorkforceSkillRuleSetRegistry, WorkforceSkillContext,
)
from rules_engine.rulesets.workforce.data import SKILL_LABELS

from api.models import (
    EvaluateRequest, EvaluateResponse, RuleSetResultOut,
    ViolationOut, RuleOut, RuleSetCatalogItem,
    AgentEvaluateRequest, RulePatchRequest, RuleCloneRequest,
    RuleCheckOut, RuleSetSelfTestReportOut, SelfTestSummaryOut,
    AgentEvaluationRequest, AgentEvaluationResponse, AgentToolCallOut,
    AgentInfoOut, AgentsStatusOut,
    URFEvaluateRequest, URFEvaluateResponse,
    EnterpriseEvaluateRequest, WorkforceEvaluateRequest,
)
from api.rule_overrides import apply_overrides, patch_rule, add_clone, delete_override, list_overrides
from rules_engine.core.selftest import (
    TOKEN_SCENARIOS, AGENT_SCENARIOS, ENTERPRISE_SCENARIOS, WORKFORCE_SCENARIOS,
    self_test_ruleset, run_token_self_test, run_agent_self_test, run_full_self_test,
    run_enterprise_self_test, run_workforce_self_test,
)
from rules_engine.agents import (
    SupervisorAgent, TokenOptimizationAgent, AgentTuningAgent,
    EnterpriseAutomationAgent, WorkforceSkillAgent,
)
from rules_engine.agents.tools import (
    evaluate_token_rules, evaluate_agent_rules,
    evaluate_enterprise_rules, evaluate_workforce_rules,
)
from rules_engine.core.facts import token_facts, agent_facts
from rules_engine.core.urf import UniversalRule
from rules_engine.core.urf_evaluator import URFCatalog, evaluate as urf_evaluate_rules

# ── App setup ─────────────────────────────────────────────────────────────────
app = FastAPI(
    title="RulesEngine API",
    description="Token optimization + Agent tuning rules engine for AI model providers",
    version="2.0.0",
)

# Pre-load all rule sets on startup
_ = TokenRuleSetRegistry.all()
_ = AgentTuningRuleSetRegistry.all()
_ = EnterpriseAutomationRuleSetRegistry.all()
_ = WorkforceSkillRuleSetRegistry.all()

# Pre-load the Universal Rule Format (URF) catalog (559 rules) on startup.
_URF_CATALOG = URFCatalog.load()

BASE_DIR = Path(__file__).parent.parent


# ── Shared helpers ────────────────────────────────────────────────────────────

def _result_to_out(result) -> RuleSetResultOut:
    return RuleSetResultOut(
        ruleset_id=result.ruleset_id,
        ruleset_name=result.ruleset_name,
        provider=result.provider,
        score=result.score,
        passed=result.passed_count,
        violations=result.violation_count,
        total_rules=result.total_count,
        violations_detail=[
            ViolationOut(
                rule_id=v.rule_id, rule_name=v.rule_name,
                severity=v.severity.value, category=v.category,
                description=v.description,
                recommendation=v.action.recommendation,
                estimated_savings=v.action.estimated_savings,
                implementation_hint=v.action.implementation_hint,
                documentation_url=v.action.documentation_url,
                tags=v.tags,
            )
            for v in sorted(result.violations, key=lambda x: x.weight, reverse=True)
        ],
    )


# ── Self-test helpers ────────────────────────────────────────────────────────

def _ruleset_report_to_out(report) -> RuleSetSelfTestReportOut:
    return RuleSetSelfTestReportOut(
        ruleset_id=report.ruleset_id,
        ruleset_name=report.ruleset_name,
        provider=report.provider,
        total_rules=report.total_rules,
        enabled_rules=report.enabled_rules,
        covered_rules=report.covered_rules,
        coverage_pct=report.coverage_pct,
        uncovered_rule_ids=report.uncovered_rule_ids,
        scenarios_used=report.scenarios_used,
        iterations=report.iterations,
        total_evaluations=report.total_evaluations,
        eval_time_ms_total=report.eval_time_ms_total,
        eval_time_ms_avg=report.eval_time_ms_avg,
        evaluations_per_second=report.evaluations_per_second,
        rules_per_second=report.rules_per_second,
        rule_checks=[
            RuleCheckOut(
                rule_id=c.rule_id, name=c.name, severity=c.severity,
                category=c.category, enabled=c.enabled,
                covered=c.covered, fired_in=c.fired_in,
            )
            for c in report.rule_checks
        ],
    )


def _summary_to_out(summary) -> SelfTestSummaryOut:
    return SelfTestSummaryOut(
        domain=summary.domain,
        total_rulesets=summary.total_rulesets,
        total_rules=summary.total_rules,
        total_enabled_rules=summary.total_enabled_rules,
        total_covered_rules=summary.total_covered_rules,
        overall_coverage_pct=summary.overall_coverage_pct,
        iterations=summary.iterations,
        total_evaluations=summary.total_evaluations,
        total_eval_time_ms=summary.total_eval_time_ms,
        overall_evaluations_per_second=summary.overall_evaluations_per_second,
        overall_rules_per_second=summary.overall_rules_per_second,
        rulesets=[_ruleset_report_to_out(r) for r in summary.rulesets],
    )


# ── Token helpers ─────────────────────────────────────────────────────────────

def _build_token_context(req: EvaluateRequest) -> TokenUsageContext:
    try:
        app_type = ApplicationType(req.application_type)
    except ValueError:
        app_type = ApplicationType.CUSTOM
    return TokenUsageContext(
        provider=req.provider, model=req.model,
        input_tokens=req.input_tokens, output_tokens=req.output_tokens,
        system_prompt_tokens=req.system_prompt_tokens,
        conversation_turns=req.conversation_turns,
        context_window_size=req.context_window_size,
        prompt_caching_enabled=req.prompt_caching_enabled,
        cache_hit_rate=req.cache_hit_rate,
        batch_processing=req.batch_processing,
        extended_thinking=req.extended_thinking,
        rag_enabled=req.rag_enabled,
        full_document_in_context=req.full_document_in_context,
        max_tokens_set=req.max_tokens_set,
        max_tokens_value=req.max_tokens_value,
        structured_output=req.structured_output,
        streaming=req.streaming,
        model_routing_enabled=req.model_routing_enabled,
        application_type=app_type,
        daily_requests=req.daily_requests,
        monthly_budget_usd=req.monthly_budget_usd,
        retry_rate=req.retry_rate,
        error_rate=req.error_rate,
        fine_tuning_available=req.fine_tuning_available,
        metadata=req.metadata,
    )


# ── Agent helpers ─────────────────────────────────────────────────────────────

def _build_agent_context(req: AgentEvaluateRequest) -> AgentTuningContext:
    def _enum(cls, val, default):
        try:
            return cls(val)
        except ValueError:
            return default

    return AgentTuningContext(
        provider=req.provider,
        model=req.model,
        framework=_enum(AgentFramework, req.framework, AgentFramework.CUSTOM),
        agent_type=_enum(AgentType, req.agent_type, AgentType.SINGLE),
        application_type=_enum(AgentAppType, req.application_type, AgentAppType.CUSTOM),
        tool_count=req.tool_count,
        avg_tool_calls_per_run=req.avg_tool_calls_per_run,
        parallel_tool_calls=req.parallel_tool_calls,
        dynamic_tool_selection=req.dynamic_tool_selection,
        structured_tool_output=req.structured_tool_output,
        tool_timeout_ms=req.tool_timeout_ms,
        retry_on_tool_failure=req.retry_on_tool_failure,
        max_iterations=req.max_iterations,
        memory_type=_enum(MemoryType, req.memory_type, MemoryType.NONE),
        memory_compression_enabled=req.memory_compression_enabled,
        checkpoint_enabled=req.checkpoint_enabled,
        agent_state_tokens=req.agent_state_tokens,
        planning_enabled=req.planning_enabled,
        reflection_enabled=req.reflection_enabled,
        goal_decomposition=req.goal_decomposition,
        extended_thinking=req.extended_thinking,
        token_budget_per_run=req.token_budget_per_run,
        avg_input_tokens_per_run=req.avg_input_tokens_per_run,
        avg_output_tokens_per_run=req.avg_output_tokens_per_run,
        avg_tool_response_tokens=req.avg_tool_response_tokens,
        daily_agent_runs=req.daily_agent_runs,
        monthly_budget_usd=req.monthly_budget_usd,
        orchestrator_model=req.orchestrator_model,
        subagent_model=req.subagent_model,
        guardrails_enabled=req.guardrails_enabled,
        human_in_the_loop=req.human_in_the_loop,
        observability_enabled=req.observability_enabled,
        audit_logging=req.audit_logging,
        prompt_caching_enabled=req.prompt_caching_enabled,
        cache_hit_rate=req.cache_hit_rate,
        model_routing_enabled=req.model_routing_enabled,
        streaming_enabled=req.streaming_enabled,
        fallback_model_enabled=req.fallback_model_enabled,
        context_compression_enabled=req.context_compression_enabled,
        metadata=req.metadata,
    )


# ── Enterprise automation helpers ────────────────────────────────────────────

def _build_enterprise_context(req: EnterpriseEvaluateRequest) -> EnterpriseAutomationContext:
    return EnterpriseAutomationContext(
        automation_enabled=req.automation_enabled,
        triggered_rules={f"rule_{i:03d}" for i in req.triggered_rule_indices},
        metadata=req.metadata,
    )


# ── Workforce skill helpers ──────────────────────────────────────────────────

def _build_workforce_context(req: WorkforceEvaluateRequest) -> WorkforceSkillContext:
    return WorkforceSkillContext(
        role=req.role,
        skills=dict(req.skills),
        certification_status=req.certification_status,
        project_risk_level=req.project_risk_level,
        metadata=req.metadata,
    )


# ══════════════════════════════════════════════════════════════════════════════
#  TOKEN OPTIMIZATION ROUTES  (existing — unchanged)
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "version": "2.0.0",
        "token_providers": len(TokenRuleSetRegistry.PROVIDER_IDS),
        "agent_providers": len(AgentTuningRuleSetRegistry.PROVIDER_IDS),
    }


@app.get("/api/catalog", response_model=list[RuleSetCatalogItem])
def catalog():
    """Return catalog of all registered token rule sets."""
    return [
        RuleSetCatalogItem(
            ruleset_id=rs.ruleset_id, ruleset_name=rs.ruleset_name,
            provider=rs.provider, rule_count=len(rs.rules), metadata=rs.metadata,
        )
        for rs in TokenRuleSetRegistry.all()
    ]


def _rule_to_out(rule, ruleset_id: str, base_ids: set, clone_ids: set) -> RuleOut:
    return RuleOut(
        id=rule.id, name=rule.name, description=rule.description,
        severity=rule.severity.value, category=rule.category,
        tags=rule.tags, enabled=rule.enabled,
        recommendation=rule.action.recommendation,
        estimated_savings=rule.action.estimated_savings,
        implementation_hint=rule.action.implementation_hint,
        documentation_url=rule.action.documentation_url,
        is_patched=(rule.id in base_ids and rule.id not in clone_ids and
                    bool(list_overrides(ruleset_id).get("patches", {}).get(rule.id))),
        is_clone=rule.id in clone_ids,
    )


@app.get("/api/rulesets/{ruleset_id}/rules", response_model=list[RuleOut])
def get_rules(ruleset_id: str):
    """Return all rules for a specific token rule set (overrides applied)."""
    try:
        rs = TokenRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"RuleSet '{ruleset_id}' not found")
    from api.rule_overrides import list_overrides
    ov = list_overrides(ruleset_id)
    base_ids   = {r.id for r in rs.rules}
    clone_ids  = {c["id"] for c in ov.get("clones", [])}
    rules = apply_overrides(ruleset_id, rs.rules)
    return [_rule_to_out(r, ruleset_id, base_ids, clone_ids) for r in rules]


@app.patch("/api/rulesets/{ruleset_id}/rules/{rule_id}", response_model=RuleOut)
def update_rule(ruleset_id: str, rule_id: str, req: RulePatchRequest):
    """Patch metadata fields on an existing token rule. Persisted across restarts."""
    try:
        rs = TokenRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"RuleSet '{ruleset_id}' not found")
    base_rule = rs.get_rule(rule_id)
    if not base_rule:
        raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found in '{ruleset_id}'")
    fields = {k: v for k, v in req.model_dump().items() if v is not None}
    patch_rule(ruleset_id, rule_id, fields)
    patched = apply_overrides(ruleset_id, [base_rule])[0]
    base_ids  = {r.id for r in TokenRuleSetRegistry.get(ruleset_id).rules}
    clone_ids = {c["id"] for c in list_overrides(ruleset_id).get("clones", [])}
    return _rule_to_out(patched, ruleset_id, base_ids, clone_ids)


@app.post("/api/rulesets/{ruleset_id}/rules/clone", response_model=RuleOut)
def clone_rule(ruleset_id: str, req: RuleCloneRequest):
    """Add a new rule cloned from an existing one (shares its condition). Persisted."""
    try:
        rs = TokenRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"RuleSet '{ruleset_id}' not found")
    if not rs.get_rule(req.based_on):
        raise HTTPException(status_code=404, detail=f"Source rule '{req.based_on}' not found")
    all_ids = {r.id for r in apply_overrides(ruleset_id, rs.rules)}
    if req.new_rule_id in all_ids:
        raise HTTPException(status_code=409, detail=f"Rule ID '{req.new_rule_id}' already exists in '{ruleset_id}'")
    clone_data = {"id": req.new_rule_id, "based_on": req.based_on,
                  "name": req.name, "description": req.description,
                  "severity": req.severity, "category": req.category,
                  "recommendation": req.recommendation, "estimated_savings": req.estimated_savings,
                  "implementation_hint": req.implementation_hint, "documentation_url": req.documentation_url,
                  "tags": req.tags, "enabled": req.enabled}
    add_clone(ruleset_id, clone_data)
    return RuleOut(id=req.new_rule_id, name=req.name, description=req.description,
                   severity=req.severity, category=req.category,
                   tags=req.tags, enabled=req.enabled,
                   recommendation=req.recommendation, estimated_savings=req.estimated_savings,
                   implementation_hint=req.implementation_hint, documentation_url=req.documentation_url,
                   is_clone=True)


@app.delete("/api/rulesets/{ruleset_id}/rules/{rule_id}")
def delete_rule_override(ruleset_id: str, rule_id: str):
    """Remove a patch or clone override. Base rules cannot be deleted."""
    removed = delete_override(ruleset_id, rule_id)
    if not removed:
        raise HTTPException(status_code=404, detail=f"No override found for rule '{rule_id}' in '{ruleset_id}'")
    return {"status": "deleted", "rule_id": rule_id}


@app.post("/api/evaluate", response_model=EvaluateResponse)
def evaluate(req: EvaluateRequest):
    """Evaluate context against one or more token rule sets."""
    ctx = _build_token_context(req)
    engine = RulesEngine()
    if req.ruleset_ids:
        for rid in req.ruleset_ids:
            try:
                engine.register_ruleset(TokenRuleSetRegistry.get(rid))
            except KeyError:
                raise HTTPException(status_code=404, detail=f"RuleSet '{rid}' not found")
    elif req.provider:
        try:
            engine.register_ruleset(TokenRuleSetRegistry.get(req.provider))
        except KeyError:
            raise HTTPException(status_code=404, detail=f"Provider '{req.provider}' not found")
    else:
        raise HTTPException(status_code=400, detail="Provide 'provider' or 'ruleset_ids'")
    report = engine.evaluate(ctx, context_label=str(ctx))
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in report.results],
    )


@app.post("/api/evaluate/all", response_model=EvaluateResponse)
def evaluate_all(req: EvaluateRequest):
    """Evaluate context against ALL provider token rule sets."""
    ctx = _build_token_context(req)
    engine = RulesEngine()
    for rs in TokenRuleSetRegistry.all():
        engine.register_ruleset(rs)
    report = engine.evaluate(ctx, context_label=str(ctx))
    results = sorted(report.results, key=lambda r: r.score, reverse=True)
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in results],
    )


@app.get("/api/application-types")
def application_types():
    return [{"value": e.value, "label": e.value.replace("_", " ").title()} for e in ApplicationType]


@app.get("/api/providers")
def providers():
    return [
        {"id": pid.replace("token-", ""), "ruleset_id": pid,
         "name": TokenRuleSetRegistry.get(pid).ruleset_name}
        for pid in TokenRuleSetRegistry.PROVIDER_IDS
    ]


# ══════════════════════════════════════════════════════════════════════════════
#  SELF-TEST / BENCHMARK ROUTES — TOKEN OPTIMIZATION
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/test/rules", response_model=SelfTestSummaryOut)
def test_token_rules(iterations: int = 50, detail: bool = False):
    """Run the rule-coverage self-test and performance benchmark across all
    token-optimization rule sets.

    - **iterations**: number of times to repeat the scenario sweep when
      benchmarking throughput (higher = more stable rules/sec figure).
    - **detail**: include per-rule coverage breakdown for every rule set.
    """
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    summary = run_token_self_test(iterations=iterations, include_rule_detail=detail)
    return _summary_to_out(summary)


@app.get("/api/test/rules/all", response_model=SelfTestSummaryOut)
def test_all_rules(iterations: int = 50, detail: bool = False):
    """Run the rule-coverage self-test and performance benchmark across
    EVERY rule set — all 9 token-optimization providers and all 10
    agent-tuning providers (19 rule sets total).

    - **iterations**: number of times to repeat the scenario sweep when
      benchmarking throughput (higher = more stable rules/sec figure).
    - **detail**: include per-rule coverage breakdown for every rule set.

    NOTE: registered before ``/api/test/rules/{ruleset_id}`` so that the
    literal path segment "all" is not captured as a ruleset_id.
    """
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    summary = run_full_self_test(iterations=iterations, include_rule_detail=detail)
    return _summary_to_out(summary)


@app.get("/api/test/rules/{ruleset_id}", response_model=RuleSetSelfTestReportOut)
def test_token_ruleset(ruleset_id: str, iterations: int = 50, detail: bool = True):
    """Run the rule-coverage self-test and performance benchmark for a single
    token-optimization rule set (e.g. ``token-anthropic``)."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    try:
        report = self_test_ruleset(ruleset_id, TokenRuleSetRegistry, TOKEN_SCENARIOS,
                                    iterations=iterations, include_rule_detail=detail)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"RuleSet '{ruleset_id}' not found")
    return _ruleset_report_to_out(report)


@app.get("/api/test/scenarios")
def test_token_scenarios():
    """List the named scenario contexts used for token rule self-testing."""
    return {name: str(ctx) for name, ctx in TOKEN_SCENARIOS.items()}


# ══════════════════════════════════════════════════════════════════════════════
#  AGENT TUNING ROUTES
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/agent/catalog", response_model=list[RuleSetCatalogItem])
def agent_catalog():
    """Return catalog of all registered agent tuning rule sets."""
    return [
        RuleSetCatalogItem(
            ruleset_id=rs.ruleset_id, ruleset_name=rs.ruleset_name,
            provider=rs.provider, rule_count=len(rs.rules), metadata=rs.metadata,
        )
        for rs in AgentTuningRuleSetRegistry.all()
    ]


@app.get("/api/agent/rulesets/{ruleset_id}/rules", response_model=list[RuleOut])
def get_agent_rules(ruleset_id: str):
    """Return all rules for a specific agent tuning rule set (overrides applied)."""
    try:
        rs = AgentTuningRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent RuleSet '{ruleset_id}' not found")
    ov = list_overrides(ruleset_id)
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in ov.get("clones", [])}
    rules = apply_overrides(ruleset_id, rs.rules)
    return [_rule_to_out(r, ruleset_id, base_ids, clone_ids) for r in rules]


@app.patch("/api/agent/rulesets/{ruleset_id}/rules/{rule_id}", response_model=RuleOut)
def update_agent_rule(ruleset_id: str, rule_id: str, req: RulePatchRequest):
    """Patch metadata fields on an existing agent rule. Persisted across restarts."""
    try:
        rs = AgentTuningRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent RuleSet '{ruleset_id}' not found")
    base_rule = rs.get_rule(rule_id)
    if not base_rule:
        # Could be a clone — find it in overrides
        clones = list_overrides(ruleset_id).get("clones", [])
        clone = next((c for c in clones if c["id"] == rule_id), None)
        if not clone:
            raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found in '{ruleset_id}'")
    fields = {k: v for k, v in req.model_dump().items() if v is not None}
    patch_rule(ruleset_id, rule_id, fields)
    if base_rule:
        patched = apply_overrides(ruleset_id, [base_rule])[0]
    else:
        patched = apply_overrides(ruleset_id, rs.rules)[-1]  # last = most recently added clone
        patched = next((r for r in apply_overrides(ruleset_id, rs.rules) if r.id == rule_id), patched)
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in list_overrides(ruleset_id).get("clones", [])}
    return _rule_to_out(patched, ruleset_id, base_ids, clone_ids)


@app.post("/api/agent/rulesets/{ruleset_id}/rules/clone", response_model=RuleOut)
def clone_agent_rule(ruleset_id: str, req: RuleCloneRequest):
    """Add a new agent rule cloned from an existing one (shares its condition)."""
    try:
        rs = AgentTuningRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent RuleSet '{ruleset_id}' not found")
    if not rs.get_rule(req.based_on):
        raise HTTPException(status_code=404, detail=f"Source rule '{req.based_on}' not found")
    all_ids = {r.id for r in apply_overrides(ruleset_id, rs.rules)}
    if req.new_rule_id in all_ids:
        raise HTTPException(status_code=409, detail=f"Rule ID '{req.new_rule_id}' already exists in '{ruleset_id}'")
    clone_data = {"id": req.new_rule_id, "based_on": req.based_on,
                  "name": req.name, "description": req.description,
                  "severity": req.severity, "category": req.category,
                  "recommendation": req.recommendation, "estimated_savings": req.estimated_savings,
                  "implementation_hint": req.implementation_hint, "documentation_url": req.documentation_url,
                  "tags": req.tags, "enabled": req.enabled}
    add_clone(ruleset_id, clone_data)
    return RuleOut(id=req.new_rule_id, name=req.name, description=req.description,
                   severity=req.severity, category=req.category,
                   tags=req.tags, enabled=req.enabled,
                   recommendation=req.recommendation, estimated_savings=req.estimated_savings,
                   implementation_hint=req.implementation_hint, documentation_url=req.documentation_url,
                   is_clone=True)


@app.delete("/api/agent/rulesets/{ruleset_id}/rules/{rule_id}")
def delete_agent_rule_override(ruleset_id: str, rule_id: str):
    """Remove a patch or clone override from an agent rule set."""
    removed = delete_override(ruleset_id, rule_id)
    if not removed:
        raise HTTPException(status_code=404, detail=f"No override found for rule '{rule_id}' in '{ruleset_id}'")
    return {"status": "deleted", "rule_id": rule_id}


@app.post("/api/agent/evaluate", response_model=EvaluateResponse)
def agent_evaluate(req: AgentEvaluateRequest):
    """Evaluate agent context against one or more agent tuning rule sets."""
    ctx = _build_agent_context(req)
    engine = RulesEngine()
    if req.ruleset_ids:
        for rid in req.ruleset_ids:
            try:
                engine.register_ruleset(AgentTuningRuleSetRegistry.get(rid))
            except KeyError:
                raise HTTPException(status_code=404, detail=f"Agent RuleSet '{rid}' not found")
    elif req.provider:
        try:
            engine.register_ruleset(AgentTuningRuleSetRegistry.get(req.provider))
        except KeyError:
            raise HTTPException(status_code=404, detail=f"Agent provider '{req.provider}' not found")
    else:
        raise HTTPException(status_code=400, detail="Provide 'provider' or 'ruleset_ids'")
    report = engine.evaluate(ctx, context_label=str(ctx))
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in report.results],
    )


@app.post("/api/agent/evaluate/all", response_model=EvaluateResponse)
def agent_evaluate_all(req: AgentEvaluateRequest):
    """Evaluate agent context against ALL agent tuning rule sets."""
    ctx = _build_agent_context(req)
    engine = RulesEngine()
    for rs in AgentTuningRuleSetRegistry.all():
        engine.register_ruleset(rs)
    report = engine.evaluate(ctx, context_label=str(ctx))
    results = sorted(report.results, key=lambda r: r.score, reverse=True)
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in results],
    )


@app.get("/api/agent/providers")
def agent_providers():
    return [
        {"id": pid.replace("agent-", ""), "ruleset_id": pid,
         "name": AgentTuningRuleSetRegistry.get(pid).ruleset_name}
        for pid in AgentTuningRuleSetRegistry.PROVIDER_IDS
    ]


@app.get("/api/agent/application-types")
def agent_application_types():
    return [{"value": e.value, "label": e.value.replace("_", " ").title()} for e in AgentAppType]


@app.get("/api/agent/frameworks")
def agent_frameworks():
    return [{"value": e.value, "label": e.value.replace("_", " ").title()} for e in AgentFramework]


@app.get("/api/agent/memory-types")
def agent_memory_types():
    return [{"value": e.value, "label": e.value.replace("_", " ").title()} for e in MemoryType]


@app.get("/api/agent/agent-types")
def agent_types_list():
    return [{"value": e.value, "label": e.value.replace("_", " ").title()} for e in AgentType]


# ══════════════════════════════════════════════════════════════════════════════
#  SELF-TEST / BENCHMARK ROUTES — AGENT TUNING
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/agent/test/rules", response_model=SelfTestSummaryOut)
def test_agent_rules(iterations: int = 50, detail: bool = False):
    """Run the rule-coverage self-test and performance benchmark across all
    agent-tuning rule sets.

    - **iterations**: number of times to repeat the scenario sweep when
      benchmarking throughput (higher = more stable rules/sec figure).
    - **detail**: include per-rule coverage breakdown for every rule set.
    """
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    summary = run_agent_self_test(iterations=iterations, include_rule_detail=detail)
    return _summary_to_out(summary)


@app.get("/api/agent/test/rules/{ruleset_id}", response_model=RuleSetSelfTestReportOut)
def test_agent_ruleset(ruleset_id: str, iterations: int = 50, detail: bool = True):
    """Run the rule-coverage self-test and performance benchmark for a single
    agent-tuning rule set (e.g. ``agent-openai``)."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    try:
        report = self_test_ruleset(ruleset_id, AgentTuningRuleSetRegistry, AGENT_SCENARIOS,
                                    iterations=iterations, include_rule_detail=detail)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Agent RuleSet '{ruleset_id}' not found")
    return _ruleset_report_to_out(report)


@app.get("/api/agent/test/scenarios")
def test_agent_scenarios():
    """List the named scenario contexts used for agent rule self-testing."""
    return {name: str(ctx) for name, ctx in AGENT_SCENARIOS.items()}


# ══════════════════════════════════════════════════════════════════════════════
#  ENTERPRISE AUTOMATION ROUTES  (EAUTO-001..100 / URF-0360..0459)
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/enterprise/catalog", response_model=list[RuleSetCatalogItem])
def enterprise_catalog():
    """Return catalog of the enterprise-automation rule set."""
    return [
        RuleSetCatalogItem(
            ruleset_id=rs.ruleset_id, ruleset_name=rs.ruleset_name,
            provider=rs.provider, rule_count=len(rs.rules), metadata=rs.metadata,
        )
        for rs in EnterpriseAutomationRuleSetRegistry.all()
    ]


@app.get("/api/enterprise/rulesets/{ruleset_id}/rules", response_model=list[RuleOut])
def get_enterprise_rules(ruleset_id: str):
    """Return all rules for the enterprise-automation rule set (overrides applied)."""
    try:
        rs = EnterpriseAutomationRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Enterprise RuleSet '{ruleset_id}' not found")
    ov = list_overrides(ruleset_id)
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in ov.get("clones", [])}
    rules = apply_overrides(ruleset_id, rs.rules)
    return [_rule_to_out(r, ruleset_id, base_ids, clone_ids) for r in rules]


@app.patch("/api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}", response_model=RuleOut)
def update_enterprise_rule(ruleset_id: str, rule_id: str, req: RulePatchRequest):
    """Patch metadata fields on an existing enterprise-automation rule. Persisted across restarts."""
    try:
        rs = EnterpriseAutomationRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Enterprise RuleSet '{ruleset_id}' not found")
    base_rule = rs.get_rule(rule_id)
    if not base_rule:
        raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found in '{ruleset_id}'")
    fields = {k: v for k, v in req.model_dump().items() if v is not None}
    patch_rule(ruleset_id, rule_id, fields)
    patched = apply_overrides(ruleset_id, [base_rule])[0]
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in list_overrides(ruleset_id).get("clones", [])}
    return _rule_to_out(patched, ruleset_id, base_ids, clone_ids)


@app.post("/api/enterprise/rulesets/{ruleset_id}/rules/clone", response_model=RuleOut)
def clone_enterprise_rule(ruleset_id: str, req: RuleCloneRequest):
    """Add a new enterprise-automation rule cloned from an existing one (shares its condition)."""
    try:
        rs = EnterpriseAutomationRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Enterprise RuleSet '{ruleset_id}' not found")
    if not rs.get_rule(req.based_on):
        raise HTTPException(status_code=404, detail=f"Source rule '{req.based_on}' not found")
    all_ids = {r.id for r in apply_overrides(ruleset_id, rs.rules)}
    if req.new_rule_id in all_ids:
        raise HTTPException(status_code=409, detail=f"Rule ID '{req.new_rule_id}' already exists in '{ruleset_id}'")
    clone_data = {"id": req.new_rule_id, "based_on": req.based_on,
                  "name": req.name, "description": req.description,
                  "severity": req.severity, "category": req.category,
                  "recommendation": req.recommendation, "estimated_savings": req.estimated_savings,
                  "implementation_hint": req.implementation_hint, "documentation_url": req.documentation_url,
                  "tags": req.tags, "enabled": req.enabled}
    add_clone(ruleset_id, clone_data)
    return RuleOut(id=req.new_rule_id, name=req.name, description=req.description,
                   severity=req.severity, category=req.category,
                   tags=req.tags, enabled=req.enabled,
                   recommendation=req.recommendation, estimated_savings=req.estimated_savings,
                   implementation_hint=req.implementation_hint, documentation_url=req.documentation_url,
                   is_clone=True)


@app.delete("/api/enterprise/rulesets/{ruleset_id}/rules/{rule_id}")
def delete_enterprise_rule_override(ruleset_id: str, rule_id: str):
    """Remove a patch or clone override from the enterprise-automation rule set."""
    removed = delete_override(ruleset_id, rule_id)
    if not removed:
        raise HTTPException(status_code=404, detail=f"No override found for rule '{rule_id}' in '{ruleset_id}'")
    return {"status": "deleted", "rule_id": rule_id}


@app.post("/api/enterprise/evaluate", response_model=EvaluateResponse)
def enterprise_evaluate(req: EnterpriseEvaluateRequest):
    """Evaluate an enterprise-automation context against one or more rule sets."""
    ctx = _build_enterprise_context(req)
    engine = RulesEngine()
    if req.ruleset_ids:
        for rid in req.ruleset_ids:
            try:
                engine.register_ruleset(EnterpriseAutomationRuleSetRegistry.get(rid))
            except KeyError:
                raise HTTPException(status_code=404, detail=f"Enterprise RuleSet '{rid}' not found")
    else:
        for rs in EnterpriseAutomationRuleSetRegistry.all():
            engine.register_ruleset(rs)
    report = engine.evaluate(ctx, context_label=str(ctx))
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in report.results],
    )


@app.post("/api/enterprise/evaluate/all", response_model=EvaluateResponse)
def enterprise_evaluate_all(req: EnterpriseEvaluateRequest):
    """Evaluate an enterprise-automation context against ALL enterprise-automation rule sets."""
    return enterprise_evaluate(req)


@app.get("/api/enterprise/test/rules", response_model=SelfTestSummaryOut)
def test_enterprise_rules(iterations: int = 50, detail: bool = False):
    """Run the rule-coverage self-test and performance benchmark across the
    enterprise-automation rule set (EAUTO-001..100)."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    summary = run_enterprise_self_test(iterations=iterations, include_rule_detail=detail)
    return _summary_to_out(summary)


@app.get("/api/enterprise/test/rules/{ruleset_id}", response_model=RuleSetSelfTestReportOut)
def test_enterprise_ruleset(ruleset_id: str, iterations: int = 50, detail: bool = True):
    """Run the rule-coverage self-test and performance benchmark for the
    enterprise-automation rule set."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    try:
        report = self_test_ruleset(ruleset_id, EnterpriseAutomationRuleSetRegistry, ENTERPRISE_SCENARIOS,
                                    iterations=iterations, include_rule_detail=detail)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Enterprise RuleSet '{ruleset_id}' not found")
    return _ruleset_report_to_out(report)


@app.get("/api/enterprise/test/scenarios")
def test_enterprise_scenarios():
    """List the named scenario contexts used for enterprise-automation rule self-testing."""
    return {name: str(ctx) for name, ctx in ENTERPRISE_SCENARIOS.items()}


# ══════════════════════════════════════════════════════════════════════════════
#  WORKFORCE SKILL ROUTES  (WRK-001..100 / URF-0460..0559)
# ══════════════════════════════════════════════════════════════════════════════

@app.get("/api/workforce/catalog", response_model=list[RuleSetCatalogItem])
def workforce_catalog():
    """Return catalog of the workforce-skill rule set."""
    return [
        RuleSetCatalogItem(
            ruleset_id=rs.ruleset_id, ruleset_name=rs.ruleset_name,
            provider=rs.provider, rule_count=len(rs.rules), metadata=rs.metadata,
        )
        for rs in WorkforceSkillRuleSetRegistry.all()
    ]


@app.get("/api/workforce/rulesets/{ruleset_id}/rules", response_model=list[RuleOut])
def get_workforce_rules(ruleset_id: str):
    """Return all rules for the workforce-skill rule set (overrides applied)."""
    try:
        rs = WorkforceSkillRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Workforce RuleSet '{ruleset_id}' not found")
    ov = list_overrides(ruleset_id)
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in ov.get("clones", [])}
    rules = apply_overrides(ruleset_id, rs.rules)
    return [_rule_to_out(r, ruleset_id, base_ids, clone_ids) for r in rules]


@app.patch("/api/workforce/rulesets/{ruleset_id}/rules/{rule_id}", response_model=RuleOut)
def update_workforce_rule(ruleset_id: str, rule_id: str, req: RulePatchRequest):
    """Patch metadata fields on an existing workforce-skill rule. Persisted across restarts."""
    try:
        rs = WorkforceSkillRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Workforce RuleSet '{ruleset_id}' not found")
    base_rule = rs.get_rule(rule_id)
    if not base_rule:
        raise HTTPException(status_code=404, detail=f"Rule '{rule_id}' not found in '{ruleset_id}'")
    fields = {k: v for k, v in req.model_dump().items() if v is not None}
    patch_rule(ruleset_id, rule_id, fields)
    patched = apply_overrides(ruleset_id, [base_rule])[0]
    base_ids  = {r.id for r in rs.rules}
    clone_ids = {c["id"] for c in list_overrides(ruleset_id).get("clones", [])}
    return _rule_to_out(patched, ruleset_id, base_ids, clone_ids)


@app.post("/api/workforce/rulesets/{ruleset_id}/rules/clone", response_model=RuleOut)
def clone_workforce_rule(ruleset_id: str, req: RuleCloneRequest):
    """Add a new workforce-skill rule cloned from an existing one (shares its condition)."""
    try:
        rs = WorkforceSkillRuleSetRegistry.get(ruleset_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Workforce RuleSet '{ruleset_id}' not found")
    if not rs.get_rule(req.based_on):
        raise HTTPException(status_code=404, detail=f"Source rule '{req.based_on}' not found")
    all_ids = {r.id for r in apply_overrides(ruleset_id, rs.rules)}
    if req.new_rule_id in all_ids:
        raise HTTPException(status_code=409, detail=f"Rule ID '{req.new_rule_id}' already exists in '{ruleset_id}'")
    clone_data = {"id": req.new_rule_id, "based_on": req.based_on,
                  "name": req.name, "description": req.description,
                  "severity": req.severity, "category": req.category,
                  "recommendation": req.recommendation, "estimated_savings": req.estimated_savings,
                  "implementation_hint": req.implementation_hint, "documentation_url": req.documentation_url,
                  "tags": req.tags, "enabled": req.enabled}
    add_clone(ruleset_id, clone_data)
    return RuleOut(id=req.new_rule_id, name=req.name, description=req.description,
                   severity=req.severity, category=req.category,
                   tags=req.tags, enabled=req.enabled,
                   recommendation=req.recommendation, estimated_savings=req.estimated_savings,
                   implementation_hint=req.implementation_hint, documentation_url=req.documentation_url,
                   is_clone=True)


@app.delete("/api/workforce/rulesets/{ruleset_id}/rules/{rule_id}")
def delete_workforce_rule_override(ruleset_id: str, rule_id: str):
    """Remove a patch or clone override from the workforce-skill rule set."""
    removed = delete_override(ruleset_id, rule_id)
    if not removed:
        raise HTTPException(status_code=404, detail=f"No override found for rule '{rule_id}' in '{ruleset_id}'")
    return {"status": "deleted", "rule_id": rule_id}


@app.post("/api/workforce/evaluate", response_model=EvaluateResponse)
def workforce_evaluate(req: WorkforceEvaluateRequest):
    """Evaluate a workforce-skill context against one or more rule sets."""
    ctx = _build_workforce_context(req)
    engine = RulesEngine()
    if req.ruleset_ids:
        for rid in req.ruleset_ids:
            try:
                engine.register_ruleset(WorkforceSkillRuleSetRegistry.get(rid))
            except KeyError:
                raise HTTPException(status_code=404, detail=f"Workforce RuleSet '{rid}' not found")
    else:
        for rs in WorkforceSkillRuleSetRegistry.all():
            engine.register_ruleset(rs)
    report = engine.evaluate(ctx, context_label=str(ctx))
    return EvaluateResponse(
        context=report.context_summary,
        overall_score=report.overall_score,
        total_violations=report.total_violations,
        rulesets=[_result_to_out(r) for r in report.results],
    )


@app.post("/api/workforce/evaluate/all", response_model=EvaluateResponse)
def workforce_evaluate_all(req: WorkforceEvaluateRequest):
    """Evaluate a workforce-skill context against ALL workforce-skill rule sets."""
    return workforce_evaluate(req)


@app.get("/api/workforce/roles")
def workforce_roles():
    """List the AI roles referenced by the workforce-skill rules (WRK-001..100)."""
    from rules_engine.rulesets.workforce.data import WORKFORCE_SKILL_RULES
    roles = sorted({entry["role"] for entry in WORKFORCE_SKILL_RULES})
    return [{"value": r, "label": r} for r in roles]


@app.get("/api/workforce/skills")
def workforce_skills():
    """List the skill keys (and human labels) referenced by the workforce-skill rules."""
    return [{"value": key, "label": label} for key, label in SKILL_LABELS.items()]


@app.get("/api/workforce/test/rule-payloads")
def workforce_test_rule_payloads():
    """For each WRK-001..100 rule, return the role/skill_key/threshold needed to
    construct a request that fires (or does not fire) that specific rule.

    Used by the Workforce Rule Test Lab UI to build a per-rule test payload:
      fired:     {"role": role, "skills": {skill_key: max(threshold - 1, 0)}}
      not_fired: {"role": role, "skills": {skill_key: threshold}}
    """
    from rules_engine.rulesets.workforce.data import WORKFORCE_SKILL_RULES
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


@app.get("/api/workforce/test/rules", response_model=SelfTestSummaryOut)
def test_workforce_rules(iterations: int = 50, detail: bool = False):
    """Run the rule-coverage self-test and performance benchmark across the
    workforce-skill rule set (WRK-001..100)."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    summary = run_workforce_self_test(iterations=iterations, include_rule_detail=detail)
    return _summary_to_out(summary)


@app.get("/api/workforce/test/rules/{ruleset_id}", response_model=RuleSetSelfTestReportOut)
def test_workforce_ruleset(ruleset_id: str, iterations: int = 50, detail: bool = True):
    """Run the rule-coverage self-test and performance benchmark for the
    workforce-skill rule set."""
    if iterations < 1 or iterations > 1000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 1000")
    try:
        report = self_test_ruleset(ruleset_id, WorkforceSkillRuleSetRegistry, WORKFORCE_SCENARIOS,
                                    iterations=iterations, include_rule_detail=detail)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Workforce RuleSet '{ruleset_id}' not found")
    return _ruleset_report_to_out(report)


@app.get("/api/workforce/test/scenarios")
def test_workforce_scenarios():
    """List the named scenario contexts used for workforce-skill rule self-testing."""
    return {name: str(ctx) for name, ctx in WORKFORCE_SCENARIOS.items()}


# ══════════════════════════════════════════════════════════════════════════════
#  MULTI-AGENT (SUPERVISOR + SPECIALISTS)
# ══════════════════════════════════════════════════════════════════════════════
#
# These endpoints wrap the Claude-powered agent layer in
# rules_engine.agents. The deterministic engine above remains the source of
# truth for rule evaluation; these agents call it as a *tool*, then use
# Claude to classify/route requests and synthesize prioritized,
# natural-language reports.
#
# All endpoints require ANTHROPIC_API_KEY to be set in the environment —
# /api/agents/status reports whether it's configured without making any
# API calls, so callers can check before invoking the others.

# Factory functions — overridable in tests (e.g. via monkeypatch) to inject
# a fake Anthropic client without making real network calls or requiring
# ANTHROPIC_API_KEY.

def _make_supervisor_agent() -> SupervisorAgent:
    return SupervisorAgent()


def _make_token_agent() -> TokenOptimizationAgent:
    return TokenOptimizationAgent()


def _make_agent_tuning_agent() -> AgentTuningAgent:
    return AgentTuningAgent()


def _make_enterprise_agent() -> EnterpriseAutomationAgent:
    return EnterpriseAutomationAgent()


def _make_workforce_agent() -> WorkforceSkillAgent:
    return WorkforceSkillAgent()


def _agent_run_to_response(result) -> AgentEvaluationResponse:
    return AgentEvaluationResponse(
        final_text=result.final_text,
        tool_calls=[
            AgentToolCallOut(agent=tc["agent"], tool=tc["tool"], input=tc["input"], result=tc["result"])
            for tc in result.tool_calls
        ],
    )


def _run_agent_or_503(agent, message: str) -> AgentEvaluationResponse:
    try:
        result = agent.run(message)
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Agent call failed ({type(exc).__name__}): {exc}. "
                   f"Is ANTHROPIC_API_KEY configured?",
        )
    return _agent_run_to_response(result)


# Deterministic fast-path: maps AgentEvaluationRequest.domain -> the
# RulesEngine tool function, its tool name, the specialist agent name it
# would otherwise be routed to, and which `*_context` field to use.
_DOMAIN_TOOL_MAP = {
    "token": (evaluate_token_rules, "evaluate_token_rules", TokenOptimizationAgent.name, "token_context"),
    "agent": (evaluate_agent_rules, "evaluate_agent_rules", AgentTuningAgent.name, "agent_context"),
    "enterprise": (evaluate_enterprise_rules, "evaluate_enterprise_rules", EnterpriseAutomationAgent.name, "enterprise_context"),
    "workforce": (evaluate_workforce_rules, "evaluate_workforce_rules", WorkforceSkillAgent.name, "workforce_context"),
}


def _run_deterministic_evaluation(req: AgentEvaluationRequest) -> AgentEvaluationResponse:
    """Bypass the Supervisor LLM and call the deterministic RulesEngine
    directly for ``req.domain``. Works without ANTHROPIC_API_KEY."""
    try:
        tool_fn, tool_name, agent_name, context_field = _DOMAIN_TOOL_MAP[req.domain]
    except KeyError:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown domain {req.domain!r}. Expected one of: {sorted(_DOMAIN_TOOL_MAP)}",
        )

    context = getattr(req, context_field)
    tool_input = {"context": context, "ruleset_ids": req.ruleset_ids}
    report = tool_fn(tool_input)

    if "error" in report:
        final_text = f"Deterministic {req.domain} evaluation failed: {report['error']}"
    else:
        final_text = (
            f"Deterministic {req.domain} evaluation complete. "
            f"Overall score: {report.get('overall_score')}. "
            f"Total violations: {report.get('total_violations')}."
        )

    return AgentEvaluationResponse(
        final_text=final_text,
        tool_calls=[
            AgentToolCallOut(agent=agent_name, tool=tool_name, input=tool_input, result=report)
        ],
    )


@app.get("/api/agents/status", response_model=AgentsStatusOut)
def agents_status():
    """Report whether the agent layer is configured, without calling Claude."""
    return AgentsStatusOut(
        anthropic_api_key_configured=bool(os.environ.get("ANTHROPIC_API_KEY")),
        model=SupervisorAgent.model,
        agents=[
            AgentInfoOut(
                name=SupervisorAgent.name,
                description="Routes requests to the token-optimization, agent-tuning, enterprise-automation, and/or workforce-skill specialists and synthesizes a consolidated report.",
                tools=[
                    "consult_token_optimization_agent",
                    "consult_agent_tuning_agent",
                    "consult_enterprise_automation_agent",
                    "consult_workforce_skill_agent",
                ],
            ),
            AgentInfoOut(
                name=TokenOptimizationAgent.name,
                description="Runs the 144-rule token-optimization engine (9 providers) and prioritizes findings.",
                tools=["evaluate_token_rules", "list_token_providers"],
            ),
            AgentInfoOut(
                name=AgentTuningAgent.name,
                description="Runs the 215-rule agent-tuning engine (10 providers/frameworks) and prioritizes findings.",
                tools=["evaluate_agent_rules", "list_agent_providers"],
            ),
            AgentInfoOut(
                name=EnterpriseAutomationAgent.name,
                description="Runs the 100-rule enterprise-automation engine and prioritizes findings.",
                tools=["evaluate_enterprise_rules", "list_enterprise_rulesets"],
            ),
            AgentInfoOut(
                name=WorkforceSkillAgent.name,
                description="Runs the 100-rule workforce-skill engine and prioritizes findings.",
                tools=["evaluate_workforce_rules", "list_workforce_rulesets"],
            ),
        ],
    )


@app.post("/api/agents/evaluate", response_model=AgentEvaluationResponse)
def agents_evaluate(req: AgentEvaluationRequest):
    """Run a full Supervisor-orchestrated evaluation.

    The Supervisor agent reads `request_text` / `token_context` /
    `agent_context` / `enterprise_context` / `workforce_context`, decides
    which specialist agent(s) to consult, runs the deterministic rule
    engine via each specialist, and returns a consolidated, prioritized
    report plus a full trace of every agent/tool call (`tool_calls`) for
    auditing.

    If `domain` is set (one of "token", "agent", "enterprise", "workforce"),
    this bypasses the Supervisor LLM entirely and evaluates the matching
    deterministic rule engine directly — no ANTHROPIC_API_KEY required.
    """
    if req.domain:
        return _run_deterministic_evaluation(req)

    supervisor = _make_supervisor_agent()
    if req.model:
        supervisor.model = req.model
        supervisor.token_agent.model = req.model
        supervisor.agent_tuning_agent.model = req.model
        supervisor.enterprise_agent.model = req.model
        supervisor.workforce_agent.model = req.model
    try:
        result = supervisor.handle_evaluation_request(req.model_dump())
    except Exception as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Agent evaluation failed ({type(exc).__name__}): {exc}. "
                   f"Is ANTHROPIC_API_KEY configured?",
        )
    return _agent_run_to_response(result)


@app.post("/api/agents/token/evaluate", response_model=AgentEvaluationResponse)
def agents_token_evaluate(req: AgentEvaluationRequest):
    """Run only the Token Optimization specialist agent (single LLM call,
    cheaper than /api/agents/evaluate when token cost is the only concern)."""
    agent = _make_token_agent()
    if req.model:
        agent.model = req.model
    message_parts = []
    if req.request_text:
        message_parts.append(f"Request: {req.request_text}")
    message_parts.append(f"Token usage context: {req.token_context}")
    return _run_agent_or_503(agent, "\n".join(message_parts))


@app.post("/api/agents/agent-tuning/evaluate", response_model=AgentEvaluationResponse)
def agents_agent_tuning_evaluate(req: AgentEvaluationRequest):
    """Run only the Agent Tuning specialist agent (single LLM call, cheaper
    than /api/agents/evaluate when agent architecture is the only concern)."""
    agent = _make_agent_tuning_agent()
    if req.model:
        agent.model = req.model
    message_parts = []
    if req.request_text:
        message_parts.append(f"Request: {req.request_text}")
    message_parts.append(f"Agent configuration context: {req.agent_context}")
    return _run_agent_or_503(agent, "\n".join(message_parts))


@app.post("/api/agents/enterprise-automation/evaluate", response_model=AgentEvaluationResponse)
def agents_enterprise_automation_evaluate(req: AgentEvaluationRequest):
    """Run only the Enterprise Automation specialist agent (single LLM call,
    cheaper than /api/agents/evaluate when automation/workflow rules are the
    only concern)."""
    agent = _make_enterprise_agent()
    if req.model:
        agent.model = req.model
    message_parts = []
    if req.request_text:
        message_parts.append(f"Request: {req.request_text}")
    message_parts.append(f"Enterprise automation context: {req.enterprise_context}")
    return _run_agent_or_503(agent, "\n".join(message_parts))


@app.post("/api/agents/workforce-skill/evaluate", response_model=AgentEvaluationResponse)
def agents_workforce_skill_evaluate(req: AgentEvaluationRequest):
    """Run only the Workforce Skill specialist agent (single LLM call,
    cheaper than /api/agents/evaluate when team/role readiness is the only
    concern)."""
    agent = _make_workforce_agent()
    if req.model:
        agent.model = req.model
    message_parts = []
    if req.request_text:
        message_parts.append(f"Request: {req.request_text}")
    message_parts.append(f"Workforce skill context: {req.workforce_context}")
    return _run_agent_or_503(agent, "\n".join(message_parts))


# ══════════════════════════════════════════════════════════════════════════════
#  UNIVERSAL RULE FORMAT (URF) ROUTES
# ══════════════════════════════════════════════════════════════════════════════
#
# These routes expose the portable, declarative `universal_rules.json`
# catalog (359 rules) and its evaluator (`rules_engine.core.urf_evaluator`)
# per docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md §7. This is a *second*
# evaluation surface alongside the routes above — the Python-lambda engine
# (RulesEngine / RuleSetRegistry) remains the source of truth.

def _split_csv(value: Optional[str]) -> Optional[list[str]]:
    if value is None:
        return None
    return [v.strip() for v in value.split(",") if v.strip()]


@app.get("/api/urf/catalog", response_model=list[UniversalRule])
def urf_catalog(
    rule_type: Optional[str] = None,
    provider: Optional[str] = None,
    severity: Optional[str] = None,
    category: Optional[str] = None,
    tags: Optional[str] = None,
    enabled: Optional[bool] = None,
):
    """Return the Universal Rule Format (URF) catalog (359 rules).

    - **rule_type**: ``token`` or ``agent``.
    - **provider**: e.g. ``anthropic``, ``openai`` (universal rules are
      included for any concrete provider).
    - **severity** / **category** / **tags**: comma-separated lists.
    - **enabled**: omit to include both enabled and disabled rules.
    """
    return _URF_CATALOG.filter(
        rule_type=rule_type,
        provider=provider,
        enabled=enabled,
        severity=_split_csv(severity),
        category=_split_csv(category),
        tags=_split_csv(tags),
    )


@app.get("/api/urf/catalog/{universal_rule_id}", response_model=UniversalRule)
def urf_catalog_rule(universal_rule_id: str):
    """Return a single URF rule by its `universal_rule_id` (e.g. `URF-0001`)."""
    rule = _URF_CATALOG.get(universal_rule_id)
    if rule is None:
        raise HTTPException(status_code=404, detail=f"URF rule '{universal_rule_id}' not found")
    return rule


@app.post("/api/urf/evaluate", response_model=URFEvaluateResponse)
def urf_evaluate(req: URFEvaluateRequest):
    """Evaluate a facts dict (or token/agent context) against the URF catalog.

    Implements steps 2-5 of the 6-step execution pattern (filter, evaluate
    conditions, THEN actions, ELSE actions). Provide exactly one of
    `facts`, `token_context`, or `agent_context`.
    """
    provided = [x for x in (req.facts, req.token_context, req.agent_context) if x is not None]
    if len(provided) != 1:
        raise HTTPException(
            status_code=400,
            detail="Provide exactly one of 'facts', 'token_context', 'agent_context'",
        )

    if req.facts is not None:
        facts = req.facts
    elif req.token_context is not None:
        facts = token_facts(_build_token_context(req.token_context))
    else:
        facts = agent_facts(_build_agent_context(req.agent_context))

    result = urf_evaluate_rules(
        _URF_CATALOG, facts,
        provider=req.provider, rule_type=req.rule_type, enabled=req.enabled,
        severity=req.severity, category=req.category, tags=req.tags,
    )
    return URFEvaluateResponse(**result.to_dict())


# ══════════════════════════════════════════════════════════════════════════════
#  SERVE FRONTEND
# ══════════════════════════════════════════════════════════════════════════════
static_dir = BASE_DIR / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", include_in_schema=False)
@app.get("/{path:path}", include_in_schema=False)
def serve_spa(path: str = ""):
    index = static_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "RulesEngine API v2.0 — visit /docs for Swagger UI"}
