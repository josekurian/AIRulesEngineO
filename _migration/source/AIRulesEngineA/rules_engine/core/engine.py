"""
RulesEngine — orchestrates evaluation of one or more rule sets against a context.

Design goals:
  • Provider-agnostic: accepts any context type; delegates to registered rule sets
  • Composable: mix token rules, safety rules, compliance rules freely
  • Non-crashing: evaluation errors are caught per rule set; others still run
  • Extensible: add new rule set types without touching the engine
"""

from __future__ import annotations

import logging
from typing import Any

from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.core.result import EngineReport, RuleSetResult

logger = logging.getLogger(__name__)


class RulesEngine:
    """
    Core evaluation engine.

    Instantiate, register one or more rule sets, then call ``.evaluate(context)``.

    Example::

        engine = RulesEngine(name="my-pipeline")
        engine.register_ruleset(AnthropicTokenRuleSet())
        engine.register_ruleset(OpenAITokenRuleSet())

        report = engine.evaluate(ctx)
        print(report.summary())
    """

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self._rulesets: dict[str, BaseRuleSet] = {}

    # ── Registration ──────────────────────────────────────────────────────────

    def register_ruleset(self, ruleset: BaseRuleSet) -> "RulesEngine":
        """Register a rule set instance.  Returns self for chaining."""
        key = ruleset.ruleset_id
        if key in self._rulesets:
            logger.warning("Replacing existing ruleset %r in engine %r", key, self.name)
        self._rulesets[key] = ruleset
        logger.debug("Registered ruleset %r in engine %r", key, self.name)
        return self

    def register_rulesets(self, rulesets: list[BaseRuleSet]) -> "RulesEngine":
        for rs in rulesets:
            self.register_ruleset(rs)
        return self

    def unregister_ruleset(self, ruleset_id: str) -> None:
        self._rulesets.pop(ruleset_id, None)

    # ── Evaluation ────────────────────────────────────────────────────────────

    def evaluate(
        self,
        context: Any,
        *,
        ruleset_ids: list[str] | None = None,
        context_label: str = "",
    ) -> EngineReport:
        """
        Evaluate *context* against all (or a subset of) registered rule sets.

        Args:
            context:       Any context object; passed as-is to each rule set.
            ruleset_ids:   Optional filter — evaluate only these rule set IDs.
            context_label: Human-readable label for the report header.

        Returns:
            EngineReport with per-rule-set results.
        """
        label = context_label or repr(context)
        report = EngineReport(context_summary=label)

        targets = (
            {k: v for k, v in self._rulesets.items() if k in ruleset_ids}
            if ruleset_ids
            else self._rulesets
        )

        for rs_id, ruleset in targets.items():
            try:
                result: RuleSetResult = ruleset.evaluate(context)
                report.results.append(result)
            except Exception as exc:
                logger.error(
                    "RuleSet %r raised an exception during evaluation: %s",
                    rs_id,
                    exc,
                    exc_info=True,
                )
                # Add a placeholder result so callers know the set ran
                report.results.append(
                    RuleSetResult(
                        ruleset_id=rs_id,
                        ruleset_name=getattr(ruleset, "ruleset_name", rs_id),
                        provider=getattr(ruleset, "provider", "unknown"),
                        metadata={"error": str(exc)},
                    )
                )

        return report

    def evaluate_single(self, context: Any, ruleset_id: str) -> RuleSetResult:
        """Evaluate a single registered rule set and return its result directly."""
        if ruleset_id not in self._rulesets:
            raise KeyError(f"RuleSet {ruleset_id!r} is not registered in engine {self.name!r}.")
        return self._rulesets[ruleset_id].evaluate(context)

    # ── Inspection ────────────────────────────────────────────────────────────

    @property
    def registered_ids(self) -> list[str]:
        return list(self._rulesets.keys())

    @property
    def total_rules(self) -> int:
        return sum(len(rs.rules) for rs in self._rulesets.values())

    def __repr__(self) -> str:
        return (
            f"RulesEngine(name={self.name!r}, "
            f"rulesets={self.registered_ids}, "
            f"total_rules={self.total_rules})"
        )
