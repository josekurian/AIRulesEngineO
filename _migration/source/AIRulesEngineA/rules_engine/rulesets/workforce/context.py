"""WorkforceSkillContext — evaluation context for the AI Workforce Skill
Readiness rule set (WRK-001..100 / URF-0460..0559).

Source catalog: "AI Roles Skills Matrix 2026". Every rule in this domain
shares the same condition shape::

    employee.role == "<Role>"
    AND employee.skills.<skill_key> < <threshold>

i.e. an employee/candidate assigned to a given AI role must have at least a
``threshold`` competency score (0-3) for a given skill, or the rule fires a
training/certification/restriction recommendation.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkforceSkillContext:
    """Configuration/runtime context for AI workforce skill-readiness checks.

    Pass realistic employee/candidate values for the most actionable findings.
    """

    # ── Identity ─────────────────────────────────────────────────────────────
    role: str = ""  # employee.role, e.g. "ML Engineer", "AI Architect"

    # ── Skills matrix ────────────────────────────────────────────────────────
    # employee.skills.<skill_key> -> competency score (0-3).
    # 3 = critical, 2 = important, 1 = nice-to-have, 0 = low priority / absent.
    skills: dict[str, int] = field(default_factory=dict)

    # ── Additional facts referenced by the source catalog ───────────────────
    certification_status: str = "none"   # employee.certification_status
    project_risk_level: str = "low"      # project.risk_level

    # ── Misc ─────────────────────────────────────────────────────────────────
    metadata: dict[str, Any] = field(default_factory=dict)

    # ── Helpers ──────────────────────────────────────────────────────────────
    def skill_score(self, skill_key: str) -> int:
        """Competency score for ``skill_key`` (0 if not present)."""
        return self.skills.get(skill_key, 0)

    def __str__(self) -> str:
        return (
            f"WorkforceSkillContext(role={self.role!r}, "
            f"skills={len(self.skills)}, "
            f"certification_status={self.certification_status!r})"
        )
