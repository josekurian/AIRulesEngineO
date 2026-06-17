"""Specialist/supervisor orchestration for rule report workflows."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from rules_engine.ai.schemas import AgentFinding, AgentReport, AgentReportSummary, ToolCallTrace
from rules_engine.catalogs.urf import URFCatalog, evaluate


DOMAIN_LABELS = {
    "token": "Token Optimization",
    "agent": "Agent Tuning",
    "enterprise-automation": "Enterprise Automation",
    "workforce-skill": "Workforce Skill",
    "openai-tuning": "OpenAI Codex Tuning",
    "security-tuning": "AI Security GRC Tuning",
}


@dataclass(frozen=True)
class SpecialistResult:
    """Normalized result from one specialist pass."""

    domain: str
    report: AgentReport


class RuleSpecialistAgent:
    """Deterministic specialist compatible with OpenAI Agents-style handoffs."""

    def __init__(self, domain: str, *, catalog: URFCatalog | None = None) -> None:
        if domain not in DOMAIN_LABELS:
            raise ValueError(f"Unsupported specialist domain: {domain}")
        self.domain = domain
        self.name = f"{domain}_specialist"
        self.catalog = catalog or URFCatalog.load()

    def run(self, facts: dict[str, Any], *, provider: str | None = None, max_findings: int = 10) -> AgentReport:
        result = evaluate(self.catalog, facts, provider=provider, rule_type=self.domain)
        findings = [
            AgentFinding(
                rule_id=finding.universal_rule_id,
                title=finding.name,
                severity=finding.severity,
                category=finding.category,
                rationale=finding.description,
                recommendation=_recommendation_from_effects(finding.effects),
                source="deterministic",
            )
            for finding in sorted(result.findings, key=lambda item: item.priority)[:max_findings]
        ]
        label = DOMAIN_LABELS[self.domain]
        risk = _risk_from_findings(findings)
        return AgentReport(
            summary=AgentReportSummary(
                headline=f"{label}: {len(findings)} finding(s)",
                overall_risk=risk,
                total_findings=len(findings),
            ),
            findings=findings,
            next_steps=[finding.recommendation for finding in findings[:3] if finding.recommendation],
            tool_calls=[
                ToolCallTrace(
                    tool="evaluate_urf_catalog",
                    input={"rule_type": self.domain, "provider": provider, "facts": facts},
                    output=result.as_dict(),
                )
            ],
        )


class RuleSupervisorAgent:
    """Routes a request to domain specialists and synthesizes one report."""

    def __init__(self, *, catalog: URFCatalog | None = None) -> None:
        self.catalog = catalog or URFCatalog.load()
        self.specialists = {
            domain: RuleSpecialistAgent(domain, catalog=self.catalog) for domain in DOMAIN_LABELS
        }

    def run(
        self,
        *,
        facts: dict[str, Any],
        provider: str | None = None,
        domains: list[str] | None = None,
        max_findings: int = 10,
    ) -> AgentReport:
        selected_domains = domains or list(DOMAIN_LABELS)
        specialist_results = [
            SpecialistResult(
                domain=domain,
                report=self.specialists[domain].run(
                    facts, provider=provider, max_findings=max_findings
                ),
            )
            for domain in selected_domains
            if domain in self.specialists
        ]
        findings = [
            finding
            for result in specialist_results
            for finding in result.report.findings
        ][:max_findings]
        tool_calls = [
            call
            for result in specialist_results
            for call in result.report.tool_calls
        ]
        return AgentReport(
            summary=AgentReportSummary(
                headline=f"Supervisor synthesis: {len(findings)} finding(s) across {len(specialist_results)} domain(s)",
                overall_risk=_risk_from_findings(findings),
                total_findings=len(findings),
            ),
            findings=findings,
            next_steps=[finding.recommendation for finding in findings[:3] if finding.recommendation],
            tool_calls=tool_calls,
        )


def _risk_from_findings(findings: list[AgentFinding]) -> str:
    severities = {finding.severity for finding in findings}
    if "critical" in severities:
        return "critical"
    if "warning" in severities:
        return "high"
    if findings:
        return "medium"
    return "low"


def _recommendation_from_effects(effects: list[dict[str, Any]]) -> str:
    for effect in effects:
        remediation = effect.get("remediation")
        if isinstance(remediation, dict) and remediation.get("recommendation"):
            return str(remediation["recommendation"])
        action = effect.get("action")
        if action:
            return str(action)
    return "Review the rule remediation guidance."
