import json
from copy import deepcopy
from types import SimpleNamespace

from rules_engine.ai import WeeklyRuleMaintenanceAgent
from rules_engine.catalogs.urf import URFCatalog


class FakeAdapter:
    def __init__(self, review):
        self.review = review
        self.calls = []

    def run(self, **kwargs):
        self.calls.append(kwargs)
        return SimpleNamespace(output_text=json.dumps(self.review))


def _catalog_copy(tmp_path):
    catalog = URFCatalog.load().catalog.model_dump(mode="json")
    path = tmp_path / "universal_rules.json"
    path.write_text(json.dumps(catalog))
    return path, catalog


def _review_with_rule():
    return {
        "summary": {
            "headline": "New enterprise AI controls recommended",
            "overall_status": "updates-recommended",
            "catalog_rule_count": 639,
            "proposed_rule_count": 1,
        },
        "coverage_gaps": ["Add approval guardrails for high-impact autonomous actions."],
        "recommended_actions": ["Append the proposed high-impact automation approval rule."],
        "references": ["internal-policy-review"],
        "proposed_rules": [
            {
                "source_catalog": "AIRulesEngineO Weekly Maintenance Agent",
                "source_rule_id": "WEEKLY-SEC-001",
                "name": "High-impact autonomous action without approval",
                "rule_type": "enterprise-automation",
                "provider": "universal",
                "enabled": True,
                "priority": 95,
                "severity": "critical",
                "category": "approval-control",
                "description": "High-impact autonomous actions require human approval.",
                "condition": {
                    "all": [
                        {"fact": "high_impact_action", "operator": "is_true", "value": True},
                        {
                            "fact": "human_approval_recorded",
                            "operator": "is_false_or_missing",
                            "value": True,
                        },
                    ]
                },
                "then_actions": [
                    {
                        "type": "emit_finding",
                        "severity": "critical",
                        "message": "High-impact autonomous action lacks approval.",
                    },
                    {"type": "recommend_remediation", "action": "require_human_approval"},
                ],
                "else_actions": [{"type": "continue", "message": "Approval control satisfied."}],
                "remediation": [
                    {
                        "recommendation": "Require a recorded human approval before execution.",
                        "estimated_savings": "",
                        "implementation_hint": "Gate the action on an approval workflow.",
                        "documentation_url": "",
                    }
                ],
                "telemetry": {
                    "emit_finding": True,
                    "log_decision": True,
                    "track_cost": False,
                    "track_latency": False,
                    "audit_required": True,
                },
                "tags": ["security", "approval", "enterprise-ai"],
                "governance": {
                    "approval_required": True,
                    "audit_required": True,
                    "compliance_domain": ["enterprise-ai-governance"],
                },
                "runtime": {
                    "evaluation_mode": "deterministic",
                    "compatible_engines": ["airulesengineo"],
                },
            }
        ],
    }


def test_weekly_agent_writes_reports_without_applying_catalog_updates(tmp_path):
    catalog_path, original = _catalog_copy(tmp_path)
    agent = WeeklyRuleMaintenanceAgent(adapter=FakeAdapter(_review_with_rule()))

    result = agent.run(catalog_path=catalog_path, output_dir=tmp_path / "reports")

    assert result.updated_catalog_path is None
    assert result.report_json_path.exists()
    assert result.report_markdown_path.exists()
    assert json.loads(catalog_path.read_text()) == original
    assert result.review.summary.overall_status == "updates-recommended"


def test_weekly_agent_applies_validated_catalog_updates_when_requested(tmp_path):
    catalog_path, original = _catalog_copy(tmp_path)
    review = _review_with_rule()
    review["summary"] = deepcopy(review["summary"])
    review["summary"]["catalog_rule_count"] = original["rule_count"]
    agent = WeeklyRuleMaintenanceAgent(adapter=FakeAdapter(review))

    result = agent.run(catalog_path=catalog_path, output_dir=tmp_path / "reports", apply_updates=True)
    updated = json.loads(catalog_path.read_text())

    assert result.updated_catalog_path == catalog_path
    assert updated["rule_count"] == original["rule_count"] + 1
    expected_rule_id = f"URF-{original['rule_count'] + 1:04d}"
    assert updated["rules"][-1]["universal_rule_id"] == expected_rule_id
    assert updated["rules"][-1]["source_rule_id"] == "WEEKLY-SEC-001"
    assert URFCatalog.load(catalog_path).get(expected_rule_id) is not None


def test_weekly_agent_prompt_includes_openai_tuning_scope(tmp_path):
    catalog_path, _original = _catalog_copy(tmp_path)
    agent = WeeklyRuleMaintenanceAgent(adapter=FakeAdapter(_review_with_rule()))

    agent.run(catalog_path=catalog_path, output_dir=tmp_path / "reports")

    call = agent.adapter.calls[0]
    prompt = json.loads(call["input_text"])
    assert "openai-tuning" in call["instructions"]
    assert "security-tuning" in call["instructions"]
    assert "openai-model-routing" in prompt["focus_areas"]
    assert "external-agent-trust" in prompt["focus_areas"]
    assert "token efficiency" in prompt["proposed_rule_requirements"]["scope"]
