from rules_engine import RulesEngine
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.security_tuning import (
    SecurityTuningContext,
    SecurityTuningRuleSet,
    SecurityTuningRuleSetRegistry,
)
from rules_engine.catalogs.urf import URFCatalog, evaluate


def setup_function():
    RuleSetRegistry.clear()


def test_security_tuning_registry_registers_ruleset():
    ruleset = SecurityTuningRuleSetRegistry.get()

    assert isinstance(ruleset, SecurityTuningRuleSet)
    assert ruleset.ruleset_id == "security-tuning"
    assert len(ruleset.rules) == 40
    assert "security-tuning" in SecurityTuningRuleSetRegistry.catalog()


def test_compliant_security_context_has_no_violations():
    report = SecurityTuningRuleSet().evaluate(SecurityTuningContext())

    assert report.violation_count == 0
    assert report.passed_count == 40


def test_risky_security_context_surfaces_expected_findings():
    ctx = SecurityTuningContext(
        prompt_injection_screening_enabled=False,
        untrusted_content_isolated=False,
        sensitive_data_redaction_enabled=False,
        output_validation_enabled=False,
        tool_registry_enabled=False,
        external_agent_identity_verified=False,
        high_impact_action=True,
        human_approval_recorded=False,
        ai_risk_assessment_completed=False,
        compliance_framework_mapped=False,
        ai_supply_chain_review_completed=False,
        ai_incident_response_plan=False,
        continuous_monitoring_enabled=False,
        eu_ai_high_risk_use_case=True,
        eu_ai_risk_classification_documented=False,
        human_oversight_assigned=False,
        regulatory_change_monitoring=False,
    )

    result = SecurityTuningRuleSet().evaluate(ctx)
    violated_ids = {violation.rule_id for violation in result.violations}

    assert "SEC-TUNE-001" in violated_ids
    assert "SEC-TUNE-009" in violated_ids
    assert "SEC-TUNE-012" in violated_ids
    assert "SEC-TUNE-031" in violated_ids
    assert result.violation_count >= 12


def test_rules_engine_can_evaluate_security_tuning_domain():
    engine = RulesEngine().register_ruleset(SecurityTuningRuleSetRegistry.get())

    report = engine.evaluate(SecurityTuningContext())

    assert report.total_violations == 0
    assert report.results[0].ruleset_id == "security-tuning"


def test_urf_catalog_exposes_security_tuning_rules():
    catalog = URFCatalog.load()
    result = evaluate(
        catalog,
        {
            "prompt_injection_screening_missing": True,
            "external_agent_identity_unverified": True,
            "eu_ai_risk_classification_missing": True,
        },
        provider="universal",
        rule_type="security-tuning",
    )

    assert result.total_count == 40
    assert result.violation_count == 3
    assert {finding.source_rule_id for finding in result.findings} >= {
        "SEC-TUNE-001",
        "SEC-TUNE-009",
        "SEC-TUNE-031",
    }
