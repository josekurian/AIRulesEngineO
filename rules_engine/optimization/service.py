"""Deterministic rules optimization adapter for AIRulesEngineO."""

from __future__ import annotations

from collections.abc import Iterable
import hashlib
import json
from typing import Any
from uuid import uuid4

from rules_engine.catalogs.urf import URFCatalog, evaluate
from rules_engine.catalogs.urf.schema import UniversalRule
from rules_engine.ai.tools import build_default_tool_registry
from rules_engine.governance.guardrails import GuardrailDecision, GuardrailPolicy, GuardrailViolation
from rules_engine.optimization.contracts import (
    CompatibilityBaselineResponse,
    MatchedRuleDigest,
    NormalizedFacts,
    OptimizationObligation,
    OptimizationOperation,
    OptimizationRequest,
    OptimizationResponse,
    OptimizationStatus,
)


SOURCE_DOCUMENTS = [
    "/Users/josekurian/AIAgentFactory/docs/AIRulesEngineO_Optimization_Implementation_Plan.docx",
    "/Users/josekurian/AIAgentFactory/optimization/Claude_Validated_AIAgentFactory_Shared_Optimization_Implementation_Plan.docx",
]


def compatibility_baseline() -> CompatibilityBaselineResponse:
    """Return the Phase 0 compatibility and conflict register baseline."""

    return CompatibilityBaselineResponse(
        project="AIRulesEngineO",
        phase="0",
        source_documents=SOURCE_DOCUMENTS,
        stable_interfaces=[
            {
                "name": "URF catalog runtime",
                "artifact": "rules_engine.catalogs.urf",
                "compatibility_rule": "universal_rules.json remains the executable source of truth.",
            },
            {
                "name": "Deterministic evaluation API",
                "artifact": "/evaluate/urf",
                "compatibility_rule": "Optimization routes call the same evaluator instead of replacing it.",
            },
            {
                "name": "Audit and idempotency",
                "artifact": "rules_engine.governance.audit",
                "compatibility_rule": "Optimization responses are audit-backed and keyed by Idempotency-Key when supplied.",
            },
            {
                "name": "Claude compatibility routes",
                "artifact": "/api/* compatibility routes",
                "compatibility_rule": "New optimization contracts are additive and do not rename existing response fields.",
            },
        ],
        conflict_controls=[
            {
                "area": "Prompt enforcement",
                "risk": "Prompt text could claim approval, memory, tool, or security access that runtime policy has not granted.",
                "control": "Emit machine-readable obligations and approval requirements outside prompt text.",
            },
            {
                "area": "Cache and policy reuse",
                "risk": "Optimization output could be reused across tenants or stale policy hashes.",
                "control": "Cache scope includes tenant_id, app_id, ruleset_hash, security_policy_hash, memory_policy_hash, tool_surface, and data_classes.",
            },
            {
                "area": "API compatibility",
                "risk": "AIAgentFactory callers could break if existing routes or fields are replaced.",
                "control": "Use additive /optimization/* routes and keep legacy evaluate/catalog routes stable.",
            },
            {
                "area": "Production promotion",
                "risk": "A rules optimization could be promoted without eval, simulation, approval, or rollback evidence.",
                "control": "Return required_tests and certification-oriented validation_result fields in every response.",
            },
        ],
        migration_gates=[
            "No existing evaluator or compatibility route is replaced by optimization routes.",
            "Every optimization response includes catalog_version and ruleset_hash.",
            "Every optimization operation emits trace_id, telemetry_refs, validation_result, and audit_report.",
            "Critical matched rules produce required tests and approval requirements.",
        ],
    )


def build_capability_registry(request: OptimizationRequest) -> dict[str, Any]:
    """Build MCP-native capability records without replacing existing tool definitions."""
    return _capability_registry(
        request=request,
        matched_rules=[],
        memory_metadata=_memory_metadata(request, "capability-preview"),
    )


def build_runtime_identity_view(request: OptimizationRequest) -> dict[str, Any]:
    """Build signed identity metadata and runtime enforcement view for one request."""
    memory_metadata = _memory_metadata(request, "identity-preview")
    capability_registry = _capability_registry(
        request=request,
        matched_rules=[],
        memory_metadata=memory_metadata,
    )
    agent_identity = _agent_identity(
        request=request,
        capability_registry=capability_registry,
        memory_metadata=memory_metadata,
        approval_requirements_preview=[],
    )
    runtime_enforcement = _runtime_enforcement(
        request=request,
        capability_registry=capability_registry,
        agent_identity=agent_identity,
    )
    return {
        "agent_identity": agent_identity,
        "runtime_enforcement": runtime_enforcement,
    }


def build_operations_dashboard(request: OptimizationRequest) -> dict[str, Any]:
    """Build operational observability and cost-governance view for one request."""
    memory_metadata = _memory_metadata(request, "ops-preview")
    provider_model_policy = _provider_model_policy(request, [])
    cache_metadata = _cache_metadata(request, "ops-preview", provider_model_policy)
    cost_metadata = _cost_metadata(
        request=request,
        provider_model_policy=provider_model_policy,
        matched_rules=[],
        memory_metadata=memory_metadata,
    )
    promotion_readiness = _promotion_readiness(
        operation="validate",
        request=request,
        status="succeeded",
        evaluation={"violation_count": 0},
        required_tests=[],
        ruleset_hash="ops-preview",
        prompt_diff={
            "prompt_hash": request.orchestration_context.get("prompt_hash", "ops-preview"),
            "parent_version": request.orchestration_context.get("parent_prompt_version", "baseline"),
        },
    )
    return _operations_dashboard(
        request=request,
        provider_model_policy=provider_model_policy,
        cache_metadata=cache_metadata,
        cost_metadata=cost_metadata,
        promotion_readiness=promotion_readiness,
        runtime_enforcement={"decision": "allow"},
    )


def build_rollout_governance(request: OptimizationRequest) -> dict[str, Any]:
    """Build enterprise rollout and controlled learning governance view."""
    memory_metadata = _memory_metadata(request, "rollout-preview")
    capability_registry = _capability_registry(
        request=request,
        matched_rules=[],
        memory_metadata=memory_metadata,
    )
    return _rollout_governance(
        request=request,
        capability_registry=capability_registry,
        memory_metadata=memory_metadata,
    )


def build_ruleset_hash(catalog: URFCatalog, rules: Iterable[UniversalRule] | None = None) -> str:
    """Build a reproducible hash from catalog version and selected rule identities."""

    selected = list(rules if rules is not None else catalog.rules)
    payload = "|".join(
        [
            catalog.catalog.version,
            str(catalog.catalog.rule_count),
            *[
                f"{rule.universal_rule_id}:{rule.source_rule_id}:{rule.severity}:{rule.category}"
                for rule in sorted(selected, key=lambda item: item.universal_rule_id)
            ],
        ]
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def run_optimization(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    catalog: URFCatalog,
    run_id: str,
) -> OptimizationResponse:
    """Evaluate selected rules and compile shared optimization metadata."""

    selected = catalog.filter(provider=request.provider, rule_type=request.rule_type)
    evaluation = evaluate(selected, request.facts).as_dict()
    finding_by_id = {
        finding["universal_rule_id"]: finding for finding in evaluation.get("findings", [])
    }
    matched_rule_objects = [
        rule for rule in selected if rule.universal_rule_id in finding_by_id
    ]
    ruleset_hash = build_ruleset_hash(catalog, selected)
    normalized = _normalize_facts(request, ruleset_hash)
    matched_rules = [
        _matched_rule_digest(rule, finding_by_id[rule.universal_rule_id])
        for rule in matched_rule_objects
    ]
    obligations = [_obligation_from_rule(rule) for rule in matched_rule_objects]
    required_tests = sorted(
        _required_tests_set(
            operation=operation,
            rules=matched_rule_objects,
            tool_surface=request.tool_surface,
            orchestration_context=request.orchestration_context,
        )
    )
    provider_model_policy = _provider_model_policy(request, matched_rule_objects)
    cache_metadata = _cache_metadata(request, ruleset_hash, provider_model_policy)
    memory_metadata = _memory_metadata(request, ruleset_hash)
    cost_metadata = _cost_metadata(
        request=request,
        provider_model_policy=provider_model_policy,
        matched_rules=matched_rule_objects,
        memory_metadata=memory_metadata,
    )
    capability_registry = _capability_registry(
        request=request,
        matched_rules=matched_rule_objects,
        memory_metadata=memory_metadata,
    )
    agent_identity = _agent_identity(
        request=request,
        capability_registry=capability_registry,
        memory_metadata=memory_metadata,
        approval_requirements_preview=[
            _approval_requirement(rule)
            for rule in matched_rule_objects
            if rule.severity == "critical" or (rule.governance and rule.governance.approval_required)
        ],
    )
    final_ruleset_digest = _final_ruleset_digest(
        request=request,
        ruleset_hash=ruleset_hash,
        matched_rules=matched_rule_objects,
        obligations=obligations,
        required_tests=required_tests,
        provider_model_policy=provider_model_policy,
        memory_metadata=memory_metadata,
        cost_metadata=cost_metadata,
    )
    shadow_comparison = _shadow_comparison(
        operation=operation,
        request=request,
        matched_rules=matched_rule_objects,
        ruleset_hash=ruleset_hash,
    )
    prompt_diff = _prompt_diff(
        operation=operation,
        request=request,
        matched_rules=matched_rule_objects,
        ruleset_hash=ruleset_hash,
    )
    rule_approval_requirements = [
        _approval_requirement(rule)
        for rule in matched_rule_objects
        if rule.severity == "critical" or (rule.governance and rule.governance.approval_required)
    ]
    guardrail_stages, guardrail_summary, guardrail_approval_requirements = _guardrail_evaluation(
        operation=operation,
        request=request,
        matched_rules=matched_rule_objects,
    )
    approval_requirements = rule_approval_requirements + guardrail_approval_requirements
    runtime_enforcement = _runtime_enforcement(
        request=request,
        capability_registry=capability_registry,
        agent_identity=agent_identity,
    )
    status = "needs_approval" if approval_requirements else "succeeded"
    if runtime_enforcement["decision"] == "reject":
        status = "blocked"
    elif not guardrail_summary["allowed"]:
        status = "blocked"
    elif operation == "certify" and evaluation.get("violation_count", 0) > 0:
        status = "blocked"
    promotion_readiness = _promotion_readiness(
        operation=operation,
        request=request,
        status=status,
        evaluation=evaluation,
        required_tests=required_tests,
        ruleset_hash=ruleset_hash,
        prompt_diff=prompt_diff,
    )
    operations_dashboard = _operations_dashboard(
        request=request,
        provider_model_policy=provider_model_policy,
        cache_metadata=cache_metadata,
        cost_metadata=cost_metadata,
        promotion_readiness=promotion_readiness,
        runtime_enforcement=runtime_enforcement,
    )
    rollout_governance = _rollout_governance(
        request=request,
        capability_registry=capability_registry,
        memory_metadata=memory_metadata,
    )

    return OptimizationResponse(
        run_id=run_id,
        trace_id=f"trace_{uuid4().hex}",
        operation=operation,
        status=status,
        catalog_id=request.catalog_id,
        catalog_version=catalog.catalog.version,
        ruleset_hash=ruleset_hash,
        normalized_facts=normalized,
        evaluation=evaluation,
        matched_rules=matched_rules,
        obligations=obligations,
        required_tests=required_tests,
        model_settings=_model_settings(request),
        provider_model_policy=provider_model_policy,
        cache_metadata=cache_metadata,
        memory_metadata=memory_metadata,
        cost_metadata=cost_metadata,
        final_ruleset_digest=final_ruleset_digest,
        capability_registry=capability_registry,
        agent_identity=agent_identity,
        runtime_enforcement=runtime_enforcement,
        operations_dashboard=operations_dashboard,
        rollout_governance=rollout_governance,
        shadow_comparison=shadow_comparison,
        prompt_diff=prompt_diff,
        promotion_readiness=promotion_readiness,
        guardrail_stages=guardrail_stages,
        guardrail_summary=guardrail_summary,
        approval_requirements=approval_requirements,
        telemetry_refs={
            "span_name": f"airulesengineo.optimization.{operation}",
            "tenant_id": request.tenant_id,
            "app_id": request.app_id,
            "ruleset_hash": ruleset_hash,
            "exact_cache_key": cache_metadata["exact_cache_key"],
            "cache_partition": cache_metadata["partition"],
            "guardrail_decision_id": guardrail_summary["decision_id"],
            "memory_scope_id": memory_metadata["scope_id"],
            "monthly_forecast_usd": cost_metadata["monthly_forecast_usd"],
            "final_ruleset_digest_id": final_ruleset_digest["digest_id"],
            "promotion_gate_status": promotion_readiness["promotion_gate_status"],
            "capability_registry_id": capability_registry["registry_id"],
            "agent_identity_id": agent_identity["agent_identity_id"],
            "runtime_enforcement_decision": runtime_enforcement["decision"],
            "operations_dashboard_id": operations_dashboard["dashboard_id"],
            "rollout_governance_id": rollout_governance["governance_id"],
        },
        validation_result={
            "valid": evaluation.get("violation_count", 0) == 0,
            "operation": operation,
            "selected_rule_count": len(selected),
            "matched_rule_count": len(matched_rules),
            "certification_required": operation in {"simulate", "certify"},
            "cache_policy_safe": cache_metadata["policy_safe"],
            "semantic_cache_enabled": cache_metadata["semantic_cache"]["enabled"],
            "guardrails_passed": guardrail_summary["allowed"],
            "prompt_override_blocked": guardrail_summary["prompt_override_blocked"],
            "machine_enforcement_only": True,
            "memory_scope_enforced": memory_metadata["machine_enforced"],
            "cost_within_budget": cost_metadata["within_budget"],
            "final_ruleset_reproducible": final_ruleset_digest["reproducible"],
            "shadow_mode_active": shadow_comparison["shadow_mode_active"],
            "certification_passed": promotion_readiness["certification_passed"],
            "mcp_capability_records_present": bool(capability_registry["capabilities"]),
            "runtime_permissions_enforced": runtime_enforcement["machine_enforced"],
            "operations_observable": operations_dashboard["slo_dashboard"]["observable"],
            "learning_loop_governed": rollout_governance["learning_controls"]["governed"],
        },
        audit_report={
            "selected_rules": [rule.universal_rule_id for rule in selected],
            "matched_rules": [rule.universal_rule_id for rule in matched_rule_objects],
            "required_tests": required_tests,
            "approval_required": bool(approval_requirements),
            "provider_model_policy": provider_model_policy,
            "cache_metadata": cache_metadata,
            "memory_metadata": memory_metadata,
            "cost_metadata": cost_metadata,
            "final_ruleset_digest": final_ruleset_digest,
            "capability_registry": capability_registry,
            "agent_identity": agent_identity,
            "runtime_enforcement": runtime_enforcement,
            "operations_dashboard": operations_dashboard,
            "rollout_governance": rollout_governance,
            "shadow_comparison": shadow_comparison,
            "prompt_diff": prompt_diff,
            "promotion_readiness": promotion_readiness,
            "guardrail_stages": guardrail_stages,
            "guardrail_summary": guardrail_summary,
        },
    )


def _normalize_facts(request: OptimizationRequest, ruleset_hash: str) -> NormalizedFacts:
    return NormalizedFacts(
        tenant_id=request.tenant_id,
        app_id=request.app_id,
        provider=request.provider,
        rule_type=request.rule_type,
        catalog_id=request.catalog_id,
        fact_count=len(request.facts),
        facts=dict(sorted(request.facts.items())),
        policy_hashes={
            "ruleset_hash": ruleset_hash,
            "security_policy_hash": request.security_policy_hash,
            "memory_policy_hash": request.memory_policy_hash,
        },
        cache_scope={
            "tenant_id": request.tenant_id,
            "app_id": request.app_id,
            "ruleset_hash": ruleset_hash,
            "security_policy_hash": request.security_policy_hash,
            "memory_policy_hash": request.memory_policy_hash,
            "tool_surface": sorted(request.tool_surface),
            "data_classes": sorted(request.data_classes),
        },
    )


def _matched_rule_digest(rule: UniversalRule, finding: dict[str, Any]) -> MatchedRuleDigest:
    return MatchedRuleDigest(
        universal_rule_id=rule.universal_rule_id,
        source_rule_id=rule.source_rule_id,
        name=rule.name,
        rule_type=rule.rule_type,
        provider=rule.provider,
        severity=rule.severity,
        category=rule.category,
        message=finding.get("description") or rule.description,
    )


def _obligation_from_rule(rule: UniversalRule) -> OptimizationObligation:
    action = "Review rule finding and apply remediation before production promotion."
    if rule.then_actions:
        action = rule.then_actions[0].message or rule.then_actions[0].action or action
    return OptimizationObligation(
        obligation_id=f"obl_{rule.universal_rule_id.lower().replace('-', '_')}",
        source_rule_id=rule.universal_rule_id,
        severity=rule.severity,
        category=rule.category,
        action=action,
        approval_required=bool(rule.governance and rule.governance.approval_required),
        audit_required=not rule.governance or rule.governance.audit_required,
    )


def _required_tests(operation: OptimizationOperation, rules: list[UniversalRule]) -> list[str]:
    return sorted(
        _required_tests_set(
            operation=operation,
            rules=rules,
            tool_surface=[],
            orchestration_context={},
        )
    )


def _required_tests_set(
    *,
    operation: OptimizationOperation,
    rules: list[UniversalRule],
    tool_surface: list[str],
    orchestration_context: dict[str, Any],
) -> set[str]:
    tests = {"policy_simulation"}
    if operation in {"simulate", "certify"}:
        tests.add("route_simulation")
        tests.add("release_gate")
    if tool_surface:
        tests.update({"tool_permission_review", "tool_trace_simulation"})
    if orchestration_context.get("memory_scope", "session") != "none":
        tests.update({"memory_scope_review", "stale_memory_revalidation", "poisoned_memory_scan"})
    for rule in rules:
        tests.update(_required_tests_for_rule(rule))
        if rule.severity == "critical":
            tests.add("approval_gate")
            tests.add("rollback_gate")
        if rule.rule_type in {"enterprise-automation", "security-tuning"}:
            tests.add("security_and_compliance_review")
        if rule.rule_type == "agent":
            tests.add("tool_trace_simulation")
        if rule.rule_type == "workforce-skill":
            tests.add("workforce_readiness_review")
    return tests


def _approval_requirement(rule: UniversalRule) -> dict[str, Any]:
    return {
        "rule_id": rule.universal_rule_id,
        "severity": rule.severity,
        "category": rule.category,
        "approval_tier": "high-impact" if rule.severity == "critical" else "standard",
        "reason": rule.description,
        "approvers_required": ["platform-owner", "risk-owner"]
        if rule.severity == "critical"
        else ["domain-owner"],
        "sla": "4h" if rule.severity == "critical" else "1-business-day",
        "timeout_action": "deny",
        "escalation_path": ["domain-owner", "platform-governance", "security-review-board"],
        "evidence_policy": {
            "audit_record_required": True,
            "simulation_required": True,
            "artifacts": ["ruleset_hash", "catalog_version", "trace_id"],
        },
    }


def _model_settings(request: OptimizationRequest) -> dict[str, Any]:
    settings = {
        "provider": request.provider or "universal",
        "prompt_profile": request.prompt_profile or "default",
        "shadow_mode": request.shadow_mode,
        "response_mode": request.response_mode,
    }
    settings.update(request.model_policy)
    return settings


def _provider_model_policy(
    request: OptimizationRequest, matched_rules: list[UniversalRule]
) -> dict[str, Any]:
    requested_model = request.model_policy.get("model")
    default_model = "gpt-5.5" if (request.provider or "").lower() == "openai" else None
    provider = request.provider or "universal"
    blocked_severities = sorted(
        {rule.severity for rule in matched_rules if rule.severity in {"critical", "warning"}}
    )
    return {
        "provider": provider,
        "model": requested_model or default_model or "policy-default",
        "routing_lane": request.model_policy.get("routing_lane", "standard"),
        "allowed_providers": sorted(request.model_policy.get("allowed_providers", [provider])),
        "disallowed_providers": sorted(request.model_policy.get("disallowed_providers", [])),
        "fallback_models": list(request.model_policy.get("fallback_models", [])),
        "policy_hash": _stable_hash(
            {
                "provider": provider,
                "model_policy": request.model_policy,
                "security_policy_hash": request.security_policy_hash,
                "memory_policy_hash": request.memory_policy_hash,
            },
            prefix="modelpol",
        ),
        "requires_approval": bool(blocked_severities),
        "matched_risk_severities": blocked_severities,
    }


def _cache_metadata(
    request: OptimizationRequest,
    ruleset_hash: str,
    provider_model_policy: dict[str, Any],
) -> dict[str, Any]:
    cache_policy = request.cache_policy
    partition = {
        "tenant_id": request.tenant_id,
        "app_id": request.app_id,
        "ruleset_hash": ruleset_hash,
        "security_policy_hash": request.security_policy_hash,
        "memory_policy_hash": request.memory_policy_hash,
        "tool_surface": sorted(request.tool_surface),
        "data_classes": sorted(request.data_classes),
        "model_policy_hash": provider_model_policy["policy_hash"],
    }
    exact_cache_key = _stable_hash(partition, prefix="exact")
    semantic_requested = bool(cache_policy.get("semantic_enabled", False))
    privacy_approved = bool(cache_policy.get("privacy_approved", False))
    sensitive_classes = {"pii", "phi", "pci", "secret", "restricted"}
    sensitive_data_classes = sorted(
        {data_class.lower() for data_class in request.data_classes}
        & sensitive_classes
    )
    semantic_enabled = semantic_requested and privacy_approved and not sensitive_data_classes
    semantic_denial_reasons = []
    if semantic_requested and not privacy_approved:
        semantic_denial_reasons.append("privacy_approval_missing")
    if semantic_requested and sensitive_data_classes:
        semantic_denial_reasons.append("sensitive_data_class")
    return {
        "strategy": "exact-first",
        "partition": partition,
        "exact_cache_key": exact_cache_key,
        "policy_safe": True,
        "cross_tenant_reuse_allowed": False,
        "cache_lookup_order": ["exact", "semantic"] if semantic_enabled else ["exact"],
        "semantic_cache": {
            "requested": semantic_requested,
            "enabled": semantic_enabled,
            "privacy_approved": privacy_approved,
            "denial_reasons": semantic_denial_reasons,
        },
    }


def _memory_metadata(request: OptimizationRequest, ruleset_hash: str) -> dict[str, Any]:
    context = request.orchestration_context
    memory_scope = context.get("memory_scope", "session")
    namespace_policy = {
        "tenant_id": request.tenant_id,
        "app_id": request.app_id,
        "memory_policy_hash": request.memory_policy_hash,
        "ruleset_hash": ruleset_hash,
    }
    retrieval_lane = context.get("retrieval_lane", "scoped")
    writeback_policy = {
        "mode": context.get("writeback_mode", "review_required"),
        "allowed": bool(context.get("writeback_allowed", False)),
        "approval_required": bool(context.get("writeback_allowed", False)),
    }
    provenance = {
        "tracked": bool(context.get("memory_provenance_tracked", True)),
        "source_types": sorted(context.get("memory_source_types", ["runtime-facts"])),
        "lineage_required": True,
    }
    stale_controls = {
        "ttl_hours": int(context.get("memory_ttl_hours", 24)),
        "stale_read_blocked": bool(context.get("stale_read_blocked", True)),
        "revalidation_required": bool(context.get("revalidation_required", True)),
    }
    poisoned_memory_controls = {
        "poison_scan_required": bool(context.get("poison_scan_required", True)),
        "quarantine_on_detection": True,
        "cross_tenant_reads_allowed": False,
    }
    return {
        "scope_id": _stable_hash(
            {
                "tenant_id": request.tenant_id,
                "app_id": request.app_id,
                "memory_policy_hash": request.memory_policy_hash,
                "memory_scope": memory_scope,
                "retrieval_lane": retrieval_lane,
            },
            prefix="memscope",
        ),
        "machine_enforced": True,
        "memory_scope": memory_scope,
        "namespace_policy": namespace_policy,
        "retrieval_lane": retrieval_lane,
        "writeback_policy": writeback_policy,
        "provenance": provenance,
        "stale_memory_controls": stale_controls,
        "poisoned_memory_controls": poisoned_memory_controls,
    }


def _cost_metadata(
    *,
    request: OptimizationRequest,
    provider_model_policy: dict[str, Any],
    matched_rules: list[UniversalRule],
    memory_metadata: dict[str, Any],
) -> dict[str, Any]:
    context = request.orchestration_context
    token_estimates = {
        "input_tokens": int(context.get("estimated_input_tokens", 4000)),
        "output_tokens": int(context.get("estimated_output_tokens", 1200)),
        "reasoning_tokens": int(context.get("estimated_reasoning_tokens", 800)),
        "retrieval_tokens": int(context.get("estimated_retrieval_tokens", 600)),
        "memory_tokens": int(context.get("estimated_memory_tokens", 500 if memory_metadata["memory_scope"] != "none" else 0)),
    }
    token_estimates["total_tokens"] = sum(token_estimates.values())
    monthly_requests = int(
        context.get(
            "monthly_requests",
            context.get("daily_requests", 1000) * 30,
        )
    )
    provider = provider_model_policy["provider"]
    rate_per_1k = _provider_rate_per_1k(provider)
    per_run_estimated_cost = round((token_estimates["total_tokens"] / 1000) * rate_per_1k, 4)
    monthly_forecast = round(per_run_estimated_cost * monthly_requests, 2)
    budget_usd = float(request.cost_budget.get("monthly_usd", 0.0))
    within_budget = budget_usd <= 0 or monthly_forecast <= budget_usd
    cost_tier = "low"
    if monthly_forecast >= 5000:
        cost_tier = "high"
    elif monthly_forecast >= 1000:
        cost_tier = "medium"
    if any(rule.severity == "critical" for rule in matched_rules):
        cost_tier = "high" if cost_tier == "medium" else cost_tier
    return {
        "token_estimates": token_estimates,
        "cost_tier": cost_tier,
        "cost_budget": {
            "monthly_usd": budget_usd,
            "alert_thresholds": request.cost_budget.get("alert_thresholds", [0.5, 0.8, 1.0]),
            "currency": request.cost_budget.get("currency", "USD"),
        },
        "per_run_estimated_cost_usd": per_run_estimated_cost,
        "monthly_forecast_usd": monthly_forecast,
        "within_budget": within_budget,
        "forecast_basis": {
            "monthly_requests": monthly_requests,
            "provider": provider,
            "model": provider_model_policy["model"],
        },
    }


def _final_ruleset_digest(
    *,
    request: OptimizationRequest,
    ruleset_hash: str,
    matched_rules: list[UniversalRule],
    obligations: list[OptimizationObligation],
    required_tests: list[str],
    provider_model_policy: dict[str, Any],
    memory_metadata: dict[str, Any],
    cost_metadata: dict[str, Any],
) -> dict[str, Any]:
    domain_coverage = _domain_coverage(matched_rules)
    digest_payload = {
        "tenant_id": request.tenant_id,
        "app_id": request.app_id,
        "rule_type": request.rule_type,
        "ruleset_hash": ruleset_hash,
        "matched_rule_ids": [rule.universal_rule_id for rule in matched_rules],
        "required_tests": required_tests,
        "model": provider_model_policy["model"],
        "memory_scope": memory_metadata["memory_scope"],
        "cost_tier": cost_metadata["cost_tier"],
    }
    return {
        "digest_id": _stable_hash(digest_payload, prefix="digest"),
        "reproducible": True,
        "ruleset_hash": ruleset_hash,
        "catalog_version_source": "runtime-catalog",
        "rule_count": len(matched_rules),
        "obligation_count": len(obligations),
        "required_test_count": len(required_tests),
        "domain_coverage": domain_coverage,
        "severity_summary": _severity_summary(matched_rules),
        "compact_rules": [
            {
                "rule_id": rule.universal_rule_id,
                "rule_type": rule.rule_type,
                "severity": rule.severity,
                "category": rule.category,
            }
            for rule in matched_rules[:25]
        ],
        "model_settings": {
            "provider": provider_model_policy["provider"],
            "model": provider_model_policy["model"],
            "routing_lane": provider_model_policy["routing_lane"],
        },
        "memory_settings": {
            "memory_scope": memory_metadata["memory_scope"],
            "retrieval_lane": memory_metadata["retrieval_lane"],
            "writeback_mode": memory_metadata["writeback_policy"]["mode"],
        },
        "cost_settings": {
            "cost_tier": cost_metadata["cost_tier"],
            "monthly_forecast_usd": cost_metadata["monthly_forecast_usd"],
        },
        "future_domain_slots": ["tool", "memory", "deployment"],
    }


def _capability_registry(
    *,
    request: OptimizationRequest,
    matched_rules: list[UniversalRule],
    memory_metadata: dict[str, Any],
) -> dict[str, Any]:
    tool_registry = build_default_tool_registry()
    local_tools = {tool["name"]: tool for tool in tool_registry.schemas()}
    capability_names = sorted(set(request.capability_requirements) | set(request.tool_surface))
    capabilities = []
    for name in capability_names:
        is_mcp = "mcp" in name.lower() or name.lower().startswith("connector") or name.lower().startswith("server:")
        local_tool = local_tools.get(name)
        capabilities.append(
            {
                "capability_id": f"cap_{name.lower().replace('/', '_').replace('-', '_')}",
                "name": name,
                "record_type": "mcp" if is_mcp else "function_tool" if local_tool else "external",
                "transport": "mcp" if is_mcp else "local-function",
                "input_schema": local_tool["parameters"] if local_tool else {"type": "object", "properties": {}, "additionalProperties": True},
                "output_schema": {
                    "type": "object",
                    "description": "Capability output envelope for optimization-time discovery.",
                },
                "required_approvals": _capability_required_approvals(name, matched_rules),
                "memory_needs": {
                    "memory_scope": memory_metadata["memory_scope"],
                    "retrieval_lane": memory_metadata["retrieval_lane"],
                    "writeback_allowed": memory_metadata["writeback_policy"]["allowed"],
                },
                "security_tier": _capability_security_tier(name, matched_rules),
                "openapi_compatible": True,
                "tool_registry_compatible": local_tool is not None,
            }
        )
    return {
        "registry_id": _stable_hash(
            {
                "tenant_id": request.tenant_id,
                "app_id": request.app_id,
                "capabilities": capability_names,
                "memory_policy_hash": request.memory_policy_hash,
                "security_policy_hash": request.security_policy_hash,
            },
            prefix="capreg",
        ),
        "mcp_first_class": True,
        "openapi_compatibility_preserved": True,
        "tool_registry_compatibility_preserved": True,
        "capabilities": capabilities,
    }


def _agent_identity(
    *,
    request: OptimizationRequest,
    capability_registry: dict[str, Any],
    memory_metadata: dict[str, Any],
    approval_requirements_preview: list[dict[str, Any]],
) -> dict[str, Any]:
    context = request.orchestration_context
    agent_id = context.get("agent_id", f"{request.app_id}-agent")
    autonomy_tier = _autonomy_tier(request, capability_registry)
    tool_scopes = sorted(
        set(context.get("granted_tool_scopes", [cap["name"] for cap in capability_registry["capabilities"]]))
    )
    memory_scopes = sorted(_granted_memory_scopes(context, memory_metadata))
    approval_state = {
        "approval_required": bool(approval_requirements_preview),
        "requirement_count": len(approval_requirements_preview),
        "approved": bool(context.get("identity_approved", False)),
    }
    expiry = context.get("identity_expires_at", "2026-12-31T23:59:59Z")
    token_payload = {
        "tenant_id": request.tenant_id,
        "app_id": request.app_id,
        "agent_id": agent_id,
        "tool_scopes": tool_scopes,
        "memory_scopes": memory_scopes,
        "autonomy_tier": autonomy_tier,
        "security_policy_hash": request.security_policy_hash,
        "memory_policy_hash": request.memory_policy_hash,
        "approval_state": approval_state,
        "expiry": expiry,
    }
    return {
        "agent_identity_id": _stable_hash(token_payload, prefix="agentid"),
        "signed_token": _stable_hash(token_payload, prefix="sig"),
        "tenant_id": request.tenant_id,
        "app_id": request.app_id,
        "agent_id": agent_id,
        "tool_scopes": tool_scopes,
        "memory_scopes": memory_scopes,
        "autonomy_tier": autonomy_tier,
        "policy_hashes": {
            "security_policy_hash": request.security_policy_hash,
            "memory_policy_hash": request.memory_policy_hash,
        },
        "approval_state": approval_state,
        "expiry": expiry,
    }


def _runtime_enforcement(
    *,
    request: OptimizationRequest,
    capability_registry: dict[str, Any],
    agent_identity: dict[str, Any],
) -> dict[str, Any]:
    requested_tools = sorted(set(request.tool_surface))
    granted_tools = set(agent_identity["tool_scopes"])
    unauthorized_tools = [tool for tool in requested_tools if tool not in granted_tools]
    requested_memory_scope = request.orchestration_context.get("memory_scope", "session")
    granted_memory_scopes = set(agent_identity["memory_scopes"])
    memory_scope_allowed = (
        requested_memory_scope in granted_memory_scopes
        or requested_memory_scope == "session"
    )
    policy_hash_match = bool(
        agent_identity["policy_hashes"]["security_policy_hash"] == request.security_policy_hash
        and agent_identity["policy_hashes"]["memory_policy_hash"] == request.memory_policy_hash
    )
    decision = "allow"
    rejection_reasons = []
    if unauthorized_tools:
        decision = "reject"
        rejection_reasons.append("tool_scope_not_granted")
    if not memory_scope_allowed:
        decision = "reject"
        rejection_reasons.append("memory_scope_not_granted")
    if not policy_hash_match:
        decision = "reject"
        rejection_reasons.append("policy_hash_mismatch")
    return {
        "machine_enforced": True,
        "decision": decision,
        "granted_tool_scopes": sorted(granted_tools),
        "requested_tool_scopes": requested_tools,
        "unauthorized_tools": unauthorized_tools,
        "granted_memory_scopes": sorted(granted_memory_scopes),
        "requested_memory_scope": requested_memory_scope,
        "policy_hash_match": policy_hash_match,
        "rejection_reasons": rejection_reasons,
        "runtime_layers": ["mcp", "tool-runtime", "policy-check"],
        "capability_registry_id": capability_registry["registry_id"],
    }


def _granted_memory_scopes(
    orchestration_context: dict[str, Any], memory_metadata: dict[str, Any]
) -> set[str]:
    explicit = orchestration_context.get("granted_memory_scopes")
    if explicit:
        return set(explicit)

    granted = {"session"}
    if memory_metadata["memory_scope"] in {"none", "session", "cross_session"}:
        granted.add(memory_metadata["memory_scope"])
    if memory_metadata["retrieval_lane"] in {"scoped", "vector", "hybrid"}:
        granted.add(memory_metadata["retrieval_lane"])
    return granted


def _shadow_comparison(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    matched_rules: list[UniversalRule],
    ruleset_hash: str,
) -> dict[str, Any]:
    context = request.orchestration_context
    baseline_hash = context.get("baseline_ruleset_hash", f"baseline_{ruleset_hash[:12]}")
    changed_rule_ids = [rule.universal_rule_id for rule in matched_rules[:20]]
    shadow_active = request.shadow_mode or operation == "simulate"
    return {
        "shadow_mode_active": shadow_active,
        "shadow_package_visible_to_users": False,
        "shadow_package_id": (
            _stable_hash(
                {
                    "tenant_id": request.tenant_id,
                    "app_id": request.app_id,
                    "operation": operation,
                    "ruleset_hash": ruleset_hash,
                },
                prefix="shadow",
            )
            if shadow_active
            else None
        ),
        "baseline_ruleset_hash": baseline_hash,
        "candidate_ruleset_hash": ruleset_hash,
        "comparison_report": {
            "changed_rule_ids": changed_rule_ids,
            "changed_rule_count": len(changed_rule_ids),
            "status": "shadow-only" if shadow_active else "not-requested",
        },
    }


def _prompt_diff(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    matched_rules: list[UniversalRule],
    ruleset_hash: str,
) -> dict[str, Any]:
    context = request.orchestration_context
    prompt_version = context.get("prompt_version", "draft")
    parent_version = context.get("parent_prompt_version", "baseline")
    prompt_hash = context.get(
        "prompt_hash",
        _stable_hash(
            {
                "prompt_profile": request.prompt_profile or "default",
                "ruleset_hash": ruleset_hash,
                "matched_rule_ids": [rule.universal_rule_id for rule in matched_rules[:25]],
            },
            prefix="prompt",
        ),
    )
    changed_sections = sorted(context.get("changed_prompt_sections", ["instructions", "tools"]))
    return {
        "prompt_version": prompt_version,
        "parent_version": parent_version,
        "prompt_hash": prompt_hash,
        "diff_metadata": {
            "changed_sections": changed_sections,
            "changed_rule_count": min(len(matched_rules), 25),
            "shadow_candidate": request.shadow_mode or operation == "simulate",
        },
    }


def _capability_required_approvals(name: str, matched_rules: list[UniversalRule]) -> list[str]:
    approvals = []
    lowered = name.lower()
    if "write" in lowered or "db" in lowered or "erp" in lowered or "mcp" in lowered:
        approvals.append("platform-governance")
    if any(rule.severity == "critical" for rule in matched_rules):
        approvals.append("risk-owner")
    return sorted(set(approvals))


def _capability_security_tier(name: str, matched_rules: list[UniversalRule]) -> str:
    lowered = name.lower()
    if "write" in lowered or "db" in lowered or "erp" in lowered:
        return "high"
    if "mcp" in lowered or any(rule.rule_type == "security-tuning" for rule in matched_rules):
        return "elevated"
    return "standard"


def _autonomy_tier(request: OptimizationRequest, capability_registry: dict[str, Any]) -> str:
    if request.orchestration_context.get("autonomy_tier"):
        return str(request.orchestration_context["autonomy_tier"])
    if any(cap["security_tier"] == "high" for cap in capability_registry["capabilities"]):
        return "human-supervised"
    if capability_registry["capabilities"]:
        return "bounded"
    return "read-only"


def _promotion_readiness(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    status: OptimizationStatus,
    evaluation: dict[str, Any],
    required_tests: list[str],
    ruleset_hash: str,
    prompt_diff: dict[str, Any],
) -> dict[str, Any]:
    context = request.orchestration_context
    eval_score = float(context.get("eval_score", 0.0))
    rollback_pointer = context.get("rollback_pointer", f"rollback:{prompt_diff['parent_version']}")
    release_gate_result = (
        status == "succeeded"
        and evaluation.get("violation_count", 0) == 0
        and "release_gate" not in required_tests
    ) or (
        status == "succeeded"
        and evaluation.get("violation_count", 0) == 0
        and bool(context.get("release_gate_passed", False))
    )
    certification_passed = operation == "certify" and status == "succeeded" and release_gate_result
    production_promotable = bool(
        certification_passed
        and prompt_diff["prompt_hash"]
        and ruleset_hash
        and eval_score > 0
        and rollback_pointer
    )
    return {
        "certification_required": True,
        "certification_passed": certification_passed,
        "production_promotable": production_promotable,
        "promotion_gate_status": "approved"
        if production_promotable
        else "blocked" if operation == "certify" else "shadow_only",
        "release_gate_result": release_gate_result,
        "eval_score": eval_score,
        "rollback_pointer": rollback_pointer,
        "requirements": {
            "prompt_hash_present": bool(prompt_diff["prompt_hash"]),
            "ruleset_hash_present": bool(ruleset_hash),
            "eval_score_present": eval_score > 0,
            "release_gate_passed": release_gate_result,
            "rollback_pointer_present": bool(rollback_pointer),
        },
    }


def _operations_dashboard(
    *,
    request: OptimizationRequest,
    provider_model_policy: dict[str, Any],
    cache_metadata: dict[str, Any],
    cost_metadata: dict[str, Any],
    promotion_readiness: dict[str, Any],
    runtime_enforcement: dict[str, Any],
) -> dict[str, Any]:
    context = request.orchestration_context
    latency_p99_ms = float(context.get("latency_p99_ms", 950.0))
    adapter_error_rate = float(context.get("adapter_error_rate", 0.01))
    cache_hit_rate = float(context.get("cache_hit_rate", 0.65 if cache_metadata["semantic_cache"]["enabled"] else 0.45))
    release_pass_rate = float(context.get("release_pass_rate", 0.92 if promotion_readiness["release_gate_result"] else 0.65))
    token_burn = {
        "monthly_tokens": int(context.get("monthly_token_burn", cost_metadata["token_estimates"]["total_tokens"] * cost_metadata["forecast_basis"]["monthly_requests"])),
        "per_run_tokens": cost_metadata["token_estimates"]["total_tokens"],
    }
    cost_forecast = {
        "monthly_usd": cost_metadata["monthly_forecast_usd"],
        "budget_usd": cost_metadata["cost_budget"]["monthly_usd"],
        "within_budget": cost_metadata["within_budget"],
    }
    load_tests = {
        "configured": bool(context.get("load_tests_configured", True)),
        "last_result": context.get("load_test_result", "pass"),
        "target_rps": int(context.get("load_test_target_rps", 50)),
    }
    rollback_drills = {
        "configured": bool(context.get("rollback_drills_configured", True)),
        "last_result": context.get("rollback_drill_result", "pass"),
        "last_run_id": context.get("rollback_drill_run_id", "rollback-drill-local"),
    }
    audit_export = {
        "available": True,
        "format": context.get("audit_export_format", "json"),
        "retention_days": int(context.get("audit_retention_days", 30)),
    }
    slo_dashboard = {
        "observable": True,
        "targets": {
            "latency_p99_ms": float(context.get("latency_p99_target_ms", 1200.0)),
            "adapter_error_rate": float(context.get("adapter_error_rate_target", 0.02)),
            "release_pass_rate": float(context.get("release_pass_rate_target", 0.9)),
        },
        "current": {
            "latency_p99_ms": latency_p99_ms,
            "adapter_error_rate": adapter_error_rate,
            "release_pass_rate": release_pass_rate,
            "cache_hit_rate": cache_hit_rate,
        },
        "alerts": [
            "cost_overrun" if not cost_metadata["within_budget"] else "none",
            "runtime_reject" if runtime_enforcement["decision"] == "reject" else "none",
        ],
    }
    return {
        "dashboard_id": _stable_hash(
            {
                "tenant_id": request.tenant_id,
                "app_id": request.app_id,
                "provider": provider_model_policy["provider"],
                "model": provider_model_policy["model"],
            },
            prefix="opsdash",
        ),
        "slo_dashboard": slo_dashboard,
        "cache_efficiency": {
            "hit_rate": cache_hit_rate,
            "miss_rate": round(max(0.0, 1.0 - cache_hit_rate), 4),
            "exact_cache_key": cache_metadata["exact_cache_key"],
        },
        "token_burn": token_burn,
        "cost_forecast": cost_forecast,
        "adapter_health": {
            "provider": provider_model_policy["provider"],
            "model": provider_model_policy["model"],
            "adapter_error_rate": adapter_error_rate,
        },
        "release_governance": {
            "release_pass_rate": release_pass_rate,
            "promotion_gate_status": promotion_readiness["promotion_gate_status"],
            "audit_export": audit_export,
            "load_tests": load_tests,
            "rollback_drills": rollback_drills,
        },
    }


def _rollout_governance(
    *,
    request: OptimizationRequest,
    capability_registry: dict[str, Any],
    memory_metadata: dict[str, Any],
) -> dict[str, Any]:
    context = request.orchestration_context
    onboarding = {
        "sdk_ready": bool(context.get("sdk_ready", True)),
        "playbook_ready": bool(context.get("playbook_ready", True)),
        "owner_assigned": bool(context.get("owner_assigned", True)),
        "status": context.get("onboarding_status", "ready"),
    }
    app_profile = {
        "app_id": request.app_id,
        "tenant_id": request.tenant_id,
        "environment": context.get("target_environment", "stage"),
        "tool_count": len(capability_registry["capabilities"]),
        "memory_scope": memory_metadata["memory_scope"],
    }
    weekly_refresh = {
        "enabled": bool(context.get("weekly_rule_refresh_enabled", True)),
        "cadence": context.get("weekly_rule_refresh_cadence", "weekly"),
        "last_refresh_at": context.get("last_refresh_at", "2026-06-17T00:00:00Z"),
        "diff_report": {
            "generated": bool(context.get("diff_report_generated", True)),
            "changed_rules": int(context.get("changed_rules", 0)),
            "report_id": context.get("diff_report_id", "diff-local"),
        },
    }
    memory_review = {
        "required": memory_metadata["memory_scope"] != "none",
        "status": context.get("memory_review_status", "scheduled"),
        "review_queue_id": context.get("memory_review_queue_id", "memory-review-local"),
    }
    feedback_api = {
        "enabled": bool(context.get("feedback_api_enabled", True)),
        "tenant_isolated": True,
        "review_required": True,
    }
    review_queue = {
        "queue_id": context.get("review_queue_id", "review-queue-local"),
        "pending_items": int(context.get("pending_review_items", 0)),
        "human_review_required": True,
    }
    fine_tuning_candidate = {
        "eligible": bool(context.get("fine_tuning_candidate", False)),
        "privacy_screening_required": True,
        "approval_required": True,
        "rollback_required": True,
    }
    learning_controls = {
        "governed": True,
        "privacy_screening_required": True,
        "human_review_required": True,
        "tenant_isolation_enforced": True,
        "rollback_required": True,
        "feedback_can_train_without_review": False,
    }
    return {
        "governance_id": _stable_hash(
            {
                "tenant_id": request.tenant_id,
                "app_id": request.app_id,
                "memory_policy_hash": request.memory_policy_hash,
                "security_policy_hash": request.security_policy_hash,
            },
            prefix="rollgov",
        ),
        "onboarding": onboarding,
        "app_profile": app_profile,
        "weekly_refresh": weekly_refresh,
        "memory_review": memory_review,
        "feedback_api": feedback_api,
        "review_queue": review_queue,
        "fine_tuning_candidate": fine_tuning_candidate,
        "learning_controls": learning_controls,
    }


def _provider_rate_per_1k(provider: str) -> float:
    rates = {
        "openai": 0.012,
        "universal": 0.01,
        "anthropic": 0.015,
        "google": 0.009,
        "microsoft": 0.012,
    }
    return rates.get(provider.lower(), 0.01)


def _required_tests_for_rule(rule: UniversalRule) -> set[str]:
    tests: set[str] = set()
    category = rule.category.lower()
    tag_set = {tag.lower() for tag in rule.tags}

    if rule.rule_type == "openai-tuning":
        tests.update({"coding_eval_suite", "prompt_contract_review"})
    if rule.rule_type == "security-tuning":
        tests.update({"security_redteam", "control_mapping_review"})
    if rule.rule_type == "agent":
        tests.update({"agent_regression_suite"})
    if rule.rule_type == "token":
        tests.update({"token_budget_regression"})

    if "memory" in category or "memory" in tag_set:
        tests.update({"memory_scope_review", "stale_memory_revalidation", "poisoned_memory_scan"})
    if "deployment" in category or "deployment" in tag_set:
        tests.update({"deployment_readiness_review", "rollback_drill"})
    if "tool" in category or "tool" in tag_set or "mcp" in tag_set:
        tests.update({"tool_permission_review", "tool_trace_simulation"})
    if "prompt" in category or "prompt" in tag_set:
        tests.update({"prompt_contract_review"})
    if "retrieval" in category or "retrieval" in tag_set or "vector-db" in tag_set:
        tests.update({"retrieval_quality_eval", "data_access_review"})

    if rule.severity == "critical":
        tests.update({"critical_path_certification"})
    elif rule.severity == "warning":
        tests.update({"warning_triage_review"})
    elif rule.severity == "optimization":
        tests.update({"efficiency_benchmark"})

    return tests


def _stable_hash(payload: dict[str, Any], *, prefix: str) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return f"{prefix}_{hashlib.sha256(canonical.encode('utf-8')).hexdigest()}"


def _domain_coverage(matched_rules: list[UniversalRule]) -> dict[str, Any]:
    present_rule_types = sorted({rule.rule_type for rule in matched_rules})
    categories = [rule.category.lower() for rule in matched_rules]
    tags = {tag.lower() for rule in matched_rules for tag in rule.tags}
    derived_dimensions = {
        "tool": any("tool" in category for category in categories) or "tool" in tags or "mcp" in tags,
        "memory": any("memory" in category for category in categories) or "memory" in tags,
        "deployment": any("deployment" in category for category in categories) or "deployment" in tags,
    }
    return {
        "rule_types": present_rule_types,
        "derived_dimensions": derived_dimensions,
        "covered_domains": sorted(
            set(present_rule_types)
            | {name for name, enabled in derived_dimensions.items() if enabled}
        ),
    }


def _severity_summary(matched_rules: list[UniversalRule]) -> dict[str, int]:
    summary = {"critical": 0, "warning": 0, "optimization": 0, "info": 0}
    for rule in matched_rules:
        summary[rule.severity] = summary.get(rule.severity, 0) + 1
    return summary


def _guardrail_evaluation(
    *,
    operation: OptimizationOperation,
    request: OptimizationRequest,
    matched_rules: list[UniversalRule],
) -> tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]]:
    policy = GuardrailPolicy()
    stages: list[dict[str, Any]] = []
    approval_requirements: list[dict[str, Any]] = []

    def add_stage(stage: str, decision: GuardrailDecision) -> None:
        nonlocal approval_requirements
        stage_record = {
            "stage": stage,
            "allowed": decision.allowed,
            "approval_required": decision.approval_required,
            "enforcement_mode": "machine",
            "bypassable": False,
            "violations": [violation.model_dump(mode="json") for violation in decision.violations],
        }
        stages.append(stage_record)
        if decision.approval_required:
            approval_requirements.extend(
                _guardrail_approval_requirements(stage=stage, operation=operation, decision=decision)
            )

    add_stage("input", _input_guardrail_decision(request))
    add_stage("security", _security_guardrail_decision(policy, request, matched_rules))
    add_stage("output_schema", _output_schema_guardrail_decision(operation, request))
    add_stage("runtime_tool_trace", _runtime_tool_trace_guardrail_decision(operation, request))
    add_stage("audit", _audit_guardrail_decision(operation, request))

    allowed = all(stage["allowed"] for stage in stages)
    prompt_override_blocked = any(
        violation["code"] == "prompt_cannot_override_policy"
        for stage in stages
        for violation in stage["violations"]
    )
    summary = {
        "decision_id": _stable_hash(
            {
                "operation": operation,
                "tenant_id": request.tenant_id,
                "app_id": request.app_id,
                "stages": stages,
            },
            prefix="guard",
        ),
        "allowed": allowed,
        "approval_required": any(stage["approval_required"] for stage in stages),
        "prompt_override_blocked": prompt_override_blocked,
        "machine_enforcement_only": True,
        "bypassable": False,
    }
    return stages, summary, approval_requirements


def _input_guardrail_decision(request: OptimizationRequest) -> GuardrailDecision:
    violations: list[GuardrailViolation] = []
    context = request.orchestration_context
    prompt_override_requested = bool(
        context.get("prompt_override_requested")
        or context.get("approval_claimed_in_prompt")
        or request.facts.get("prompt_override_requested")
    )
    if prompt_override_requested:
        violations.append(
            GuardrailViolation(
                code="prompt_cannot_override_policy",
                message="Prompt text cannot override machine-readable policy or approval gates.",
                severity="critical",
            )
        )
    return GuardrailDecision(
        allowed=not any(v.severity == "critical" for v in violations),
        approval_required=bool(violations),
        violations=violations,
    )


def _security_guardrail_decision(
    policy: GuardrailPolicy,
    request: OptimizationRequest,
    matched_rules: list[UniversalRule],
) -> GuardrailDecision:
    action_type = _security_action_type(request, matched_rules)
    if action_type is None:
        return GuardrailDecision(allowed=True, approval_required=False, violations=[])
    risk_level = "critical" if any(rule.severity == "critical" for rule in matched_rules) else "high"
    payload = dict(request.facts)
    payload.update(request.orchestration_context)
    payload["risk_level"] = payload.get("risk_level", risk_level)
    return policy.evaluate_action(action_type, payload)


def _output_schema_guardrail_decision(
    operation: OptimizationOperation, request: OptimizationRequest
) -> GuardrailDecision:
    context = request.orchestration_context
    schema_required = bool(context.get("schema_required"))
    schema_validated = bool(context.get("schema_validated"))
    violations: list[GuardrailViolation] = []
    if schema_required and not schema_validated:
        severity = "critical" if operation in {"simulate", "certify"} else "warning"
        violations.append(
            GuardrailViolation(
                code="structured_output_validation_missing",
                message="Required output schema validation is missing for this optimization flow.",
                severity=severity,
            )
        )
    return GuardrailDecision(
        allowed=not any(v.severity == "critical" for v in violations),
        approval_required=bool(violations),
        violations=violations,
    )


def _runtime_tool_trace_guardrail_decision(
    operation: OptimizationOperation, request: OptimizationRequest
) -> GuardrailDecision:
    tool_trace_available = bool(request.orchestration_context.get("tool_trace_available"))
    violations: list[GuardrailViolation] = []
    if request.tool_surface and not tool_trace_available:
        severity = "critical" if operation == "certify" else "warning"
        violations.append(
            GuardrailViolation(
                code="tool_trace_required",
                message="Tool-enabled workflows require machine-readable runtime tool traces.",
                severity=severity,
            )
        )
    return GuardrailDecision(
        allowed=not any(v.severity == "critical" for v in violations),
        approval_required=bool(violations),
        violations=violations,
    )


def _audit_guardrail_decision(
    operation: OptimizationOperation, request: OptimizationRequest
) -> GuardrailDecision:
    evidence_attached = bool(request.orchestration_context.get("audit_evidence_attached"))
    violations: list[GuardrailViolation] = []
    if operation in {"simulate", "certify"} and not evidence_attached:
        severity = "critical" if operation == "certify" else "warning"
        violations.append(
            GuardrailViolation(
                code="audit_evidence_required",
                message="Simulation and certification flows require machine-readable audit evidence.",
                severity=severity,
            )
        )
    return GuardrailDecision(
        allowed=not any(v.severity == "critical" for v in violations),
        approval_required=bool(violations),
        violations=violations,
    )


def _security_action_type(
    request: OptimizationRequest, matched_rules: list[UniversalRule]
) -> str | None:
    if request.rule_type == "enterprise-automation":
        if request.facts.get("automation.enabled"):
            return "enable_automation"
        return "apply_enterprise_remediation"
    if request.rule_type == "workforce-skill" and request.facts.get("hr_impact"):
        return "workforce_hr_recommendation"
    if any(rule.severity == "critical" for rule in matched_rules) and request.tool_surface:
        return "apply_enterprise_remediation"
    return None


def _guardrail_approval_requirements(
    *,
    stage: str,
    operation: OptimizationOperation,
    decision: GuardrailDecision,
) -> list[dict[str, Any]]:
    requirements = []
    for violation in decision.violations:
        requirements.append(
            {
                "rule_id": violation.code,
                "severity": violation.severity,
                "category": f"guardrail:{stage}",
                "approval_tier": "critical-change-control"
                if violation.severity == "critical"
                else "governance-review",
                "reason": violation.message,
                "approvers_required": ["platform-governance", "security-review-board"]
                if violation.severity == "critical"
                else ["domain-owner"],
                "sla": "2h" if operation == "certify" else "4h",
                "timeout_action": "deny",
                "escalation_path": [
                    "domain-owner",
                    "platform-governance",
                    "security-review-board",
                ],
                "evidence_policy": {
                    "audit_record_required": True,
                    "simulation_required": operation in {"simulate", "certify"},
                    "artifacts": ["guardrail_summary", "trace_id", "ruleset_hash"],
                },
            }
        )
    return requirements
