"""Generator for the Universal Rule Format (URF) catalog — Phase 3.

Per ``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` §7, this script walks every
registered token and agent rule set (via ``TokenRuleSetRegistry`` /
``AgentTuningRuleSetRegistry``), and for each ``Rule`` instance emits a
:class:`rules_engine.core.urf.UniversalRule` using:

* the field mapping in plan §3 (ids, priority, severity, category, ...)
* the THEN/ELSE/remediation/telemetry mapping in plan §5
* the hand-verified ``condition`` JSON in
  :mod:`rules_engine.tools.condition_translations` (one entry per unique
  ``rule.id`` — confirmed via ``conditions_dump.txt`` to be shared verbatim
  across every ruleset that reuses that id)

Outputs (under ``docs/tuning/rules/latest/``):

* ``universal_rules.json`` — the 359-rule :class:`UniversalRuleCatalog`
* ``translation_report.md`` — one row per unique ``rule.id`` (144 total)
  documenting the translation status of its ``condition``

Run::

    python -m rules_engine.tools.generate_urf_catalog
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from rules_engine.core.rule import Rule, Severity
from rules_engine.core.urf import (
    Action,
    BusinessImpact,
    ConditionGroup,
    Governance,
    RemediationItem,
    Runtime,
    SEVERITY_PRIORITY,
    Telemetry,
    UniversalRule,
    UniversalRuleCatalog,
)
from rules_engine.tools.condition_translations import (
    ALWAYS_FALSE_RULE_IDS,
    ALWAYS_TRUE_RULE_IDS,
    CONDITION_TRANSLATIONS,
)

# Importing the registries triggers @RuleSetRegistry.register on every
# provider module (token + agent + enterprise + workforce).
from rules_engine.rulesets.token.token_registry import TokenRuleSetRegistry
from rules_engine.rulesets.agent.registry import AgentTuningRuleSetRegistry
from rules_engine.rulesets.enterprise.data import ENTERPRISE_AUTOMATION_RULES
from rules_engine.rulesets.workforce.data import WORKFORCE_SKILL_RULES

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "docs" / "tuning" / "rules" / "latest"
OUTPUT_JSON = OUTPUT_DIR / "universal_rules.json"
OUTPUT_REPORT = OUTPUT_DIR / "translation_report.md"

TOKEN_SOURCE_CATALOG = "Token RuleEngine Catalog"
AGENT_SOURCE_CATALOG = "Agent Tuning RuleEngine Catalog"
ENTERPRISE_SOURCE_CATALOG = "100 Enterprise Agentic Automation Rules"
WORKFORCE_SOURCE_CATALOG = "AI Roles Skills Matrix 2026"

#: Shared compatible-engines list for the EAUTO/WRK rule families (plan
#: extension for the 559-rule catalog — verbatim from the source JSON).
_COMPATIBLE_ENGINES = [
    "Microsoft RulesEngine",
    "Drools",
    "OPA/Rego",
    "NRules",
    "LangGraph middleware",
    "CrewAI governance",
    "AutoGen policy engine",
    "Semantic Kernel filters",
    "MCP Governance Server",
]

#: Fallback condition used (and flagged) for any rule.id that has no entry in
#: CONDITION_TRANSLATIONS. Keeps the catalog schema-valid even if a future
#: rule is added without updating the translation table.
_MISSING_CONDITION = {"all": [{"fact": "_const_false", "operator": "is_true", "value": True}]}


# ──────────────────────────────────────────────────────────────────────────
#  THEN / ELSE / remediation / telemetry (plan §5)
# ──────────────────────────────────────────────────────────────────────────


def _slugify(text: str, max_words: int = 6) -> str:
    """Turn a recommendation sentence into a short snake_case action slug."""
    words = re.findall(r"[A-Za-z0-9]+", text.lower())
    return "_".join(words[:max_words]) or "review_recommendation"


def _build_then_actions(rule: Rule) -> list[Action]:
    return [
        Action(type="emit_finding", severity=rule.severity.value, message=rule.description),
        Action(type="recommend_remediation", action=_slugify(rule.action.recommendation)),
        Action(type="tag_run", tags=list(rule.tags)),
    ]


def _build_else_actions() -> list[Action]:
    return [
        Action(
            type="continue",
            message="No rule violation detected; continue monitoring this metric.",
        )
    ]


def _build_remediation(rule: Rule) -> list[RemediationItem]:
    return [
        RemediationItem(
            recommendation=rule.action.recommendation,
            estimated_savings=rule.action.estimated_savings,
            implementation_hint=rule.action.implementation_hint,
            documentation_url=rule.action.documentation_url,
        )
    ]


def _build_telemetry(rule: Rule) -> Telemetry:
    # Per plan §5: audit_required is true only for critical/warning findings.
    audit_required = rule.severity in (Severity.CRITICAL, Severity.WARNING)
    return Telemetry(audit_required=audit_required)


# ──────────────────────────────────────────────────────────────────────────
#  Enterprise automation (EAUTO-001..100 / URF-0360..0459) + workforce skill
#  (WRK-001..100 / URF-0460..0559) — built directly from data.py, mirroring
#  the "100 Enterprise Agentic Automation Rules" / "AI Roles Skills Matrix
#  2026" source catalogs verbatim (plan extension for the 559-rule catalog).
# ──────────────────────────────────────────────────────────────────────────


def _build_enterprise_rules(start_counter: int) -> list[UniversalRule]:
    rules: list[UniversalRule] = []
    for offset, entry in enumerate(ENTERPRISE_AUTOMATION_RULES):
        counter = start_counter + offset
        nnn = f"{entry['rule_index']:03d}"
        action_slug = f"apply_enterprise_automation_optimization_{nnn}"

        condition = ConditionGroup.model_validate(
            {
                "all": [
                    {"fact": "automation.enabled", "operator": "equals", "value": True},
                    {
                        "fact": f"enterprise.rule_{nnn}.condition_detected",
                        "operator": "equals",
                        "value": True,
                    },
                ]
            }
        )

        then_actions = [
            Action(
                type="emit_finding",
                severity=entry["severity"],
                message=f"Enterprise automation optimization rule {nnn} triggered.",
            ),
            Action(type="recommend_remediation", action=action_slug),
            Action(type="tag_run", tags=list(entry["tags"])),
        ]
        else_actions = [
            Action(
                type="continue",
                message=f"Enterprise automation rule {nnn} did not trigger; continue monitoring.",
            )
        ]

        long_term = ["add_policy_as_code_validation", "track_metrics_in_dashboard", "review_thresholds_quarterly"]
        remediation = [
            RemediationItem(
                recommendation=action_slug,
                implementation_hint="long_term: " + ", ".join(long_term),
            )
        ]

        telemetry = Telemetry(**entry["telemetry"])

        rules.append(
            UniversalRule(
                universal_rule_id=f"URF-{counter:04d}",
                source_catalog=ENTERPRISE_SOURCE_CATALOG,
                source_rule_id=entry["id"],
                name=entry["name"],
                rule_type="enterprise-automation",
                provider="universal",
                enabled=True,
                priority=entry["priority"],
                severity=entry["severity"],
                category=entry["category"],
                description=entry["description"],
                condition=condition,
                then_actions=then_actions,
                else_actions=else_actions,
                remediation=remediation,
                telemetry=telemetry,
                tags=list(entry["tags"]),
                business_impact=BusinessImpact(**entry["business_impact"]),
                governance=Governance(**entry["governance"]),
                agent_scope=["runtime", "gateway"],
                runtime=Runtime(evaluation_mode="real_time", compatible_engines=list(_COMPATIBLE_ENGINES)),
            )
        )
    return rules


def _build_workforce_rules(start_counter: int) -> list[UniversalRule]:
    rules: list[UniversalRule] = []
    for offset, entry in enumerate(WORKFORCE_SKILL_RULES):
        counter = start_counter + offset
        role = entry["role"]
        skill_key = entry["skill_key"]
        skill_label = entry["skill_label"]
        threshold = entry["threshold"]

        condition = ConditionGroup.model_validate(
            {
                "all": [
                    {"fact": "employee.role", "operator": "equals", "value": role},
                    {
                        "fact": f"employee.skills.{skill_key}",
                        "operator": "less_than",
                        "value": threshold,
                    },
                ]
            }
        )

        then_actions = [
            Action(
                type="emit_finding",
                severity=entry["severity"],
                message=f"{role} requires {skill_label} score >= {threshold}.",
            ),
            Action(type="assign_training", training_path=f"{skill_label} upskilling for {role}"),
            Action(type="require_certification_review", certification=f"{role} {skill_label} readiness"),
            Action(type="restrict_assignment", scope="production_or_high_risk_projects"),
            Action(type="notify_owner", target="manager_and_ai_governance_team"),
        ]
        else_actions = [
            Action(type="certify_competency", message=f"{role} meets the {skill_label} threshold."),
            Action(type="approve_project_assignment", scope="role_appropriate_projects"),
            Action(type="continue", message="Continue monitoring skills and recertification cadence."),
        ]

        immediate = [
            f"assign_{skill_key}_training",
            "schedule_certification_review",
            "restrict_high_risk_assignment_until_ready",
        ]
        long_term = ["quarterly_skill_reassessment", "role_based_learning_path", "manager_governance_review"]
        remediation = [
            RemediationItem(
                recommendation=item,
                implementation_hint="long_term: " + ", ".join(long_term) if i == 0 else "",
            )
            for i, item in enumerate(immediate)
        ]

        telemetry = Telemetry(
            audit_required=entry["governance"]["audit_required"],
            metrics=[
                "skill_gap_count",
                "training_completion_rate",
                "certification_pass_rate",
                "assignment_restriction_count",
            ],
        )

        rules.append(
            UniversalRule(
                universal_rule_id=f"URF-{counter:04d}",
                source_catalog=WORKFORCE_SOURCE_CATALOG,
                source_rule_id=entry["id"],
                name=entry["name"],
                rule_type="workforce-skill",
                provider="universal",
                enabled=True,
                priority=entry["priority"],
                severity=entry["severity"],
                category=entry["category"],
                description=entry["description"],
                condition=condition,
                then_actions=then_actions,
                else_actions=else_actions,
                remediation=remediation,
                telemetry=telemetry,
                tags=list(entry["tags"]),
                business_impact=BusinessImpact(**entry["business_impact"]),
                governance=Governance(**entry["governance"]),
                agent_scope=["workforce_planner", "certification_agent", "training_recommender", "project_staffing_agent"],
                runtime=Runtime(evaluation_mode="real_time_or_scheduled", compatible_engines=list(_COMPATIBLE_ENGINES)),
            )
        )
    return rules


# ──────────────────────────────────────────────────────────────────────────
#  Condition translation lookup + report
# ──────────────────────────────────────────────────────────────────────────


def _condition_for(rule_id: str) -> ConditionGroup:
    raw = CONDITION_TRANSLATIONS.get(rule_id, _MISSING_CONDITION)
    return ConditionGroup.model_validate(raw)


def _condition_status(rule_id: str) -> tuple[str, str]:
    if rule_id not in CONDITION_TRANSLATIONS:
        return "MISSING", "No entry in CONDITION_TRANSLATIONS — using `_const_false` placeholder."
    if rule_id in ALWAYS_TRUE_RULE_IDS:
        return "ALWAYS_TRUE", "Source `condition` lambda is unconditionally `True` (always suggest evaluating native orchestration)."
    if rule_id in ALWAYS_FALSE_RULE_IDS:
        return "ALWAYS_FALSE", "Source `condition` lambda is unconditionally `False` (bug in original lambda — preserved for fidelity)."
    return "OK", ""


# ──────────────────────────────────────────────────────────────────────────
#  Catalog assembly
# ──────────────────────────────────────────────────────────────────────────


def _iter_instances():
    """Yield (rule_type, source_catalog, ruleset, rule) for every (rule, ruleset)
    instance, in the stable ordering required by plan §3:
    token providers (in TokenRuleSetRegistry.PROVIDER_IDS order) before agent
    providers (in AgentTuningRuleSetRegistry.PROVIDER_IDS order); within each
    ruleset, rules in their natural ``_build_rules()`` order (universal rules
    first, then provider-specific rules).
    """
    for ruleset in TokenRuleSetRegistry.all():
        for rule in ruleset.rules:
            yield "token", TOKEN_SOURCE_CATALOG, ruleset, rule

    for ruleset in AgentTuningRuleSetRegistry.all():
        for rule in ruleset.rules:
            yield "agent", AGENT_SOURCE_CATALOG, ruleset, rule


def build_catalog() -> tuple[UniversalRuleCatalog, list[dict[str, str]]]:
    """Build the 359-rule :class:`UniversalRuleCatalog` plus a per-unique-id
    translation report (144 rows)."""
    rules: list[UniversalRule] = []
    report: list[dict[str, str]] = []
    seen_rule_ids: set[str] = set()

    for counter, (rule_type, source_catalog, ruleset, rule) in enumerate(_iter_instances(), start=1):
        universal_rule_id = f"URF-{counter:04d}"

        if rule.id not in seen_rule_ids:
            seen_rule_ids.add(rule.id)
            status, note = _condition_status(rule.id)
            report.append({"rule_id": rule.id, "rule_type": rule_type, "status": status, "note": note})

        rules.append(
            UniversalRule(
                universal_rule_id=universal_rule_id,
                source_catalog=source_catalog,
                source_rule_id=rule.id,
                name=rule.name,
                rule_type=rule_type,
                provider=ruleset.provider,
                enabled=rule.enabled,
                priority=SEVERITY_PRIORITY[rule.severity.value],
                severity=rule.severity.value,
                category=rule.category,
                description=rule.description,
                condition=_condition_for(rule.id),
                then_actions=_build_then_actions(rule),
                else_actions=_build_else_actions(),
                remediation=_build_remediation(rule),
                telemetry=_build_telemetry(rule),
                tags=list(rule.tags),
            )
        )

    next_counter = len(rules) + 1
    enterprise_rules = _build_enterprise_rules(next_counter)
    rules.extend(enterprise_rules)
    for entry in ENTERPRISE_AUTOMATION_RULES:
        report.append({"rule_id": entry["id"], "rule_type": "enterprise-automation", "status": "OK", "note": ""})

    next_counter += len(enterprise_rules)
    workforce_rules = _build_workforce_rules(next_counter)
    rules.extend(workforce_rules)
    for entry in WORKFORCE_SKILL_RULES:
        report.append({"rule_id": entry["id"], "rule_type": "workforce-skill", "status": "OK", "note": ""})

    catalog = UniversalRuleCatalog(rule_count=len(rules), rules=rules)
    return catalog, report


# ──────────────────────────────────────────────────────────────────────────
#  Report rendering
# ──────────────────────────────────────────────────────────────────────────


def _render_report(catalog: UniversalRuleCatalog, report: list[dict[str, str]]) -> str:
    counts: dict[str, int] = {}
    for row in report:
        counts[row["status"]] = counts.get(row["status"], 0) + 1

    token_count = sum(1 for r in catalog.rules if r.rule_type == "token")
    agent_count = sum(1 for r in catalog.rules if r.rule_type == "agent")
    enterprise_count = sum(1 for r in catalog.rules if r.rule_type == "enterprise-automation")
    workforce_count = sum(1 for r in catalog.rules if r.rule_type == "workforce-skill")

    lines = [
        "# URF Condition Translation Report",
        "",
        "Generated by `rules_engine/tools/generate_urf_catalog.py` (Phase 3 of "
        "`docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`, extended for the 559-rule catalog).",
        "",
        f"- Total `UniversalRule` instances: **{len(catalog.rules)}** "
        f"({token_count} token, {agent_count} agent, {enterprise_count} enterprise-automation, "
        f"{workforce_count} workforce-skill)",
        f"- Unique `rule.id` conditions translated: **{len(report)}**",
    ]
    for status in ("OK", "ALWAYS_TRUE", "ALWAYS_FALSE", "MISSING"):
        if status in counts:
            lines.append(f"  - {status}: {counts[status]}")
    lines.append("")

    if counts.get("MISSING", 0) == 0:
        lines.append("**0 unresolved conditions.** Phase 4 manual review pass: not required.")
    else:
        lines.append(
            f"**{counts['MISSING']} unresolved condition(s).** "
            "Phase 4 manual review pass required before proceeding."
        )
    lines.append("")

    lines.append("| rule_id | rule_type | status | note |")
    lines.append("|---|---|---|---|")
    for row in report:
        note = row["note"] or "—"
        lines.append(f"| {row['rule_id']} | {row['rule_type']} | {row['status']} | {note} |")
    lines.append("")

    return "\n".join(lines)


# ──────────────────────────────────────────────────────────────────────────
#  Entry point
# ──────────────────────────────────────────────────────────────────────────


def main() -> None:
    catalog, report = build_catalog()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    payload = catalog.model_dump(mode="json", exclude_none=True)
    OUTPUT_JSON.write_text(json.dumps(payload, indent=2) + "\n")

    OUTPUT_REPORT.write_text(_render_report(catalog, report))

    missing = sum(1 for row in report if row["status"] == "MISSING")
    print(f"Wrote {len(catalog.rules)} rules to {OUTPUT_JSON.relative_to(ROOT)}")
    print(f"Wrote translation report ({len(report)} unique conditions, {missing} missing) "
          f"to {OUTPUT_REPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
