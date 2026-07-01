"""Local function tools exposed to OpenAI Responses API workflows."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from rules_engine.catalogs.urf import URFCatalog, diff_catalogs, evaluate, validate_catalog_file
from rules_engine.catalogs.urf.catalog import DEFAULT_CATALOG_PATH
from rules_engine.core.registry import RuleSetRegistry


ToolHandler = Callable[[dict[str, Any]], dict[str, Any]]


@dataclass(frozen=True)
class ToolSpec:
    """Local tool definition plus OpenAI function-tool schema."""

    name: str
    description: str
    parameters: dict[str, Any]
    handler: ToolHandler

    def as_openai_tool(self) -> dict[str, Any]:
        return {
            "type": "function",
            "name": self.name,
            "description": self.description,
            "parameters": self.parameters,
        }


class ToolRegistry:
    """Name-addressable registry for local function tools."""

    def __init__(self, tools: list[ToolSpec] | None = None):
        self._tools: dict[str, ToolSpec] = {}
        for tool in tools or []:
            self.register(tool)

    def register(self, tool: ToolSpec) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> ToolSpec:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def schemas(self) -> list[dict[str, Any]]:
        return [tool.as_openai_tool() for tool in self._tools.values()]

    def call(self, name: str, tool_input: dict[str, Any]) -> dict[str, Any]:
        try:
            return self.get(name).handler(tool_input)
        except Exception as exc:
            return {"error": f"{type(exc).__name__}: {exc}"}


def build_default_tool_registry(catalog_path: str | Path | None = None) -> ToolRegistry:
    """Build the default local tool surface for Phase 3 reports."""
    path = Path(catalog_path) if catalog_path is not None else DEFAULT_CATALOG_PATH
    return ToolRegistry(
        [
            ToolSpec(
                name="evaluate_urf_catalog",
                description=(
                    "Evaluate the executable URF rule catalog against supplied facts. "
                    "Use this before making claims about rule violations."
                ),
                parameters={
                    "type": "object",
                    "properties": {
                        "facts": {"type": "object", "description": "Flat fact dictionary."},
                        "provider": {"type": "string"},
                        "rule_type": {"type": "string"},
                        "severity": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["facts"],
                    "additionalProperties": False,
                },
                handler=lambda payload: _evaluate_urf_catalog(payload, path),
            ),
            ToolSpec(
                name="list_rulesets",
                description="List registered deterministic Python rulesets and URF catalog statistics.",
                parameters={"type": "object", "properties": {}, "additionalProperties": False},
                handler=lambda _payload: _list_rulesets(path),
            ),
            ToolSpec(
                name="search_rules",
                description="Search executable URF rules by text, provider, type, severity, category, or tags.",
                parameters={
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "provider": {"type": "string"},
                        "rule_type": {"type": "string"},
                        "severity": {"type": "string"},
                        "category": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 50},
                    },
                    "additionalProperties": False,
                },
                handler=lambda payload: _search_rules(payload, path),
            ),
            ToolSpec(
                name="explain_rule",
                description="Return full executable metadata for one URF rule ID.",
                parameters={
                    "type": "object",
                    "properties": {"universal_rule_id": {"type": "string"}},
                    "required": ["universal_rule_id"],
                    "additionalProperties": False,
                },
                handler=lambda payload: _explain_rule(payload, path),
            ),
            ToolSpec(
                name="validate_catalog",
                description="Validate a URF catalog file. Defaults to the runtime catalog.",
                parameters={
                    "type": "object",
                    "properties": {"catalog_path": {"type": "string"}},
                    "additionalProperties": False,
                },
                handler=lambda payload: _validate_catalog(payload, path),
            ),
            ToolSpec(
                name="compare_catalog_versions",
                description="Compare two URF catalog files and report added, removed, and changed rules.",
                parameters={
                    "type": "object",
                    "properties": {
                        "before_path": {"type": "string"},
                        "after_path": {"type": "string"},
                    },
                    "required": ["before_path", "after_path"],
                    "additionalProperties": False,
                },
                handler=_compare_catalog_versions,
            ),
            ToolSpec(
                name="recommend_remediation",
                description="Return deterministic remediation details for one URF rule ID.",
                parameters={
                    "type": "object",
                    "properties": {"universal_rule_id": {"type": "string"}},
                    "required": ["universal_rule_id"],
                    "additionalProperties": False,
                },
                handler=lambda payload: _recommend_remediation(payload, path),
            ),
            ToolSpec(
                name="recommend_codex_tuning_parameters",
                description=(
                    "Evaluate OpenAITuning rules and return deterministic Codex/OpenAI "
                    "coding-agent settings for model routing, reasoning effort, verbosity, "
                    "prompt caching, tool search, compaction, token budgets, and telemetry."
                ),
                parameters={
                    "type": "object",
                    "properties": {
                        "facts": {
                            "type": "object",
                            "description": "Coding-agent workload, governance, telemetry, and environment facts.",
                        },
                        "task_complexity": {
                            "type": "string",
                            "enum": ["simple", "standard", "complex", "security-review", "deep-research", "long-running"],
                        },
                        "latency_sensitive": {"type": "boolean"},
                        "high_risk_environment": {"type": "boolean"},
                        "budget_priority": {
                            "type": "string",
                            "enum": ["minimize-cost", "balanced", "maximize-quality"],
                        },
                    },
                    "required": ["facts"],
                    "additionalProperties": False,
                },
                handler=lambda payload: _recommend_codex_tuning_parameters(payload, path),
            ),
        ]
    )


def _evaluate_urf_catalog(payload: dict[str, Any], catalog_path: Path) -> dict[str, Any]:
    catalog = URFCatalog.load(catalog_path)
    result = evaluate(
        catalog,
        payload.get("facts", {}),
        provider=payload.get("provider"),
        rule_type=payload.get("rule_type"),
        severity=payload.get("severity"),
        tags=payload.get("tags"),
    )
    return result.as_dict()


def _list_rulesets(catalog_path: Path) -> dict[str, Any]:
    catalog = URFCatalog.load(catalog_path)
    return {
        "deterministic_ruleset_ids": RuleSetRegistry.all_ids(),
        "urf_catalog": catalog.stats().as_dict(),
    }


def _search_rules(payload: dict[str, Any], catalog_path: Path) -> dict[str, Any]:
    catalog = URFCatalog.load(catalog_path)
    limit = int(payload.get("limit") or 10)
    query = (payload.get("query") or "").lower().strip()
    rules = catalog.filter(
        provider=payload.get("provider"),
        rule_type=payload.get("rule_type"),
        severity=payload.get("severity"),
        category=payload.get("category"),
        tags=payload.get("tags"),
    )

    if query:
        rules = [
            rule
            for rule in rules
            if query in " ".join(
                [
                    rule.universal_rule_id,
                    rule.source_rule_id,
                    rule.name,
                    rule.description,
                    rule.category,
                    " ".join(rule.tags),
                ]
            ).lower()
        ]

    return {
        "count": min(len(rules), limit),
        "total_matches": len(rules),
        "rules": [_compact_rule(rule) for rule in rules[:limit]],
    }


def _explain_rule(payload: dict[str, Any], catalog_path: Path) -> dict[str, Any]:
    catalog = URFCatalog.load(catalog_path)
    rule = catalog.get(payload["universal_rule_id"])
    if rule is None:
        return {"error": f"Rule {payload['universal_rule_id']!r} not found"}
    return rule.model_dump(mode="json")


def _validate_catalog(payload: dict[str, Any], default_catalog_path: Path) -> dict[str, Any]:
    path = Path(payload["catalog_path"]) if payload.get("catalog_path") else default_catalog_path
    ok, errors = validate_catalog_file(path)
    return {"ok": ok, "errors": errors, "path": str(path)}


def _compare_catalog_versions(payload: dict[str, Any]) -> dict[str, Any]:
    before = URFCatalog.load(payload["before_path"])
    after = URFCatalog.load(payload["after_path"])
    return diff_catalogs(before, after).as_dict()


def _recommend_remediation(payload: dict[str, Any], catalog_path: Path) -> dict[str, Any]:
    catalog = URFCatalog.load(catalog_path)
    rule = catalog.get(payload["universal_rule_id"])
    if rule is None:
        return {"error": f"Rule {payload['universal_rule_id']!r} not found"}
    return {
        "universal_rule_id": rule.universal_rule_id,
        "source_rule_id": rule.source_rule_id,
        "name": rule.name,
        "severity": rule.severity,
        "remediation": [item.model_dump(mode="json") for item in rule.remediation],
    }


def _recommend_codex_tuning_parameters(payload: dict[str, Any], catalog_path: Path) -> dict[str, Any]:
    facts = dict(payload.get("facts") or {})
    if payload.get("task_complexity"):
        facts.setdefault("task_complexity", payload["task_complexity"])
    if "latency_sensitive" in payload:
        facts.setdefault("is_latency_sensitive", bool(payload["latency_sensitive"]))
    if "high_risk_environment" in payload:
        facts.setdefault("high_risk_environment", bool(payload["high_risk_environment"]))
    if payload.get("budget_priority"):
        facts.setdefault("budget_priority", payload["budget_priority"])

    catalog = URFCatalog.load(catalog_path)
    evaluation = evaluate(catalog, facts, provider="openai", rule_type="openai-tuning")
    settings = _codex_tuning_settings(facts)

    return {
        "recommended_settings": settings,
        "evaluation": evaluation.as_dict(),
        "required_controls": [
            "Run OpenAITuning evaluation before starting coding-agent work.",
            "Track input tokens, output tokens, reasoning tokens, cached tokens, latency, and cost per accepted change.",
            "Use eval or canary evidence before raising reasoning effort or moving simple work to premium models.",
        ],
        "applied_policy": (
            "Use the lowest-cost model and reasoning level that passes quality gates; "
            "escalate to GPT-5.5 for complex, tool-heavy, long-running, or high-risk coding tasks."
        ),
        "official_guidance_basis": [
            "latest-model: gpt-5.5 for complex coding and tool-heavy agent work",
            "Responses API for reasoning, tool-calling, and multi-turn workflows",
            "reasoning.effort low/medium/high/xhigh tuned by eval evidence",
            "text.verbosity low for concise coding-agent output",
            "prompt caching, tool search, hosted tools, structured outputs, and compaction for efficiency",
        ],
    }


def _codex_tuning_settings(facts: dict[str, Any]) -> dict[str, Any]:
    complexity = str(facts.get("task_complexity") or "standard")
    budget_priority = str(facts.get("budget_priority") or "balanced")
    tool_count = _safe_int(facts.get("tool_count"))
    expected_input_tokens = _safe_int(facts.get("expected_input_tokens"))
    high_risk = bool(facts.get("high_risk_environment") or facts.get("handles_regulated_data"))
    latency_sensitive = bool(facts.get("is_latency_sensitive"))
    long_running = bool(facts.get("is_long_running") or complexity == "long-running")
    tool_heavy = bool(facts.get("is_tool_heavy") or tool_count >= 20)
    structured_output = bool(facts.get("requires_structured_output") or facts.get("schema_required"))
    repeated_queries = bool(facts.get("repeated_queries_expected") or facts.get("repeated_static_context"))
    rag_enabled = bool(facts.get("rag_enabled") or facts.get("needs_grounding"))
    async_batch_candidate = bool(facts.get("async_batch_candidate") or facts.get("batch_candidate"))
    mixed_complexity_queries = bool(facts.get("mixed_complexity_queries") or tool_count >= 10)

    simple_work = complexity in {"simple", "standard"} and not high_risk and not long_running and not tool_heavy
    if budget_priority == "maximize-quality" or high_risk or complexity in {"security-review", "deep-research"}:
        model = "gpt-5.5"
        reasoning_effort = "high"
    elif complexity in {"complex", "long-running"} or tool_heavy:
        model = "gpt-5.5"
        reasoning_effort = "medium"
    elif budget_priority == "minimize-cost" or latency_sensitive or simple_work:
        model = "gpt-5.4-mini"
        reasoning_effort = "low"
    else:
        model = "gpt-5.5"
        reasoning_effort = "low"

    if facts.get("eval_justifies_xhigh") and complexity in {"deep-research", "long-running"}:
        model = "gpt-5.5"
        reasoning_effort = "xhigh"
    elif facts.get("eval_quality_gain_pct") is not None and _safe_float(facts.get("eval_quality_gain_pct")) < 3:
        if reasoning_effort in {"high", "xhigh"} and not high_risk:
            reasoning_effort = "medium"

    max_output_tokens = 1200
    if complexity in {"complex", "security-review"}:
        max_output_tokens = 2500
    if complexity in {"deep-research", "long-running"}:
        max_output_tokens = 4000
    if facts.get("max_output_tokens"):
        max_output_tokens = min(_safe_int(facts.get("max_output_tokens")), max_output_tokens)

    prompt_cache_enabled = expected_input_tokens >= 1024 or bool(facts.get("repeated_static_context"))
    response_cache_enabled = repeated_queries and not high_risk
    conversation_summary_memory = long_running or bool(facts.get("is_multi_turn")) or expected_input_tokens >= 12000
    batch_processing_enabled = async_batch_candidate and not latency_sensitive
    query_classification_enabled = mixed_complexity_queries or rag_enabled or tool_heavy
    return {
        "api_surface": "responses",
        "model": model,
        "reasoning_effort": reasoning_effort,
        "text_verbosity": "low",
        "max_output_tokens": max_output_tokens,
        "prompt_cache_enabled": prompt_cache_enabled,
        "prompt_cache_key": f"airulesengineo-codex-{model}" if prompt_cache_enabled else None,
        "prompt_layout": "static instructions and reusable repository context first; dynamic user request last",
        "conversation_summary_memory": conversation_summary_memory,
        "response_cache_enabled": response_cache_enabled,
        "rag_relevance_filtering": rag_enabled,
        "batch_processing_enabled": batch_processing_enabled,
        "query_classification_enabled": query_classification_enabled,
        "structured_outputs": structured_output,
        "tool_search_enabled": tool_count >= 20,
        "hosted_tools_preferred": bool(facts.get("needs_web_search") or facts.get("needs_file_search") or facts.get("needs_code_interpreter")),
        "compaction_enabled": long_running or expected_input_tokens >= 24000,
        "preserve_response_phase": True,
        "use_previous_response_id": True,
        "telemetry_required": [
            "input_tokens",
            "output_tokens",
            "reasoning_tokens",
            "cached_tokens",
            "latency_ms",
            "estimated_cost",
            "accepted_change_count",
            "eval_pass_rate",
        ],
    }


def _safe_int(value: Any) -> int:
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _safe_float(value: Any) -> float:
    try:
        return float(value or 0)
    except (TypeError, ValueError):
        return 0.0


def _compact_rule(rule) -> dict[str, Any]:
    return {
        "universal_rule_id": rule.universal_rule_id,
        "source_rule_id": rule.source_rule_id,
        "name": rule.name,
        "rule_type": rule.rule_type,
        "provider": rule.provider,
        "severity": rule.severity,
        "category": rule.category,
        "priority": rule.priority,
        "tags": rule.tags,
    }
