"""Continuous rule monitoring, research, and improvement proposals."""
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from rules_engine.catalogs.urf.catalog import URFCatalog
from rules_engine.catalogs.urf.schema import UniversalRule
from rules_engine.governance import InMemoryAuditStore


HealthStatus = Literal["healthy", "needs_review", "stale", "broken"]
ProposalStatus = Literal["proposed", "approved", "rejected"]

_OPENAI_LATEST_MODEL_URL = "https://developers.openai.com/api/docs/guides/latest-model"

_TOKEN_PROVIDER_EVIDENCE_URLS = {
    "anthropic": "https://docs.anthropic.com/en/docs/about-claude/models/overview",
    "cohere": "https://docs.cohere.com/docs/models",
    "google": "https://ai.google.dev/gemini-api/docs/models",
    "microsoft": "https://learn.microsoft.com/azure/ai-services/openai/concepts/models",
    "mistral": "https://docs.mistral.ai/getting-started/models/models_overview/",
    "openai": _OPENAI_LATEST_MODEL_URL,
    "universal": _OPENAI_LATEST_MODEL_URL,
}

_DOMAIN_EVIDENCE_URLS = {
    "agent": "https://developers.openai.com/api/docs/guides/agents",
    "enterprise-automation": "https://www.nist.gov/cyberframework",
    "openai-tuning": _OPENAI_LATEST_MODEL_URL,
    "security-tuning": "https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence",
    "token": _OPENAI_LATEST_MODEL_URL,
    "workforce-skill": "https://www.nist.gov/itl/ai-risk-management-framework",
}


class RuleHealthRecord(BaseModel):
    """Continuous health status for one executable rule."""

    model_config = ConfigDict(extra="forbid")

    universal_rule_id: str
    source_rule_id: str
    name: str
    rule_type: str
    provider: str
    severity: str
    category: str
    status: HealthStatus
    score: int = Field(ge=0, le=100)
    reasons: list[str] = Field(default_factory=list)
    recommended_action: str
    last_reviewed_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    source_url: str = ""
    evaluation_count: int = 0
    violation_count: int = 0
    override_count: int = 0


class ResearchUpdate(BaseModel):
    """A monitored external guidance source and its current relevance."""

    model_config = ConfigDict(extra="forbid")

    update_id: str = Field(default_factory=lambda: f"research_{uuid4().hex}")
    title: str
    source_url: str
    source_type: str
    domains: list[str]
    summary: str
    recommendation: str
    checked_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    confidence: Literal["high", "medium", "low"] = "high"


class RuleImprovementProposal(BaseModel):
    """A reviewable rule improvement proposal."""

    model_config = ConfigDict(extra="forbid")

    proposal_id: str = Field(default_factory=lambda: f"proposal_{uuid4().hex}")
    universal_rule_id: str
    source_rule_id: str
    rule_type: str
    status: ProposalStatus = "proposed"
    priority: Literal["critical", "high", "medium", "low"]
    title: str
    rationale: str
    proposed_change: str
    evidence_urls: list[str] = Field(default_factory=list)
    expected_impact: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    decided_at: datetime | None = None
    decided_by: str | None = None
    decision_reason: str | None = None


class RuleMonitorRun(BaseModel):
    """One continuous monitoring run result."""

    model_config = ConfigDict(extra="forbid")

    run_id: str = Field(default_factory=lambda: f"rules_monitor_{uuid4().hex}")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    catalog_rule_count: int
    healthy_count: int
    needs_review_count: int
    stale_count: int
    broken_count: int
    proposal_count: int
    research_update_count: int
    summary: str


class InMemoryRuleMonitorStore:
    """Process-local store for rule monitor health, research, and proposals."""

    def __init__(self) -> None:
        self._health: list[RuleHealthRecord] = []
        self._research_updates: list[ResearchUpdate] = []
        self._proposals: list[RuleImprovementProposal] = []
        self._runs: list[RuleMonitorRun] = []

    def replace_snapshot(
        self,
        *,
        health: list[RuleHealthRecord],
        research_updates: list[ResearchUpdate],
        proposals: list[RuleImprovementProposal],
        run: RuleMonitorRun,
    ) -> RuleMonitorRun:
        self._health = health
        self._research_updates = research_updates
        self._proposals = proposals
        self._runs.append(run)
        return run

    def list_health(
        self,
        *,
        status: str | None = None,
        rule_type: str | None = None,
        limit: int = 200,
    ) -> list[RuleHealthRecord]:
        records = [
            record
            for record in self._health
            if (status is None or record.status == status)
            and (rule_type is None or record.rule_type == rule_type)
        ]
        return records[:limit]

    def list_research_updates(self, *, limit: int = 100) -> list[ResearchUpdate]:
        return self._research_updates[:limit]

    def list_proposals(self, *, status: str | None = None, limit: int = 100) -> list[RuleImprovementProposal]:
        proposals = [
            proposal for proposal in self._proposals if status is None or proposal.status == status
        ]
        return proposals[:limit]

    def list_runs(self, *, limit: int = 20) -> list[RuleMonitorRun]:
        return list(reversed(self._runs[-limit:]))

    def decide_proposal(
        self,
        proposal_id: str,
        *,
        status: ProposalStatus,
        decided_by: str,
        reason: str,
    ) -> RuleImprovementProposal | None:
        for idx, proposal in enumerate(self._proposals):
            if proposal.proposal_id == proposal_id:
                updated = proposal.model_copy(
                    update={
                        "status": status,
                        "decided_at": datetime.now(UTC),
                        "decided_by": decided_by,
                        "decision_reason": reason,
                    }
                )
                self._proposals[idx] = updated
                return updated
        return None

    def clear(self) -> None:
        self._health.clear()
        self._research_updates.clear()
        self._proposals.clear()
        self._runs.clear()


def run_continuous_rule_monitor(
    catalog: URFCatalog,
    *,
    audit_store: InMemoryAuditStore | None = None,
    max_proposals: int = 25,
) -> tuple[RuleMonitorRun, list[RuleHealthRecord], list[ResearchUpdate], list[RuleImprovementProposal]]:
    """Evaluate rule health and produce reviewable improvement proposals."""
    usage = _audit_usage(audit_store) if audit_store is not None else {}
    health = [_health_for_rule(rule, usage.get(rule.universal_rule_id, {})) for rule in catalog.rules]
    health.sort(key=lambda item: (_status_rank(item.status), item.score, item.universal_rule_id))
    research_updates = _seed_research_updates()
    proposals = _build_proposals(health, research_updates, max_proposals=max_proposals)

    counts = {status: sum(1 for record in health if record.status == status) for status in ("healthy", "needs_review", "stale", "broken")}
    run = RuleMonitorRun(
        catalog_rule_count=len(catalog),
        healthy_count=counts["healthy"],
        needs_review_count=counts["needs_review"],
        stale_count=counts["stale"],
        broken_count=counts["broken"],
        proposal_count=len(proposals),
        research_update_count=len(research_updates),
        summary=(
            f"Reviewed {len(catalog)} rules; {counts['broken']} broken, "
            f"{counts['stale']} stale, {counts['needs_review']} need review."
        ),
    )
    return run, health, research_updates, proposals


def _health_for_rule(rule: UniversalRule, usage: dict[str, int]) -> RuleHealthRecord:
    reasons: list[str] = []
    declared_source_url = rule.remediation[0].documentation_url if rule.remediation else ""
    source_url = _authoritative_source_url(rule, declared_source_url)

    if not source_url:
        reasons.append("No authoritative documentation URL is attached.")
    if _is_local_source(declared_source_url) and not source_url:
        reasons.append("Rule source points to a local exploratory console and needs an external authority.")
    if any(old in _rule_text(rule).lower() for old in ("gpt-4o", "gpt-4.1", "claude-haiku-4-6")):
        reasons.append("Rule text references older model guidance that should be revalidated.")
    if rule.condition is None:
        reasons.append("Rule has no executable condition.")
    if not rule.then_actions:
        reasons.append("Rule has no finding/remediation action.")

    evaluation_count = usage.get("evaluation_count", 0)
    violation_count = usage.get("violation_count", 0)
    override_count = usage.get("override_count", 0)
    if evaluation_count >= 10 and violation_count == 0:
        reasons.append("Rule has not fired in recent audited evaluations.")
    if override_count >= 3:
        reasons.append("Rule has repeated overrides and may be noisy or unclear.")

    status: HealthStatus = "healthy"
    if "Rule has no executable condition." in reasons or "Rule has no finding/remediation action." in reasons:
        status = "broken"
    elif any("older model" in reason or "local exploratory" in reason for reason in reasons):
        status = "stale"
    elif reasons:
        status = "needs_review"

    score = 100
    if status == "needs_review":
        score = 75
    elif status == "stale":
        score = 55
    elif status == "broken":
        score = 20
    score = max(0, score - min(20, override_count * 3))

    return RuleHealthRecord(
        universal_rule_id=rule.universal_rule_id,
        source_rule_id=rule.source_rule_id,
        name=rule.name,
        rule_type=rule.rule_type,
        provider=rule.provider,
        severity=rule.severity,
        category=rule.category,
        status=status,
        score=score,
        reasons=reasons or ["Rule has source, condition, action, and no monitored warning signals."],
        recommended_action=_recommended_action(status),
        source_url=source_url,
        evaluation_count=evaluation_count,
        violation_count=violation_count,
        override_count=override_count,
    )


def _seed_research_updates() -> list[ResearchUpdate]:
    return [
        ResearchUpdate(
            title="OpenAI GPT-5.5 model and agent orchestration guidance",
            source_url="https://developers.openai.com/api/docs/guides/latest-model.md",
            source_type="official-docs",
            domains=["openai-tuning", "agent", "token"],
            summary="Use GPT-5.5 for complex coding and tool-heavy workflows; tune reasoning, verbosity, prompt caching, tool search, hosted tools, state handling, and compaction.",
            recommendation="Refresh OpenAITuning rules whenever model, Responses API, reasoning, caching, or tool guidance changes.",
        ),
        ResearchUpdate(
            title="NIST AI RMF Generative AI Profile",
            source_url="https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence",
            source_type="official-framework",
            domains=["security-tuning", "enterprise-automation"],
            summary="Generative AI risk management should cover governance, content provenance, pre-deployment testing, and incident disclosure.",
            recommendation="Map SecurityTuning controls to governance, provenance, testing, monitoring, and incident evidence.",
        ),
        ResearchUpdate(
            title="NIST Cybersecurity Framework 2.0 Govern function",
            source_url="https://www.nist.gov/cyberframework",
            source_type="official-framework",
            domains=["security-tuning", "enterprise-automation"],
            summary="CSF 2.0 makes Govern a core function for cybersecurity strategy, expectations, policy, risk, and oversight.",
            recommendation="Flag rules without owner, policy, evidence, or oversight metadata for review.",
        ),
        ResearchUpdate(
            title="OWASP Top 10 for LLM Applications 2025",
            source_url="https://owasp.org/www-project-top-10-for-large-language-model-applications/",
            source_type="security-framework",
            domains=["security-tuning", "agent"],
            summary="LLM risk coverage includes prompt injection, sensitive disclosure, supply chain, poisoning, insecure output handling, excessive agency, vector weaknesses, misinformation, unbounded consumption, and model theft.",
            recommendation="Refresh SecurityTuning tests and controls against OWASP LLM risk categories.",
        ),
        ResearchUpdate(
            title="CSA AI Controls Matrix",
            source_url="https://cloudsecurityalliance.org/artifacts/ai-controls-matrix",
            source_type="control-framework",
            domains=["security-tuning", "enterprise-automation"],
            summary="CSA AICM is a vendor-neutral framework for secure, responsible AI systems and cloud AI control governance.",
            recommendation="Use AICM as a control crosswalk source for AI security and GRC rules.",
        ),
    ]


def _authoritative_source_url(rule: UniversalRule, declared_source_url: str) -> str:
    """Return rule-level evidence, or a governed domain/provider fallback."""
    if declared_source_url and not _is_local_source(declared_source_url):
        return declared_source_url

    provider_key = rule.provider.lower().strip()
    if rule.rule_type == "token":
        return _TOKEN_PROVIDER_EVIDENCE_URLS.get(provider_key, _DOMAIN_EVIDENCE_URLS["token"])
    if rule.rule_type == "security-tuning":
        return _security_evidence_url(rule)
    return _DOMAIN_EVIDENCE_URLS.get(rule.rule_type, "")


def _security_evidence_url(rule: UniversalRule) -> str:
    text = " ".join([rule.category, rule.name, rule.description, " ".join(rule.tags)]).lower()
    if any(term in text for term in ("prompt injection", "tool", "agent", "excessive agency", "data exfiltration")):
        return "https://owasp.org/www-project-top-10-for-large-language-model-applications/"
    if any(term in text for term in ("control", "compliance", "grc", "governance", "audit")):
        return "https://cloudsecurityalliance.org/artifacts/ai-controls-matrix"
    if any(term in text for term in ("cyber", "incident", "risk", "policy", "access")):
        return "https://www.nist.gov/cyberframework"
    return _DOMAIN_EVIDENCE_URLS["security-tuning"]


def _is_local_source(source_url: str) -> bool:
    return source_url.startswith(("http://localhost", "https://localhost", "http://127.0.0.1", "https://127.0.0.1"))


def _build_proposals(
    health: list[RuleHealthRecord],
    research_updates: list[ResearchUpdate],
    *,
    max_proposals: int,
) -> list[RuleImprovementProposal]:
    proposals: list[RuleImprovementProposal] = []
    by_domain = {update.domains[0]: update for update in research_updates if update.domains}
    for record in health:
        if record.status == "healthy":
            continue
        source = by_domain.get(record.rule_type)
        evidence_urls = [record.source_url] if record.source_url else []
        if source and source.source_url not in evidence_urls:
            evidence_urls.append(source.source_url)
        proposals.append(
            RuleImprovementProposal(
                universal_rule_id=record.universal_rule_id,
                source_rule_id=record.source_rule_id,
                rule_type=record.rule_type,
                priority=_proposal_priority(record),
                title=f"Review {record.universal_rule_id}: {record.name}",
                rationale="; ".join(record.reasons),
                proposed_change=_proposed_change(record),
                evidence_urls=evidence_urls,
                expected_impact={
                    "rule_health_status": record.status,
                    "current_score": record.score,
                    "target_score": 95,
                    "domain": record.rule_type,
                },
            )
        )
        if len(proposals) >= max_proposals:
            break
    return proposals


def _audit_usage(audit_store: InMemoryAuditStore) -> dict[str, dict[str, int]]:
    usage: dict[str, dict[str, int]] = {}
    for record in audit_store.list_runs(limit=1000):
        selected = record.selected_rules or []
        for rule_id in selected:
            usage.setdefault(rule_id, {"evaluation_count": 0, "violation_count": 0, "override_count": 0})
            usage[rule_id]["evaluation_count"] += 1
        for violation in record.violations:
            rule_id = str(violation.get("universal_rule_id") or violation.get("rule_id") or "")
            if rule_id:
                usage.setdefault(rule_id, {"evaluation_count": 0, "violation_count": 0, "override_count": 0})
                usage[rule_id]["violation_count"] += 1
        if record.override_state:
            rule_id = str(record.override_state.get("rule_id") or "")
            if rule_id:
                usage.setdefault(rule_id, {"evaluation_count": 0, "violation_count": 0, "override_count": 0})
                usage[rule_id]["override_count"] += 1
    return usage


def _rule_text(rule: UniversalRule) -> str:
    remediation = " ".join(item.model_dump_json() for item in rule.remediation)
    return " ".join([rule.name, rule.description, remediation, " ".join(rule.tags)])


def _recommended_action(status: HealthStatus) -> str:
    if status == "broken":
        return "Fix schema, condition, actions, or remediation before production use."
    if status == "stale":
        return "Refresh the rule against current official guidance and rerun golden scenarios."
    if status == "needs_review":
        return "Add missing evidence, documentation, or telemetry and confirm behavior with tests."
    return "Keep monitoring with scheduled health checks."


def _proposal_priority(record: RuleHealthRecord) -> Literal["critical", "high", "medium", "low"]:
    if record.status == "broken" or record.severity == "critical":
        return "critical"
    if record.status == "stale":
        return "high"
    if record.status == "needs_review":
        return "medium"
    return "low"


def _proposed_change(record: RuleHealthRecord) -> str:
    if record.status == "broken":
        return "Repair the executable rule definition and add a regression scenario for this condition."
    if record.status == "stale":
        return "Update documentation reference, wording, remediation, and tests using the latest authoritative guidance."
    return "Attach stronger source evidence and telemetry so reviewers can verify rule intent and runtime behavior."


def _status_rank(status: HealthStatus) -> int:
    return {"broken": 0, "stale": 1, "needs_review": 2, "healthy": 3}[status]
