"""Universal Rule Format (URF) — Pydantic schema models.

This module defines the flat, portable rule schema described in
``docs/UNIVERSAL_FORMAT_CONVERSION_PLAN.md`` (§2). It mirrors the shape of
``docs/tuning/rules/latest/Universal_AI_Agent_Rules_Format_459_Rules.json``:

```json
{
  "universal_rule_id": "URF-0001",
  "source_catalog": "Token RuleEngine Catalog",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "...",
  "condition": {"all": [...]},
  "then_actions": [...],
  "else_actions": [...],
  "remediation": [...],
  "telemetry": {...},
  "tags": [...]
}
```

``condition`` is a recursive ``{"all": [...]}`` / ``{"any": [...]}`` tree of
leaf fact comparisons, evaluated against a flat **facts dict** produced by
``rules_engine.core.facts``. See ``docs/UNIVERSAL_FORMAT.md`` for the full
operator reference and facts catalog.
"""
from __future__ import annotations

from typing import Any, List, Literal, Optional, Union

from pydantic import BaseModel, ConfigDict, Field

# ──────────────────────────────────────────────────────────────────────────
#  Operators
# ──────────────────────────────────────────────────────────────────────────

#: The complete set of comparison operators supported by the URF evaluator.
#: Deliberately small and "standard" — see plan §4 (avoid inventing
#: non-standard operators like ``exceeds_policy_threshold``).
URF_OPERATORS: tuple[str, ...] = (
    "equals",
    "not_equals",
    "greater_than",
    "greater_than_or_equal",
    "less_than",
    "less_than_or_equal",
    "in",
    "not_in",
    "is_true",
    "is_false_or_missing",
    "contains",
    "not_contains",
    "contains_any",
    "not_contains_any",
)

UrfOperator = Literal[
    "equals",
    "not_equals",
    "greater_than",
    "greater_than_or_equal",
    "less_than",
    "less_than_or_equal",
    "in",
    "not_in",
    "is_true",
    "is_false_or_missing",
    "contains",
    "not_contains",
    "contains_any",
    "not_contains_any",
]


# ──────────────────────────────────────────────────────────────────────────
#  Condition tree
# ──────────────────────────────────────────────────────────────────────────


class ConditionLeaf(BaseModel):
    """A single fact comparison: ``{"fact": ..., "operator": ..., "value": ...}``."""

    model_config = ConfigDict(extra="forbid")

    fact: str
    operator: UrfOperator
    value: Any = None


class ConditionGroup(BaseModel):
    """A boolean grouping of conditions: ``{"all": [...]}`` or ``{"any": [...]}``.

    Exactly one of ``all`` / ``any`` should be set. Items may themselves be
    nested ``ConditionGroup`` instances or ``ConditionLeaf`` comparisons.
    """

    model_config = ConfigDict(extra="forbid")

    all: Optional[List["ConditionItem"]] = None
    any: Optional[List["ConditionItem"]] = None


ConditionItem = Union[ConditionLeaf, ConditionGroup]

ConditionGroup.model_rebuild()


# ──────────────────────────────────────────────────────────────────────────
#  Actions / remediation / telemetry
# ──────────────────────────────────────────────────────────────────────────


class Action(BaseModel):
    """A single THEN/ELSE action.

    ``type`` is one of ``emit_finding``, ``recommend_remediation``,
    ``tag_run``, or ``continue`` (per plan §5).
    """

    model_config = ConfigDict(extra="allow")

    type: str
    severity: Optional[str] = None
    message: Optional[str] = None
    action: Optional[str] = None
    tags: Optional[List[str]] = None


class RemediationItem(BaseModel):
    """Flattened ``RuleAction`` fields (plan §5)."""

    model_config = ConfigDict(extra="forbid")

    recommendation: str
    estimated_savings: str = ""
    implementation_hint: str = ""
    documentation_url: str = ""


class Telemetry(BaseModel):
    """Standard telemetry flags (plan §5).

    ``metrics`` is an optional list of named metrics emitted by the rule —
    used by the workforce-skill rules (WRK-001..100), which track
    skill-gap / training / certification metrics in addition to the
    standard flags.
    """

    model_config = ConfigDict(extra="forbid")

    emit_finding: bool = True
    log_decision: bool = True
    track_cost: bool = True
    track_latency: bool = True
    audit_required: bool = True
    metrics: Optional[List[str]] = None


# ──────────────────────────────────────────────────────────────────────────
#  Business impact / governance / runtime (enterprise-automation &
#  workforce-skill rules — plan extension for the 559-rule catalog)
# ──────────────────────────────────────────────────────────────────────────


class BusinessImpact(BaseModel):
    """Qualitative cost/latency/reliability/security impact rating."""

    model_config = ConfigDict(extra="forbid")

    cost: str
    latency: str
    reliability: str
    security: str


class Governance(BaseModel):
    """Approval/audit/compliance metadata for a rule."""

    model_config = ConfigDict(extra="forbid")

    approval_required: bool
    audit_required: bool
    compliance_domain: List[str] = Field(default_factory=list)


class Runtime(BaseModel):
    """Evaluation mode and compatible rule-engine targets."""

    model_config = ConfigDict(extra="forbid")

    evaluation_mode: str
    compatible_engines: List[str] = Field(default_factory=list)


# ──────────────────────────────────────────────────────────────────────────
#  UniversalRule
# ──────────────────────────────────────────────────────────────────────────


class UniversalRule(BaseModel):
    """A single rule in the Universal Rule Format catalog."""

    model_config = ConfigDict(extra="forbid")

    universal_rule_id: str
    source_catalog: str
    source_rule_id: str
    name: str
    rule_type: Literal["token", "agent", "enterprise-automation", "workforce-skill"]
    provider: str
    enabled: bool = True
    priority: int
    severity: str
    category: str
    description: str
    condition: ConditionGroup
    then_actions: List[Action]
    else_actions: List[Action]
    remediation: List[RemediationItem]
    telemetry: Telemetry
    tags: List[str] = Field(default_factory=list)

    # ── Optional extended fidelity fields (enterprise-automation &
    #    workforce-skill rules carry these from the 559-rule source catalog) ──
    business_impact: Optional[BusinessImpact] = None
    governance: Optional[Governance] = None
    agent_scope: Optional[List[str]] = None
    runtime: Optional[Runtime] = None


class UniversalRuleCatalog(BaseModel):
    """Top-level container for ``universal_rules.json``."""

    model_config = ConfigDict(extra="forbid")

    version: str = "1.0"
    generated_from: str = "AIRulesEngineA rules_engine"
    rule_count: int
    rules: List[UniversalRule]


# ──────────────────────────────────────────────────────────────────────────
#  Severity → priority mapping (plan §3)
# ──────────────────────────────────────────────────────────────────────────

SEVERITY_PRIORITY: dict[str, int] = {
    "critical": 100,
    "warning": 70,
    "optimization": 40,
    "info": 10,
}
