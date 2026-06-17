"""Deterministic rules engine orchestration."""

from __future__ import annotations

import logging
from typing import Any

from rules_engine.core.result import EngineReport, RuleSetResult
from rules_engine.core.ruleset import BaseRuleSet

logger = logging.getLogger(__name__)


class RulesEngine:
    """Evaluate one or more registered rulesets against an arbitrary context."""

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self._rulesets: dict[str, BaseRuleSet] = {}

    def register_ruleset(self, ruleset: BaseRuleSet) -> "RulesEngine":
        key = ruleset.ruleset_id
        if key in self._rulesets:
            logger.warning("Replacing existing ruleset %r in engine %r", key, self.name)
        self._rulesets[key] = ruleset
        return self

    def register_rulesets(self, rulesets: list[BaseRuleSet]) -> "RulesEngine":
        for ruleset in rulesets:
            self.register_ruleset(ruleset)
        return self

    def unregister_ruleset(self, ruleset_id: str) -> None:
        self._rulesets.pop(ruleset_id, None)

    def evaluate(
        self,
        context: Any,
        *,
        ruleset_ids: list[str] | None = None,
        context_label: str = "",
    ) -> EngineReport:
        label = context_label or repr(context)
        report = EngineReport(context_summary=label)

        targets = (
            {key: value for key, value in self._rulesets.items() if key in ruleset_ids}
            if ruleset_ids
            else self._rulesets
        )

        for ruleset_id, ruleset in targets.items():
            try:
                report.results.append(ruleset.evaluate(context))
            except Exception as exc:
                logger.error(
                    "RuleSet %r raised an exception during evaluation: %s",
                    ruleset_id,
                    exc,
                    exc_info=True,
                )
                report.results.append(
                    RuleSetResult(
                        ruleset_id=ruleset_id,
                        ruleset_name=getattr(ruleset, "ruleset_name", ruleset_id),
                        provider=getattr(ruleset, "provider", "unknown"),
                        metadata={"error": str(exc), "error_type": type(exc).__name__},
                    )
                )

        return report

    def evaluate_single(self, context: Any, ruleset_id: str) -> RuleSetResult:
        if ruleset_id not in self._rulesets:
            raise KeyError(f"RuleSet {ruleset_id!r} is not registered in engine {self.name!r}.")
        return self._rulesets[ruleset_id].evaluate(context)

    @property
    def registered_ids(self) -> list[str]:
        return list(self._rulesets.keys())

    @property
    def total_rules(self) -> int:
        return sum(len(ruleset.rules) for ruleset in self._rulesets.values())

    def __repr__(self) -> str:
        return (
            f"RulesEngine(name={self.name!r}, "
            f"rulesets={self.registered_ids}, "
            f"total_rules={self.total_rules})"
        )

