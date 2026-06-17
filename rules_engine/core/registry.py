"""In-memory registry for deterministic ruleset classes."""

from __future__ import annotations

from typing import TYPE_CHECKING, Type

if TYPE_CHECKING:
    from rules_engine.core.ruleset import BaseRuleSet


class RuleSetRegistry:
    """Class-level registry of ruleset classes, instantiated on demand."""

    _registry: dict[str, Type["BaseRuleSet"]] = {}

    @classmethod
    def register(cls, ruleset_class: Type["BaseRuleSet"]) -> Type["BaseRuleSet"]:
        key = ruleset_class.ruleset_id
        if not key:
            raise ValueError(f"Cannot register {ruleset_class.__name__}: ruleset_id is empty.")
        cls._registry[key] = ruleset_class
        return ruleset_class

    @classmethod
    def unregister(cls, ruleset_id: str) -> None:
        cls._registry.pop(ruleset_id, None)

    @classmethod
    def clear(cls) -> None:
        cls._registry.clear()

    @classmethod
    def get(cls, ruleset_id: str) -> "BaseRuleSet":
        if ruleset_id not in cls._registry:
            raise KeyError(f"RuleSet {ruleset_id!r} not found. Available: {list(cls._registry)}")
        return cls._registry[ruleset_id]()

    @classmethod
    def get_class(cls, ruleset_id: str) -> Type["BaseRuleSet"]:
        if ruleset_id not in cls._registry:
            raise KeyError(ruleset_id)
        return cls._registry[ruleset_id]

    @classmethod
    def all(cls) -> list["BaseRuleSet"]:
        return [klass() for klass in cls._registry.values()]

    @classmethod
    def all_ids(cls) -> list[str]:
        return list(cls._registry.keys())

    @classmethod
    def all_for_provider(cls, provider: str) -> list["BaseRuleSet"]:
        provider_normalized = provider.lower()
        return [
            klass()
            for klass in cls._registry.values()
            if klass.provider.lower() in (provider_normalized, "*")
        ]

    @classmethod
    def all_for_type(cls, ruleset_type: str) -> list["BaseRuleSet"]:
        prefix = ruleset_type.lower() + "-"
        return [
            klass()
            for ruleset_id, klass in cls._registry.items()
            if ruleset_id.lower().startswith(prefix)
        ]

    @classmethod
    def all_for_tag(cls, tag: str) -> list["BaseRuleSet"]:
        result = []
        for klass in cls._registry.values():
            instance = klass()
            if any(tag in rule.tags for rule in instance.rules):
                result.append(instance)
        return result

    @classmethod
    def catalog(cls) -> str:
        if not cls._registry:
            return "Registry is empty."

        lines = [f"{'ID':<30} {'PROVIDER':<15} {'RULES':>5}  NAME"]
        lines.append("-" * 70)
        for ruleset_id, klass in sorted(cls._registry.items()):
            instance = klass()
            lines.append(
                f"{ruleset_id:<30} {klass.provider:<15} "
                f"{len(instance.rules):>5}  {klass.ruleset_name}"
            )
        return "\n".join(lines)

