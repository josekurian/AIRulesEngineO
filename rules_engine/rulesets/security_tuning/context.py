"""Evaluation context for AI automation security and GRC tuning rules."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class SecurityTuningContext:
    """Runtime and governance facts for advanced AI security compliance checks."""

    # Prompt, output, and data protection
    prompt_injection_screening_enabled: bool = True
    untrusted_content_isolated: bool = True
    sensitive_data_redaction_enabled: bool = True
    system_prompt_leakage_controls: bool = True
    output_validation_enabled: bool = True

    # Agent, tenant, and tool trust
    tool_registry_enabled: bool = True
    side_effect_approval_required: bool = True
    tool_permission_allowlists: bool = True
    external_agent_identity_verified: bool = True
    tenant_boundary_enforced: bool = True
    intent_routing_enabled: bool = True
    high_impact_action: bool = False
    human_approval_recorded: bool = True
    rollback_plan_present: bool = True

    # Evidence, audit, and policy operations
    evidence_hashing_enabled: bool = True
    retention_class_assigned: bool = True
    audit_trail_enabled: bool = True
    ai_risk_assessment_completed: bool = True
    controls_mapped_to_risks: bool = True
    compliance_framework_mapped: bool = True
    policy_as_code_enabled: bool = True
    production_environment: bool = False
    production_change_approved: bool = True

    # Model, data, and supply-chain assurance
    model_security_review_completed: bool = True
    privacy_review_completed: bool = True
    legal_review_completed: bool = True
    training_data_provenance_tracked: bool = True
    ai_supply_chain_review_completed: bool = True
    ai_red_team_completed: bool = True
    adversarial_testing_completed: bool = True
    ai_incident_response_plan: bool = True
    continuous_monitoring_enabled: bool = True

    # Regulatory and assurance posture
    eu_ai_high_risk_use_case: bool = False
    eu_ai_risk_classification_documented: bool = True
    human_oversight_assigned: bool = True
    nist_csf_govern_profiled: bool = True
    iso42001_aims_controls: bool = True
    soc2_ai_controls_mapped: bool = True
    third_party_ai_risk_reviewed: bool = True
    connector_secret_scanning_enabled: bool = True
    vector_store_access_controls: bool = True
    model_dos_cost_limits: bool = True
    regulatory_change_monitoring: bool = True

    metadata: dict[str, Any] = field(default_factory=dict)

    def __str__(self) -> str:
        return (
            "SecurityTuningContext("
            f"production_environment={self.production_environment!r}, "
            f"high_impact_action={self.high_impact_action!r}, "
            f"eu_ai_high_risk_use_case={self.eu_ai_high_risk_use_case!r})"
        )
