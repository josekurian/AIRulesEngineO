"""SecurityTuningRuleSet - AI automation security and GRC rules."""
from __future__ import annotations

from typing import Callable

from rules_engine.core.registry import RuleSetRegistry
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.rulesets.security_tuning.context import SecurityTuningContext
from rules_engine.rulesets.security_tuning.data import SECURITY_TUNING_RULES

_SEVERITY_MAP = {
    "critical": Severity.CRITICAL,
    "warning": Severity.WARNING,
    "optimization": Severity.OPTIMIZATION,
    "info": Severity.INFO,
}


def _condition_map() -> dict[str, Callable[[SecurityTuningContext], bool]]:
    return {
        "prompt_injection_screening_missing": lambda ctx: not ctx.prompt_injection_screening_enabled,
        "untrusted_content_not_isolated": lambda ctx: not ctx.untrusted_content_isolated,
        "sensitive_data_redaction_missing": lambda ctx: not ctx.sensitive_data_redaction_enabled,
        "system_prompt_leakage_controls_missing": lambda ctx: not ctx.system_prompt_leakage_controls,
        "output_validation_missing": lambda ctx: not ctx.output_validation_enabled,
        "tool_registry_missing": lambda ctx: not ctx.tool_registry_enabled,
        "side_effect_approval_missing": lambda ctx: not ctx.side_effect_approval_required,
        "tool_permission_allowlists_missing": lambda ctx: not ctx.tool_permission_allowlists,
        "external_agent_identity_unverified": lambda ctx: not ctx.external_agent_identity_verified,
        "tenant_boundary_missing": lambda ctx: not ctx.tenant_boundary_enforced,
        "intent_routing_missing": lambda ctx: not ctx.intent_routing_enabled,
        "high_impact_approval_missing": lambda ctx: ctx.high_impact_action and not ctx.human_approval_recorded,
        "rollback_plan_missing": lambda ctx: ctx.high_impact_action and not ctx.rollback_plan_present,
        "evidence_hashing_missing": lambda ctx: not ctx.evidence_hashing_enabled,
        "retention_class_missing": lambda ctx: not ctx.retention_class_assigned,
        "audit_trail_missing": lambda ctx: not ctx.audit_trail_enabled,
        "risk_assessment_missing": lambda ctx: not ctx.ai_risk_assessment_completed,
        "control_mapping_missing": lambda ctx: not ctx.controls_mapped_to_risks,
        "compliance_framework_mapping_missing": lambda ctx: not ctx.compliance_framework_mapped,
        "policy_as_code_missing": lambda ctx: not ctx.policy_as_code_enabled,
        "production_change_approval_missing": lambda ctx: ctx.production_environment and not ctx.production_change_approved,
        "model_security_review_missing": lambda ctx: not ctx.model_security_review_completed,
        "privacy_review_missing": lambda ctx: not ctx.privacy_review_completed,
        "legal_review_missing": lambda ctx: not ctx.legal_review_completed,
        "training_data_provenance_missing": lambda ctx: not ctx.training_data_provenance_tracked,
        "ai_supply_chain_review_missing": lambda ctx: not ctx.ai_supply_chain_review_completed,
        "ai_red_team_missing": lambda ctx: not ctx.ai_red_team_completed,
        "adversarial_testing_missing": lambda ctx: not ctx.adversarial_testing_completed,
        "ai_incident_response_missing": lambda ctx: not ctx.ai_incident_response_plan,
        "continuous_monitoring_missing": lambda ctx: not ctx.continuous_monitoring_enabled,
        "eu_ai_risk_classification_missing": lambda ctx: (
            ctx.eu_ai_high_risk_use_case and not ctx.eu_ai_risk_classification_documented
        ),
        "human_oversight_missing": lambda ctx: ctx.eu_ai_high_risk_use_case and not ctx.human_oversight_assigned,
        "nist_csf_govern_missing": lambda ctx: not ctx.nist_csf_govern_profiled,
        "iso42001_aims_missing": lambda ctx: not ctx.iso42001_aims_controls,
        "soc2_ai_controls_missing": lambda ctx: not ctx.soc2_ai_controls_mapped,
        "third_party_ai_risk_missing": lambda ctx: not ctx.third_party_ai_risk_reviewed,
        "connector_secret_scanning_missing": lambda ctx: not ctx.connector_secret_scanning_enabled,
        "vector_store_access_controls_missing": lambda ctx: not ctx.vector_store_access_controls,
        "model_dos_cost_limits_missing": lambda ctx: not ctx.model_dos_cost_limits,
        "regulatory_change_monitoring_missing": lambda ctx: not ctx.regulatory_change_monitoring,
    }


@RuleSetRegistry.register
class SecurityTuningRuleSet(BaseRuleSet):
    """Advanced AI automation security, compliance, and GRC tuning rules."""

    ruleset_id = "security-tuning"
    ruleset_name = "AI Automation Security and GRC Tuning"
    provider = "universal"
    metadata = {
        "version": "1.0",
        "source_catalog": "AISecurityEngine console + NIST, OWASP, ISO, EU AI Act, CSA, MITRE guidance",
        "rule_count": len(SECURITY_TUNING_RULES),
    }

    def _build_rules(self) -> list[Rule]:
        predicates = _condition_map()
        rules: list[Rule] = []
        for entry in SECURITY_TUNING_RULES:
            rules.append(
                Rule(
                    entry["id"],
                    entry["name"],
                    entry["description"],
                    _SEVERITY_MAP[entry["severity"]],
                    entry["category"],
                    predicates[entry["condition_key"]],
                    RuleAction(
                        entry["recommendation"],
                        "",
                        entry["implementation_hint"],
                        entry["documentation_url"],
                    ),
                    list(entry["tags"]),
                )
            )
        return rules
