"""Rule primitives for the deterministic AIRulesEngineO runtime."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class Severity(str, Enum):
    """Severity levels ordered from highest to lowest operational impact."""

    CRITICAL = "critical"
    WARNING = "warning"
    OPTIMIZATION = "optimization"
    INFO = "info"


SEVERITY_WEIGHT: dict[Severity, int] = {
    Severity.CRITICAL: 40,
    Severity.WARNING: 20,
    Severity.OPTIMIZATION: 8,
    Severity.INFO: 2,
}


@dataclass(frozen=True)
class RuleAction:
    """Structured recommendation attached to a violated rule."""

    recommendation: str
    estimated_savings: str = ""
    implementation_hint: str = ""
    documentation_url: str = ""


@dataclass
class Rule:
    """A single deterministic rule.

    The condition returns True when the rule is violated. Runtime exceptions are
    treated as non-violations for compatibility with the original engine; callers
    that need audit detail can use ``evaluate_with_error``.
    """

    id: str
    name: str
    description: str
    severity: Severity
    category: str
    condition: Callable[[Any], bool]
    action: RuleAction
    tags: list[str] = field(default_factory=list)
    enabled: bool = True

    def evaluate(self, context: Any) -> bool:
        """Return True when this rule is violated for ``context``."""
        violated, _ = self.evaluate_with_error(context)
        return violated

    def evaluate_with_error(self, context: Any) -> tuple[bool, Exception | None]:
        """Evaluate the rule and return violation state plus any swallowed error."""
        if not self.enabled:
            return False, None
        try:
            return bool(self.condition(context)), None
        except Exception as exc:
            return False, exc

    def __repr__(self) -> str:
        return f"Rule(id={self.id!r}, severity={self.severity.value}, name={self.name!r})"

