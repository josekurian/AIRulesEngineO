"""Weekly catalog maintenance agent for AI security, compliance, and tuning rules."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from rules_engine.ai.openai_adapter import OpenAIResponsesAdapter
from rules_engine.catalogs.urf.catalog import DEFAULT_CATALOG_PATH
from rules_engine.catalogs.urf.schema import UniversalRule, UniversalRuleCatalog


MAINTENANCE_INSTRUCTIONS = """
You are the AIRulesEngineO weekly maintenance agent.
Review the Universal Rule Format catalog for AI security, compliance, GRC, and
enterprise AI automation coverage, including OpenAI and Codex coding-agent
tuning rules plus SecurityTuning controls. Recommend concrete additions only
when they are executable, auditable, and compatible with the existing schema.

Focus areas:
- AI security guardrails, prompt injection resistance, data loss prevention, and tool-use safety.
- Enterprise AI governance, auditability, access control, approvals, and policy exceptions.
- Compliance domains including privacy, retention, model risk, third-party risk, and high-impact AI use.
- Agentic automation controls including human approval, rollback, escalation, and observability.
- OpenAI/Codex model routing, coding cost controls, token efficiency, and latency controls.
- Responses API state handling, reasoning effort, verbosity, prompt caching, structured outputs, tool search, hosted tools, and compaction.
- AI security and GRC controls including prompt injection, external-agent trust, tool side effects, evidence, audit, risk/control mapping, AI supply chain, high-risk AI oversight, and continuous monitoring.
- Weekly latest-AI update review using official provider documentation, release notes, eval evidence, and measurable production telemetry.

Return a compact JSON review. Proposed rules must use source_rule_id values
that are unique within this review and must not reuse existing universal_rule_id
values. Prefer provider "universal" unless a provider-specific rule is required.
Use provider "openai" and rule_type "openai-tuning" for OpenAI or Codex tuning
rules. OpenAI tuning recommendations must include telemetry for token use, cached
tokens, latency, cost, and evaluation outcome whenever applicable.
Use provider "universal" and rule_type "security-tuning" for AI security,
GRC, compliance, audit, or external-agent security rules.
""".strip()


DEFAULT_FOCUS_AREAS = [
    "prompt-injection-defense",
    "tool-authorization",
    "sensitive-data-protection",
    "high-impact-ai-approval",
    "auditability-and-evidence",
    "agentic-automation-rollback",
    "third-party-model-risk",
    "retention-and-deletion",
    "openai-model-routing",
    "codex-coding-token-efficiency",
    "reasoning-effort-policy",
    "prompt-cache-efficiency",
    "responses-api-state-management",
    "tool-search-and-hosted-tools",
    "codex-compaction",
    "structured-outputs",
    "prompt-injection-and-output-security",
    "external-agent-trust",
    "tool-side-effect-approval",
    "ai-evidence-and-audit",
    "ai-risk-control-mapping",
    "ai-supply-chain-security",
    "eu-ai-act-high-risk-readiness",
    "iso42001-and-soc2-ai-controls",
]


class MaintenanceSummary(BaseModel):
    """Top-level weekly maintenance review summary."""

    model_config = ConfigDict(extra="forbid")

    headline: str
    overall_status: Literal["healthy", "needs-review", "updates-recommended"]
    catalog_rule_count: int
    proposed_rule_count: int


class ProposedCatalogRule(BaseModel):
    """A model-suggested URF rule without the generated universal ID."""

    model_config = ConfigDict(extra="forbid")

    source_catalog: str = "AIRulesEngineO Weekly Maintenance Agent"
    source_rule_id: str
    name: str
    rule_type: Literal[
        "token",
        "agent",
        "enterprise-automation",
        "workforce-skill",
        "openai-tuning",
        "security-tuning",
    ]
    provider: str = "universal"
    enabled: bool = True
    priority: int = Field(ge=1, le=1000)
    severity: Literal["critical", "warning", "optimization", "info"]
    category: str
    description: str
    condition: dict[str, Any]
    then_actions: list[dict[str, Any]]
    else_actions: list[dict[str, Any]]
    remediation: list[dict[str, str]]
    telemetry: dict[str, Any]
    tags: list[str] = Field(default_factory=list)
    governance: dict[str, Any] | None = None
    runtime: dict[str, Any] | None = None


class MaintenanceReview(BaseModel):
    """Structured result returned by the weekly maintenance agent."""

    model_config = ConfigDict(extra="forbid")

    summary: MaintenanceSummary
    coverage_gaps: list[str]
    recommended_actions: list[str]
    proposed_rules: list[ProposedCatalogRule] = Field(default_factory=list)
    references: list[str] = Field(default_factory=list)


@dataclass(frozen=True)
class MaintenanceRunResult:
    """Files and structured result produced by one maintenance run."""

    review: MaintenanceReview
    report_json_path: Path
    report_markdown_path: Path
    catalog_path: Path
    updated_catalog_path: Path | None = None


class WeeklyRuleMaintenanceAgent:
    """Review the URF catalog and optionally append validated proposed rules."""

    def __init__(
        self,
        *,
        adapter: OpenAIResponsesAdapter | None = None,
        instructions: str = MAINTENANCE_INSTRUCTIONS,
    ) -> None:
        self.adapter = adapter or OpenAIResponsesAdapter(prompt_cache_key="airulesengineo-maintenance-v1")
        self.instructions = instructions

    def run(
        self,
        *,
        catalog_path: str | Path | None = None,
        output_dir: str | Path = "reports/weekly-rule-review",
        apply_updates: bool = False,
        max_proposed_rules: int = 8,
    ) -> MaintenanceRunResult:
        path = Path(catalog_path) if catalog_path is not None else DEFAULT_CATALOG_PATH
        output = Path(output_dir)
        output.mkdir(parents=True, exist_ok=True)

        catalog = _load_catalog_data(path)
        review = self._review_catalog(catalog, max_proposed_rules=max_proposed_rules)
        updated_path = self._apply_review(path, catalog, review) if apply_updates else None

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        json_path = output / f"weekly_rule_review_{timestamp}.json"
        md_path = output / f"weekly_rule_review_{timestamp}.md"
        json_path.write_text(
            json.dumps(
                {
                    "catalog_path": str(path),
                    "updated_catalog_path": str(updated_path) if updated_path else None,
                    "apply_updates": apply_updates,
                    "review": review.model_dump(mode="json"),
                },
                indent=2,
                sort_keys=True,
            )
            + "\n"
        )
        md_path.write_text(_render_markdown(review, path, updated_path, apply_updates))

        return MaintenanceRunResult(
            review=review,
            report_json_path=json_path,
            report_markdown_path=md_path,
            catalog_path=path,
            updated_catalog_path=updated_path,
        )

    def _review_catalog(
        self,
        catalog_data: dict[str, Any],
        *,
        max_proposed_rules: int,
    ) -> MaintenanceReview:
        prompt = json.dumps(
            {
                "task": "Review AIRulesEngineO URF catalog for weekly maintenance updates.",
                "catalog_inventory": _catalog_inventory(catalog_data),
                "focus_areas": DEFAULT_FOCUS_AREAS,
                "max_proposed_rules": max_proposed_rules,
                "proposed_rule_requirements": {
                    "schema": "Universal Rule Format compatible",
                    "ids": "omit universal_rule_id; the runner generates it after validation",
                    "conditions": "use existing URF operators only",
                    "scope": (
                        "security, compliance, enterprise AI automation, OpenAI/Codex "
                        "model routing, token efficiency, reasoning, caching, tooling, "
                        "state management, AI security GRC, external-agent controls, "
                        "evidence/audit readiness, and latest AI update coverage"
                    ),
                    "latest_ai_update_requirements": [
                        "Reference official provider documentation or explicitly mark manual review required.",
                        "OpenAI/Codex rules must be measurable with token, cached-token, latency, cost, and eval telemetry.",
                        "SecurityTuning rules must be measurable with audit, evidence, policy, risk, approval, and incident telemetry.",
                        "Prefer optimization rules that reduce cost without lowering verified coding quality.",
                    ],
                },
            },
            sort_keys=True,
        )
        try:
            result = self.adapter.run(
                input_text=prompt,
                instructions=self.instructions,
                tools=None,
                output_schema=MaintenanceReview,
                metadata={"component": "airulesengineo_weekly_maintenance"},
            )
            return MaintenanceReview.model_validate_json(result.output_text)
        except Exception as exc:
            return _fallback_review(catalog_data, exc)

    def _apply_review(
        self,
        catalog_path: Path,
        catalog_data: dict[str, Any],
        review: MaintenanceReview,
    ) -> Path | None:
        if not review.proposed_rules:
            return None

        updated = json.loads(json.dumps(catalog_data))
        next_id = _next_universal_rule_number(updated["rules"])
        existing_sources = {rule["source_rule_id"] for rule in updated["rules"]}
        added = 0

        for proposed in review.proposed_rules:
            if proposed.source_rule_id in existing_sources:
                continue
            candidate = proposed.model_dump(mode="json")
            candidate["universal_rule_id"] = f"URF-{next_id + added:04d}"
            UniversalRule.model_validate(candidate)
            updated["rules"].append(candidate)
            existing_sources.add(proposed.source_rule_id)
            added += 1

        if added == 0:
            return None

        updated["rule_count"] = len(updated["rules"])
        UniversalRuleCatalog.model_validate(updated)
        catalog_path.write_text(json.dumps(updated, indent=2, sort_keys=False) + "\n")
        return catalog_path


def _load_catalog_data(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())


def _catalog_inventory(catalog_data: dict[str, Any]) -> dict[str, Any]:
    rules = catalog_data.get("rules", [])
    return {
        "version": catalog_data.get("version"),
        "rule_count": len(rules),
        "generated_from": catalog_data.get("generated_from"),
        "by_type": _count_by(rules, "rule_type"),
        "by_provider": _count_by(rules, "provider"),
        "by_severity": _count_by(rules, "severity"),
        "top_categories": dict(list(_count_by(rules, "category").items())[:25]),
        "known_tags": sorted({tag for rule in rules for tag in rule.get("tags", [])})[:100],
    }


def _count_by(rules: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for rule in rules:
        value = str(rule.get(key, "unknown"))
        counts[value] = counts.get(value, 0) + 1
    return dict(sorted(counts.items(), key=lambda item: (-item[1], item[0])))


def _next_universal_rule_number(rules: list[dict[str, Any]]) -> int:
    numbers = []
    for rule in rules:
        value = str(rule.get("universal_rule_id", ""))
        if value.startswith("URF-") and value[4:].isdigit():
            numbers.append(int(value[4:]))
    return (max(numbers) if numbers else 0) + 1


def _fallback_review(catalog_data: dict[str, Any], exc: Exception) -> MaintenanceReview:
    inventory = _catalog_inventory(catalog_data)
    return MaintenanceReview(
        summary=MaintenanceSummary(
            headline="Weekly catalog review completed with deterministic fallback",
            overall_status="needs-review",
            catalog_rule_count=int(inventory["rule_count"]),
            proposed_rule_count=0,
        ),
        coverage_gaps=[
            "Live AI review was unavailable; inspect recent AI security and compliance changes manually.",
            "Confirm coverage for prompt injection, tool authorization, data retention, and high-impact AI approvals.",
            "Confirm OpenAI/Codex tuning coverage for latest model routing, reasoning effort, prompt caching, tool search, hosted tools, structured outputs, and compaction.",
        ],
        recommended_actions=[
            "Set OPENAI_API_KEY in the cron environment for AI-assisted weekly recommendations.",
            "Review the generated report and rerun with --apply only after proposed rules are acceptable.",
            "Review official OpenAI model and prompting guidance before applying weekly OpenAITuning changes.",
            "Track coding-agent cost per accepted change, cached-token ratio, reasoning effort, latency, and eval pass rate.",
        ],
        proposed_rules=[],
        references=[f"fallback_reason={type(exc).__name__}: {exc}"],
    )


def _render_markdown(
    review: MaintenanceReview,
    catalog_path: Path,
    updated_path: Path | None,
    apply_updates: bool,
) -> str:
    lines = [
        "# Weekly AIRulesEngineO Rule Review",
        "",
        f"- Catalog: `{catalog_path}`",
        f"- Apply updates: `{apply_updates}`",
        f"- Updated catalog: `{updated_path}`" if updated_path else "- Updated catalog: none",
        f"- Status: `{review.summary.overall_status}`",
        f"- Catalog rules: `{review.summary.catalog_rule_count}`",
        f"- Proposed rules: `{review.summary.proposed_rule_count}`",
        "",
        f"## {review.summary.headline}",
        "",
        "## Coverage Gaps",
        "",
    ]
    lines.extend(f"- {item}" for item in review.coverage_gaps or ["None reported."])
    lines.extend(["", "## Recommended Actions", ""])
    lines.extend(f"- {item}" for item in review.recommended_actions or ["None reported."])
    lines.extend(["", "## Proposed Rules", ""])
    if review.proposed_rules:
        for rule in review.proposed_rules:
            lines.append(f"- `{rule.source_rule_id}` {rule.name} ({rule.rule_type}, {rule.severity})")
    else:
        lines.append("- None.")
    if review.references:
        lines.extend(["", "## References", ""])
        lines.extend(f"- {item}" for item in review.references)
    return "\n".join(lines) + "\n"
