"""
Result types produced by the RulesEngine after evaluation.

Hierarchy:
  EngineReport
    └─ RuleSetResult  (one per registered RuleSet)
         └─ RuleViolation  (one per triggered Rule)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from rules_engine.core.rule import Severity, SEVERITY_WEIGHT, RuleAction


@dataclass
class RuleViolation:
    """A single triggered rule within a RuleSet evaluation."""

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
    """Aggregated result for one RuleSet."""

    ruleset_id: str
    ruleset_name: str
    provider: str
    violations: list[RuleViolation] = field(default_factory=list)
    passed_count: int = 0
    total_count: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)

    # ── Derived properties ────────────────────────────────────────────────────

    @property
    def violation_count(self) -> int:
        return len(self.violations)

    @property
    def score(self) -> float:
        """
        0–100 optimisation score. 100 = no violations.
        Deducted points are weighted by severity and capped at 0.
        """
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
        result: dict[str, list[RuleViolation]] = {}
        for v in self.violations:
            result.setdefault(v.category, []).append(v)
        return result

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
            "metadata": self.metadata,
        }

    def summary(self) -> str:
        lines = [
            f"[{self.ruleset_name}]  score={self.score}/100  "
            f"violations={self.violation_count}/{self.total_count}",
        ]
        for v in sorted(self.violations, key=lambda x: x.weight, reverse=True):
            lines.append(
                f"  [{v.severity.value.upper():12s}] [{v.rule_id}] {v.rule_name}"
            )
            lines.append(f"    → {v.action.recommendation}")
            if v.action.estimated_savings:
                lines.append(f"    ✦ Savings: {v.action.estimated_savings}")
        return "\n".join(lines)


@dataclass
class EngineReport:
    """Top-level report produced by RulesEngine.evaluate()."""

    context_summary: str
    results: list[RuleSetResult] = field(default_factory=list)

    @property
    def overall_score(self) -> float:
        if not self.results:
            return 100.0
        return round(sum(r.score for r in self.results) / len(self.results), 1)

    @property
    def total_violations(self) -> int:
        return sum(r.violation_count for r in self.results)

    @property
    def critical_violations(self) -> list[RuleViolation]:
        return [v for r in self.results for v in r.critical_violations]

    def get_result(self, ruleset_id: str) -> RuleSetResult | None:
        return next((r for r in self.results if r.ruleset_id == ruleset_id), None)

    def as_dict(self) -> dict[str, Any]:
        return {
            "context": self.context_summary,
            "overall_score": self.overall_score,
            "total_violations": self.total_violations,
            "rulesets": [r.as_dict() for r in self.results],
        }

    def summary(self) -> str:
        lines = [
            "═" * 70,
            f"  RULES ENGINE REPORT",
            f"  Context : {self.context_summary}",
            f"  Score   : {self.overall_score}/100",
            f"  Violations: {self.total_violations}",
            "═" * 70,
        ]
        for r in self.results:
            lines.append("")
            lines.append(r.summary())
        lines.append("")
        lines.append("═" * 70)
        return "\n".join(lines)
