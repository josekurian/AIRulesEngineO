"""
RuleSetRegistry — central catalog of all registered rule sets.

Rule sets are registered by their ruleset_id (string key).  The registry
supports filtering by provider, tag, and rule set type, making it easy to
compose multi-provider evaluation pipelines.

Usage::

    from rules_engine.core.registry import RuleSetRegistry
    from rules_engine.rulesets.token.providers.anthropic import AnthropicTokenRuleSet

    RuleSetRegistry.register(AnthropicTokenRuleSet)

    rs = RuleSetRegistry.get("token-anthropic")          # instance
    all_token = RuleSetRegistry.all_for_type("token")    # list[BaseRuleSet]
    all_anth  = RuleSetRegistry.all_for_provider("anthropic")
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Type

if TYPE_CHECKING:
    from rules_engine.core.ruleset import BaseRuleSet


class RuleSetRegistry:
    """
    Class-level registry. All rule set classes are stored here and
    instantiated on demand.
    """

    # { ruleset_id: RuleSet class }
    _registry: dict[str, Type[BaseRuleSet]] = {}

    # ── Registration ──────────────────────────────────────────────────────────

    @classmethod
    def register(cls, ruleset_class: Type[BaseRuleSet]) -> Type[BaseRuleSet]:
        """
        Register a RuleSet class.  Can be used as a decorator::

            @RuleSetRegistry.register
            class MyRuleSet(BaseRuleSet):
                ruleset_id = "my-ruleset"
                ...
        """
        key = ruleset_class.ruleset_id
        if not key:
            raise ValueError(
                f"Cannot register {ruleset_class.__name__}: ruleset_id is empty."
            )
        cls._registry[key] = ruleset_class
        return ruleset_class

    @classmethod
    def unregister(cls, ruleset_id: str) -> None:
        cls._registry.pop(ruleset_id, None)

    # ── Retrieval ─────────────────────────────────────────────────────────────

    @classmethod
    def get(cls, ruleset_id: str) -> "BaseRuleSet":
        """Return a new instance of the registered rule set."""
        if ruleset_id not in cls._registry:
            raise KeyError(
                f"RuleSet {ruleset_id!r} not found. "
                f"Available: {list(cls._registry)}"
            )
        return cls._registry[ruleset_id]()

    @classmethod
    def get_class(cls, ruleset_id: str) -> "Type[BaseRuleSet]":
        if ruleset_id not in cls._registry:
            raise KeyError(ruleset_id)
        return cls._registry[ruleset_id]

    @classmethod
    def all(cls) -> list["BaseRuleSet"]:
        """Instantiate and return all registered rule sets."""
        return [klass() for klass in cls._registry.values()]

    @classmethod
    def all_ids(cls) -> list[str]:
        return list(cls._registry.keys())

    # ── Filtering ─────────────────────────────────────────────────────────────

    @classmethod
    def all_for_provider(cls, provider: str) -> list["BaseRuleSet"]:
        """Return all rule sets matching a provider name (case-insensitive)."""
        p = provider.lower()
        return [
            klass()
            for klass in cls._registry.values()
            if klass.provider.lower() in (p, "*")
        ]

    @classmethod
    def all_for_type(cls, ruleset_type: str) -> list["BaseRuleSet"]:
        """
        Return all rule sets whose ``ruleset_id`` starts with *ruleset_type*.
        Convention: ruleset_id = "{type}-{provider}", e.g. "token-anthropic".
        """
        prefix = ruleset_type.lower() + "-"
        return [
            klass()
            for rid, klass in cls._registry.items()
            if rid.lower().startswith(prefix)
        ]

    @classmethod
    def all_for_tag(cls, tag: str) -> list["BaseRuleSet"]:
        """Return all rule sets that contain at least one rule with *tag*."""
        result = []
        for klass in cls._registry.values():
            instance = klass()
            if any(tag in rule.tags for rule in instance.rules):
                result.append(instance)
        return result

    # ── Inspection ────────────────────────────────────────────────────────────

    @classmethod
    def catalog(cls) -> str:
        if not cls._registry:
            return "Registry is empty."
        lines = [f"{'ID':<30} {'PROVIDER':<15} {'RULES':>5}  NAME"]
        lines.append("─" * 70)
        for rid, klass in sorted(cls._registry.items()):
            instance = klass()
            lines.append(
                f"{rid:<30} {klass.provider:<15} {len(instance.rules):>5}  {klass.ruleset_name}"
            )
        return "\n".join(lines)
