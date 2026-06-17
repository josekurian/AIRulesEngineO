import json
import zipfile

from fastapi.testclient import TestClient

from rules_engine.ai import RuleSupervisorAgent
from rules_engine.api.app import create_app, get_audit_store, get_governance_store
from rules_engine.catalogs.urf import (
    URFCatalog,
    import_catalog_source,
    scan_unsupported_operators,
    validate_catalog_source,
)
from rules_engine.data_packs import DataPack, DataPackRegistry
from rules_engine.governance import InMemoryAuditStore, InMemoryGovernanceStore, SQLiteAuditStore
from rules_engine.rulesets import (
    AgentTuningRuleSetRegistry,
    EnterpriseAutomationRuleSetRegistry,
    TokenRuleSetRegistry,
    WorkforceSkillRuleSetRegistry,
)


def _one_rule_catalog_payload():
    rule = URFCatalog.load().rules[0].model_dump(mode="json")
    return {"version": "test", "generated_from": "unit-test", "rule_count": 1, "rules": [rule]}


def _make_client():
    app = create_app()
    audit_store = InMemoryAuditStore()
    governance_store = InMemoryGovernanceStore()
    app.dependency_overrides[get_audit_store] = lambda: audit_store
    app.dependency_overrides[get_governance_store] = lambda: governance_store
    return TestClient(app), audit_store, governance_store


def test_domain_rulesets_are_registered_as_root_packages():
    assert len(TokenRuleSetRegistry.all()) == 9
    assert len(AgentTuningRuleSetRegistry.all()) == 10
    assert len(EnterpriseAutomationRuleSetRegistry.all()) == 1
    assert len(WorkforceSkillRuleSetRegistry.all()) == 1


def test_markdown_catalog_import_and_operator_scan(tmp_path):
    path = tmp_path / "catalog.md"
    path.write_text("Catalog\n```json\n" + json.dumps(_one_rule_catalog_payload()) + "\n```")

    catalog = import_catalog_source(path)
    report = validate_catalog_source(path)

    assert catalog.rule_count == 1
    assert report.valid is True
    assert report.rule_count == 1


def test_docx_catalog_import(tmp_path):
    payload = json.dumps(_one_rule_catalog_payload())
    document_xml = (
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        f"<w:body><w:p><w:r><w:t>{payload}</w:t></w:r></w:p></w:body></w:document>"
    )
    path = tmp_path / "catalog.docx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", document_xml)

    assert import_catalog_source(path).rule_count == 1


def test_unsupported_operator_scanner_flags_lifecycle_source():
    payload = _one_rule_catalog_payload()
    payload["rules"][0]["condition"]["all"][0]["operator"] = "regex_match"

    findings = scan_unsupported_operators(payload)

    assert any(finding.operator == "regex_match" and not finding.supported for finding in findings)


def test_sqlite_audit_store_is_durable_and_idempotent(tmp_path):
    from rules_engine.governance import AuditRunRecord

    path = tmp_path / "audit.sqlite"
    first_store = SQLiteAuditStore(path)
    record = first_store.append(
        AuditRunRecord(kind="catalog_operation", status="succeeded", idempotency_key="same")
    )
    duplicate = first_store.append(
        AuditRunRecord(kind="catalog_operation", status="succeeded", idempotency_key="same")
    )

    second_store = SQLiteAuditStore(path)

    assert duplicate.run_id == record.run_id
    assert second_store.get(record.run_id) is not None
    assert second_store.get_by_idempotency_key("catalog_operation", "same").run_id == record.run_id


def test_overrides_approvals_and_workbench_routes():
    client, _audit_store, _governance_store = _make_client()

    override_response = client.post(
        "/overrides",
        json={"rule_id": "TOK-U-001", "reason": "maintenance", "requested_by": "ops"},
    )
    approval_response = client.post(
        "/approvals",
        json={"action_type": "disable_rule", "requested_by": "ops", "payload": {"rule_id": "TOK-U-001"}},
    )
    approval_id = approval_response.json()["approval"]["approval_id"]
    decision_response = client.post(
        f"/approvals/{approval_id}/decision",
        json={"status": "approved", "decided_by": "lead", "reason": "approved window"},
    )
    workbench_response = client.get("/workbench")

    assert override_response.status_code == 200
    assert client.get("/overrides").json()["overrides"][0]["rule_id"] == "TOK-U-001"
    assert decision_response.json()["approval"]["status"] == "approved"
    assert "AIRulesEngineO Workbench" in workbench_response.text
    assert "Governance Rule Console" in workbench_response.text
    assert 'aria-label="Primary navigation"' in workbench_response.text
    assert 'href="/docs"' in workbench_response.text
    assert 'id="scenario-list"' in workbench_response.text
    assert 'id="manual-facts"' in workbench_response.text
    assert 'id="catalog-list"' in workbench_response.text
    assert 'id="testing"' in workbench_response.text
    assert 'id="test-catalog"' in workbench_response.text
    assert 'id="self-tests"' in workbench_response.text
    assert 'id="run-self-test"' in workbench_response.text
    assert 'id="rule-modal"' in workbench_response.text
    assert "data-rule-details" in workbench_response.text
    assert 'id="explainer-list"' in workbench_response.text
    assert "Rule Testing is the main guided test area" in workbench_response.text
    assert 'href="/docs" target="_blank" rel="noopener noreferrer"' in workbench_response.text
    assert 'data-view="token-docs"' in workbench_response.text
    assert 'id="enterprise-docs"' in workbench_response.text
    assert "Enterprise rules are especially important" in workbench_response.text
    assert 'id="workforce-docs"' in workbench_response.text
    assert "Workforce rules explain AI skill readiness" in workbench_response.text
    assert "/agents/{domain}/evaluate" in workbench_response.text
    assert "/api/test/rules/all" in workbench_response.text


def test_catalog_import_validate_api(tmp_path):
    path = tmp_path / "catalog.json"
    path.write_text(json.dumps(_one_rule_catalog_payload()))
    client, _audit_store, _governance_store = _make_client()

    response = client.post("/catalogs/import/validate", json={"path": str(path)})

    assert response.status_code == 200
    assert response.json()["report"]["valid"] is True


def test_supervisor_orchestration_uses_specialists():
    report = RuleSupervisorAgent().run(
        facts={"max_tokens_set": False},
        provider="openai",
        domains=["token"],
    )

    assert report.summary.total_findings >= 1
    assert report.findings[0].source == "deterministic"
    assert report.tool_calls[0].tool == "evaluate_urf_catalog"


def test_data_pack_registry_validates_catalog(tmp_path):
    path = tmp_path / "catalog.md"
    path.write_text("```json\n" + json.dumps(_one_rule_catalog_payload()) + "\n```")
    registry = DataPackRegistry()

    pack = registry.register(
        DataPack(pack_id="sample", name="Sample", version="1.0", catalog_path=path)
    )

    assert registry.get("sample") == pack
    assert pack.validate()["valid"] is True
