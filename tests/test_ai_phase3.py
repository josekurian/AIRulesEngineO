import json
from types import SimpleNamespace

from rules_engine.ai import (
    AgentReport,
    AgentReportRequest,
    OpenAIResponsesAdapter,
    RuleEngineReportAgent,
    build_default_tool_registry,
)


class FakeResponses:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if not self._responses:
            raise AssertionError("No fake response queued")
        return self._responses.pop(0)


class FakeClient:
    def __init__(self, responses):
        self.responses = FakeResponses(responses)


def _function_call_response():
    return SimpleNamespace(
        id="resp_tool",
        output=[
            SimpleNamespace(
                type="function_call",
                call_id="call_1",
                name="evaluate_urf_catalog",
                arguments=json.dumps(
                    {
                        "facts": {"max_tokens_set": False},
                        "provider": "openai",
                        "rule_type": "token",
                        "tags": ["universal"],
                    }
                ),
            )
        ],
    )


def _final_response():
    return SimpleNamespace(
        id="resp_final",
        output_text=json.dumps(
            {
                "summary": {
                    "headline": "Token limits need attention",
                    "overall_risk": "high",
                    "total_findings": 1,
                },
                "findings": [
                    {
                        "rule_id": "TOK-U-001",
                        "title": "max_tokens not set",
                        "severity": "critical",
                        "category": "output-control",
                        "rationale": "The deterministic catalog reported a max token violation.",
                        "recommendation": "Set explicit max_tokens on every API call.",
                        "source": "deterministic",
                    }
                ],
                "next_steps": ["Set a provider-specific output budget."],
                "tool_calls": [],
            }
        ),
        output=[],
    )


def test_default_tool_registry_exposes_expected_tools():
    registry = build_default_tool_registry()
    names = {tool["name"] for tool in registry.schemas()}

    assert {
        "evaluate_urf_catalog",
        "list_rulesets",
        "search_rules",
        "explain_rule",
        "validate_catalog",
        "compare_catalog_versions",
        "recommend_remediation",
        "recommend_codex_tuning_parameters",
    } <= names


def test_evaluate_urf_catalog_tool_uses_runtime_catalog():
    registry = build_default_tool_registry()

    result = registry.call(
        "evaluate_urf_catalog",
        {
            "facts": {"max_tokens_set": False},
            "provider": "openai",
            "rule_type": "token",
            "tags": ["universal"],
        },
    )

    assert result["total_count"] > 0
    assert any(finding["source_rule_id"] == "TOK-U-001" for finding in result["findings"])


def test_search_explain_validate_and_remediation_tools():
    registry = build_default_tool_registry()

    search = registry.call("search_rules", {"query": "max_tokens", "limit": 2})
    assert search["total_matches"] >= 1

    rule_id = search["rules"][0]["universal_rule_id"]
    explained = registry.call("explain_rule", {"universal_rule_id": rule_id})
    remediation = registry.call("recommend_remediation", {"universal_rule_id": rule_id})
    validation = registry.call("validate_catalog", {})

    assert explained["universal_rule_id"] == rule_id
    assert remediation["remediation"]
    assert validation["ok"] is True


def test_codex_tuning_tool_recommends_cost_efficient_simple_settings():
    registry = build_default_tool_registry()

    result = registry.call(
        "recommend_codex_tuning_parameters",
        {
            "facts": {
                "task_complexity": "simple",
                "budget_priority": "minimize-cost",
                "expected_input_tokens": 2400,
                "tool_count": 3,
                "model_routing_policy_documented": True,
                "prompt_cache_key_configured": True,
                "cached_token_ratio": 0.5,
                "evals_completed": True,
                "tool_selection_logs_enabled": True,
            }
        },
    )

    settings = result["recommended_settings"]
    assert settings["api_surface"] == "responses"
    assert settings["model"] == "gpt-5.4-mini"
    assert settings["reasoning_effort"] == "low"
    assert settings["text_verbosity"] == "low"
    assert settings["prompt_cache_enabled"] is True
    assert settings["response_cache_enabled"] is False
    assert result["evaluation"]["total_count"] > 0


def test_codex_tuning_tool_escalates_complex_tool_heavy_work():
    registry = build_default_tool_registry()

    result = registry.call(
        "recommend_codex_tuning_parameters",
        {
            "facts": {
                "task_complexity": "complex",
                "tool_count": 40,
                "is_long_running": True,
                "requires_structured_output": True,
                "expected_input_tokens": 30000,
            },
            "budget_priority": "balanced",
        },
    )

    settings = result["recommended_settings"]
    assert settings["model"] == "gpt-5.5"
    assert settings["reasoning_effort"] == "medium"
    assert settings["tool_search_enabled"] is True
    assert settings["compaction_enabled"] is True
    assert settings["structured_outputs"] is True


def test_codex_tuning_tool_recommends_image_aligned_cost_controls():
    registry = build_default_tool_registry()

    result = registry.call(
        "recommend_codex_tuning_parameters",
        {
            "facts": {
                "task_complexity": "standard",
                "tool_count": 12,
                "is_multi_turn": True,
                "expected_input_tokens": 16000,
                "repeated_queries_expected": True,
                "rag_enabled": True,
                "async_batch_candidate": True,
                "mixed_complexity_queries": True,
            }
        },
    )

    settings = result["recommended_settings"]
    assert settings["conversation_summary_memory"] is True
    assert settings["response_cache_enabled"] is True
    assert settings["rag_relevance_filtering"] is True
    assert settings["batch_processing_enabled"] is True
    assert settings["query_classification_enabled"] is True


def test_responses_adapter_dispatches_function_calls_and_returns_final_text():
    fake_client = FakeClient([_function_call_response(), _final_response()])
    adapter = OpenAIResponsesAdapter(client=fake_client, model="gpt-5.5", reasoning_effort="low")

    result = adapter.run(
        input_text="Evaluate token usage",
        instructions="Use tools.",
        tools=build_default_tool_registry(),
        output_schema=AgentReport,
    )

    assert result.response_id == "resp_final"
    assert len(result.tool_calls) == 1
    assert result.tool_calls[0].tool == "evaluate_urf_catalog"
    assert json.loads(result.output_text)["summary"]["overall_risk"] == "high"

    first_call = fake_client.responses.calls[0]
    second_call = fake_client.responses.calls[1]
    assert first_call["model"] == "gpt-5.5"
    assert first_call["reasoning"] == {"effort": "low"}
    assert first_call["text"]["format"]["type"] == "json_schema"
    assert first_call["tools"]
    assert second_call["input"][0]["type"] == "function_call_output"


def test_report_agent_returns_structured_report_with_tool_trace():
    fake_client = FakeClient([_function_call_response(), _final_response()])
    adapter = OpenAIResponsesAdapter(client=fake_client, reasoning_effort="low")
    agent = RuleEngineReportAgent(adapter=adapter, tools=build_default_tool_registry())

    report = agent.run(
        AgentReportRequest(
            request_text="Check OpenAI token controls.",
            facts={"max_tokens_set": False},
            provider="openai",
            rule_type="token",
            tags=["universal"],
        )
    )

    assert report.summary.headline == "Token limits need attention"
    assert report.findings[0].source == "deterministic"
    assert len(report.tool_calls) == 1
    assert report.tool_calls[0].output["violation_count"] >= 1
