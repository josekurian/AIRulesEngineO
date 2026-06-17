"""EnterpriseAutomationContext — evaluation context for the Enterprise Agentic
Automation Governance rule set (EAUTO-001..100 / URF-0360..0459).

Source catalog: "100 Enterprise Agentic Automation Rules" (AI Roles & Rules
Matrix 2026). Every rule in this domain shares the same condition shape::

    automation.enabled == true
    AND enterprise.rule_{NNN:03d}.condition_detected == true

``automation_enabled`` maps to the first fact; ``triggered_rules`` is the set
of per-rule condition flags (``"rule_001"`` .. ``"rule_100"``) that are
currently "detected" for the second fact.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class EnterpriseAutomationContext:
    """Configuration/runtime context for enterprise agentic automation governance.

    Pass realistic production values for the most actionable findings.
    """

    # ── Automation gate ──────────────────────────────────────────────────────
    automation_enabled: bool = False  # automation.enabled

    # ── Per-rule condition flags ────────────────────────────────────────────
    # Set of "rule_NNN" identifiers (NNN = "001".."100") whose
    # enterprise.rule_NNN.condition_detected fact currently evaluates True.
    triggered_rules: set[str] = field(default_factory=set)

    # ── Misc ─────────────────────────────────────────────────────────────────
    metadata: dict[str, Any] = field(default_factory=dict)

    # ── Helpers ──────────────────────────────────────────────────────────────
    def is_triggered(self, rule_index: int) -> bool:
        """True if ``enterprise.rule_{rule_index:03d}.condition_detected`` is set."""
        return f"rule_{rule_index:03d}" in self.triggered_rules

    def __str__(self) -> str:
        return (
            f"EnterpriseAutomationContext(automation_enabled={self.automation_enabled}, "
            f"triggered_rules={len(self.triggered_rules)})"
        )
