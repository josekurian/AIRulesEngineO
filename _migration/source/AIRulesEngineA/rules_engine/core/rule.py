"""
Rule — the atomic unit of the RulesEngine.

A Rule binds:
  • a unique id + human-readable name/description
  • a severity level (critical → info)
  • a condition callable that accepts a context and returns bool (True = violated)
  • an action block with recommendation, estimated savings, and implementation hint
  • optional tags for filtering
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable


class Severity(str, Enum):
    """Severity levels — ordered from highest to lowest impact."""

    CRITICAL = "critical"      # Must fix; likely causing significant waste or errors
    WARNING = "warning"        # Should fix; meaningful savings available
    OPTIMIZATION = "optimization"  # Nice to have; incremental improvement
    INFO = "info"              # Informational; no action required


# Map severity → numeric weight for scoring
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
    estimated_savings: str = ""          # e.g. "30-50% on input tokens"
    implementation_hint: str = ""        # Short code/config snippet or step
    documentation_url: str = ""          # Link to provider docs


@dataclass
class Rule:
    """
    A single evaluatable rule.

    Type parameter C is the context type accepted by ``condition``.
    The ``condition`` callable should return **True when the rule is violated**.

    Example::

        Rule(
            id="ANTH-001",
            name="Prompt caching not enabled",
            description="Reusable system prompts are being re-billed on every request.",
            severity=Severity.CRITICAL,
            category="caching",
            condition=lambda ctx: not ctx.prompt_caching_enabled,
            action=RuleAction(
                recommendation="Enable cache_control markers on your system prompt.",
                estimated_savings="50–90% on cached input tokens",
            ),
            tags=["caching", "cost"],
        )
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
        """Return True if this rule is violated for *context*."""
        if not self.enabled:
            return False
        try:
            return bool(self.condition(context))
        except Exception:
            # Never crash the engine due to a bad rule condition
            return False

    def __repr__(self) -> str:
        return f"Rule(id={self.id!r}, severity={self.severity.value}, name={self.name!r})"
