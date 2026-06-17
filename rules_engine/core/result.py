"""Result objects produced by deterministic rule evaluation."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from rules_engine.core.rule import SEVERITY_WEIGHT, RuleAction, Severity


@dataclass
class RuleEvaluationError:
    """A condition error that was swallowed to keep evaluation non-crashing."""

    rule_id: str
    rule_name: str
    error_type: str
    message: str
    category: str = ""

    def as_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "error_type": self.error_type,
            "message": self.message,
            "category": self.category,
        }


@dataclass
class RuleViolation:
    """A single triggered rule within a ruleset evaluation."""

    rule_id: str
    rule_name: str
    severity: Severity
    category: str
    description: str
    action: RuleAction
    tags: list[str] = field(default_factory=list)

    @property
    def weight(self) -> int:
        return SEVERITY_WEIGHT[self.severity]

    def as_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "rule_name": self.rule_name,
            "severity": self.severity.value,
            "category": self.category,
            "description": self.description,
            "recommendation": self.action.recommendation,
            "estimated_savings": self.action.estimated_savings,
            "implementation_hint": self.action.implementation_hint,
            "documentation_url": self.action.documentation_url,
            "tags": self.tags,
        }


@dataclass
class RuleSetResult:
    """Aggregated result for one ruleset."""

    ruleset_id: str
    ruleset_name: str
    provider: str
    violations: list[RuleViolation] = field(default_factory=list)
    passed_count: int = 0
    total_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)
    errors: list[RuleEvaluationError] = field(default_factory=list)

    @property
    def violation_count(self) -> int:
        return len(self.violations)

    @property
    def error_count(self) -> int:
        return len(self.errors)

    @property
    def score(self) -> float:
        """0-100 optimization score. 100 means no violations."""
        if self.total_count == 0:
            return 100.0
        max_penalty = sum(SEVERITY_WEIGHT.values()) * self.total_count
        actual_penalty = sum(v.weight for v in self.violations)
        return max(0.0, round(100.0 - (actual_penalty / max_penalty) * 100, 1))

    @property
    def critical_violations(self) -> list[RuleViolation]:
        return [v for v in self.violations if v.severity == Severity.CRITICAL]

    @property
    def warning_violations(self) -> list[RuleViolation]:
        return [v for v in self.violations if v.severity == Severity.WARNING]

    def violations_by_category(self) -> dict[str, list[RuleViolation]]:
        grouped: dict[str, list[RuleViolation]] = {}
        for violation in self.violations:
            grouped.setdefault(violation.category, []).append(violation)
        return grouped

    def as_dict(self) -> dict[str, Any]:
        return {
            "ruleset_id": self.ruleset_id,
            "ruleset_name": self.ruleset_name,
            "provider": self.provider,
            "score": self.score,
            "passed": self.passed_count,
            "violations": self.violation_count,
            "total_rules": self.total_count,
            "violations_detail": [v.as_dict() for v in self.violations],
            "errors": [e.as_dict() for e in self.errors],
            "metadata": self.metadata,
        }

    def summary(self) -> str:
        lines = [
            f"[{self.ruleset_name}]  score={self.score}/100  "
            f"violations={self.violation_count}/{self.total_count}"
        ]
        if self.error_count:
            lines[0] += f"  errors={self.error_count}"

        for violation in sorted(self.violations, key=lambda item: item.weight, reverse=True):
            lines.append(
                f"  [{violation.severity.value.upper():12s}] "
                f"[{violation.rule_id}] {violation.rule_name}"
            )
            lines.append(f"    -> {violation.action.recommendation}")
            if violation.action.estimated_savings:
                lines.append(f"    Savings: {violation.action.estimated_savings}")

        return "\n".join(lines)


@dataclass
class EngineReport:
    """Top-level report produced by ``RulesEngine.evaluate``."""

    context_summary: str
    results: list[RuleSetResult] = field(default_factory=list)

    @property
    def overall_score(self) -> float:
        if not self.results:
            return 100.0
        return round(sum(result.score for result in self.results) / len(self.results), 1)

    @property
    def total_violations(self) -> int:
        return sum(result.violation_count for result in self.results)

    @property
    def total_errors(self) -> int:
        return sum(result.error_count for result in self.results)

    @property
    def critical_violations(self) -> list[RuleViolation]:
        return [v for result in self.results for v in result.critical_violations]

    def get_result(self, ruleset_id: str) -> RuleSetResult | None:
        return next((result for result in self.results if result.ruleset_id == ruleset_id), None)

    def as_dict(self) -> dict[str, Any]:
        return {
            "context": self.context_summary,
            "overall_score": self.overall_score,
            "total_violations": self.total_violations,
            "total_errors": self.total_errors,
            "rulesets": [result.as_dict() for result in self.results],
        }

    def summary(self) -> str:
        lines = [
            "=" * 70,
            "  RULES ENGINE REPORT",
            f"  Context : {self.context_summary}",
            f"  Score   : {self.overall_score}/100",
            f"  Violations: {self.total_violations}",
            f"  Errors: {self.total_errors}",
            "=" * 70,
        ]
        for result in self.results:
            lines.append("")
            lines.append(result.summary())
        lines.append("")
        lines.append("=" * 70)
        return "\n".join(lines)

