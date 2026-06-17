"""Pydantic schema models for the Universal Rule Format."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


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

URFOperator = Literal[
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

RuleType = Literal[
    "token",
    "agent",
    "enterprise-automation",
    "workforce-skill",
    "openai-tuning",
    "security-tuning",
]


class ConditionLeaf(BaseModel):
    """A single fact comparison."""

    model_config = ConfigDict(extra="forbid")

    fact: str
    operator: URFOperator
    value: Any = None


class ConditionGroup(BaseModel):
    """A recursive all/any condition group."""

    model_config = ConfigDict(extra="forbid")

    all: list["ConditionItem"] | None = None
    any: list["ConditionItem"] | None = None

    @model_validator(mode="after")
    def validate_single_group_type(self) -> "ConditionGroup":
        if self.all is not None and self.any is not None:
            raise ValueError("ConditionGroup must set only one of 'all' or 'any'")
        return self


ConditionItem = ConditionLeaf | ConditionGroup
ConditionGroup.model_rebuild()


class Action(BaseModel):
    """An action emitted by THEN or ELSE evaluation branches."""

    model_config = ConfigDict(extra="allow")

    type: str
    severity: str | None = None
    message: str | None = None
    action: str | None = None
    tags: list[str] | None = None


class RemediationItem(BaseModel):
    """Remediation text and implementation details."""

    model_config = ConfigDict(extra="forbid")

    recommendation: str
    estimated_savings: str = ""
    implementation_hint: str = ""
    documentation_url: str = ""


class Telemetry(BaseModel):
    """Telemetry flags attached to a URF rule."""

    model_config = ConfigDict(extra="forbid")

    emit_finding: bool = True
    log_decision: bool = True
    track_cost: bool = True
    track_latency: bool = True
    audit_required: bool = True
    metrics: list[str] | None = None


class BusinessImpact(BaseModel):
    """Qualitative business impact metadata."""

    model_config = ConfigDict(extra="forbid")

    cost: str
    latency: str
    reliability: str
    security: str


class Governance(BaseModel):
    """Approval and compliance metadata."""

    model_config = ConfigDict(extra="forbid")

    approval_required: bool
    audit_required: bool
    compliance_domain: list[str] = Field(default_factory=list)


class Runtime(BaseModel):
    """Compatible runtime metadata."""

    model_config = ConfigDict(extra="forbid")

    evaluation_mode: str
    compatible_engines: list[str] = Field(default_factory=list)


class UniversalRule(BaseModel):
    """A single executable Universal Rule Format rule."""

    model_config = ConfigDict(extra="forbid")

    universal_rule_id: str
    source_catalog: str
    source_rule_id: str
    name: str
    rule_type: RuleType
    provider: str
    enabled: bool = True
    priority: int
    severity: str
    category: str
    description: str
    condition: ConditionGroup
    then_actions: list[Action]
    else_actions: list[Action]
    remediation: list[RemediationItem]
    telemetry: Telemetry
    tags: list[str] = Field(default_factory=list)
    business_impact: BusinessImpact | None = None
    governance: Governance | None = None
    agent_scope: list[str] | None = None
    runtime: Runtime | None = None

    @field_validator("severity")
    @classmethod
    def validate_severity(cls, value: str) -> str:
        allowed = {"critical", "warning", "optimization", "info"}
        if value not in allowed:
            raise ValueError(f"Unsupported severity {value!r}; expected one of {sorted(allowed)}")
        return value


class UniversalRuleCatalog(BaseModel):
    """Top-level executable URF catalog."""

    model_config = ConfigDict(extra="forbid")

    version: str = "1.0"
    generated_from: str = "AIRulesEngineO"
    rule_count: int
    rules: list[UniversalRule]

    @model_validator(mode="after")
    def validate_catalog_integrity(self) -> "UniversalRuleCatalog":
        if self.rule_count != len(self.rules):
            raise ValueError(f"rule_count={self.rule_count} does not match rules={len(self.rules)}")

        universal_ids = [rule.universal_rule_id for rule in self.rules]
        if len(universal_ids) != len(set(universal_ids)):
            raise ValueError("Catalog contains duplicate universal_rule_id values")

        return self
