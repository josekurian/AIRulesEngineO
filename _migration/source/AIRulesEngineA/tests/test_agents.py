"""Tests for the multi-agent (Supervisor + specialists) layer.

These tests never call the real Anthropic API. Instead they inject a
``FakeClient`` whose ``messages.create()`` returns pre-scripted responses,
built from ``types.SimpleNamespace`` to mimic the shape of the Anthropic SDK's
``Message``/``ContentBlock`` objects (``.content``, ``.type``, ``.text``,
``.name``, ``.input``, ``.id``).

Run: cd /Users/josekurian/AnthropicTemplate/AIRulesEngineA && python -m pytest tests/test_agents.py -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from rules_engine.agents import (
    BaseAgent, ToolSpec, AgentRunResult,
    SupervisorAgent, TokenOptimizationAgent, AgentTuningAgent,
    EnterpriseAutomationAgent, WorkforceSkillAgent,
)
import api.main as api_main
from api.main import app


# ══════════════════════════════════════════════════════════════════════════════
#  Fake Anthropic client
# ══════════════════════════════════════════════════════════════════════════════

def text_block(text: str) -> SimpleNamespace:
    return SimpleNamespace(type="text", text=text)


def tool_use_block(name: str, tool_input: dict, block_id: str = "toolu_1") -> SimpleNamespace:
    return SimpleNamespace(type="tool_use", name=name, input=tool_input, id=block_id)


class FakeMessages:
    """Returns scripted ``response`` objects in order, one per ``.create()`` call."""

    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if not self.responses:
            raise AssertionError("FakeMessages.create called more times than scripted")
        return self.responses.pop(0)


class FakeClient:
    def __init__(self, responses):
        self.messages = FakeMessages(responses)


def fake_response(*blocks) -> SimpleNamespace:
    return SimpleNamespace(content=list(blocks))


# ══════════════════════════════════════════════════════════════════════════════
#  BaseAgent / tool dispatch
# ══════════════════════════════════════════════════════════════════════════════

def test_dispatch_unknown_tool_returns_error():
    agent = BaseAgent(client=FakeClient([]), tools=[])
    result = agent._dispatch_tool("does_not_exist", {})
    assert "error" in result
    assert "Unknown tool" in result["error"]


def test_dispatch_tool_handler_exception_is_caught():
    def boom(_input):
        raise ValueError("kaboom")

    tool = ToolSpec(name="boom", description="raises", input_schema={"type": "object"}, handler=boom)
    agent = BaseAgent(client=FakeClient([]), tools=[tool])
    result = agent._dispatch_tool("boom", {})
    assert "error" in result
    assert "kaboom" in result["error"]


def test_run_no_tools_returns_text_immediately():
    client = FakeClient([fake_response(text_block("hello world"))])
    agent = BaseAgent(client=client, tools=[])
    result = agent.run("hi")
    assert isinstance(result, AgentRunResult)
    assert result.final_text == "hello world"
    assert result.tool_calls == []
    assert len(client.messages.calls) == 1


def test_run_dispatches_tool_then_returns_text():
    captured = {}

    def echo(tool_input):
        captured["input"] = tool_input
        return {"echoed": tool_input}

    tool = ToolSpec(
        name="echo_tool",
        description="echoes input",
        input_schema={"type": "object", "properties": {"x": {"type": "string"}}},
        handler=echo,
    )
    client = FakeClient([
        fake_response(tool_use_block("echo_tool", {"x": "abc"})),
        fake_response(text_block("done")),
    ])
    agent = BaseAgent(client=client, tools=[tool])
    result = agent.run("please echo abc")

    assert result.final_text == "done"
    assert len(result.tool_calls) == 1
    tc = result.tool_calls[0]
    assert tc["tool"] == "echo_tool"
    assert tc["input"] == {"x": "abc"}
    assert tc["result"] == {"echoed": {"x": "abc"}}
    assert captured["input"] == {"x": "abc"}
    assert len(client.messages.calls) == 2


def test_run_hits_max_turns_without_final_text():
    tool = ToolSpec(
        name="loop_tool",
        description="never finishes",
        input_schema={"type": "object"},
        handler=lambda _i: {"ok": True},
    )
    # Always returns a tool_use block, never plain text.
    responses = [fake_response(tool_use_block("loop_tool", {})) for _ in range(3)]
    client = FakeClient(responses)
    agent = BaseAgent(client=client, tools=[tool])
    result = agent.run("go forever", max_turns=3)

    assert "max tool turns" in result.final_text
    assert len(result.tool_calls) == 3
    assert len(client.messages.calls) == 3


# ══════════════════════════════════════════════════════════════════════════════
#  Specialist agents (real RulesEngine tool handlers, fake LLM client)
# ══════════════════════════════════════════════════════════════════════════════

def test_token_optimization_agent_calls_real_engine():
    client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_token_rules",
            {"context": {"provider": "openai", "model": "gpt-4o", "input_tokens": 5000}},
        )),
        fake_response(text_block("Headline: looks fine. No major findings.")),
    ])
    agent = TokenOptimizationAgent(client=client)
    result = agent.run("Audit this OpenAI usage.")

    assert "looks fine" in result.final_text
    assert len(result.tool_calls) == 1
    tc = result.tool_calls[0]
    assert tc["agent"] == "token_optimization_agent"
    assert tc["tool"] == "evaluate_token_rules"
    # The handler ran the real RulesEngine and returned an EngineReport.as_dict().
    report = tc["result"]
    assert "overall_score" in report
    assert "rulesets" in report
    assert isinstance(report["rulesets"], list)


def test_agent_tuning_agent_calls_real_engine():
    client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_agent_rules",
            {"context": {"provider": "openai", "framework": "custom", "max_iterations": 50}},
        )),
        fake_response(text_block("Headline: a few issues found.")),
    ])
    agent = AgentTuningAgent(client=client)
    result = agent.run("Audit this agent config.")

    assert "issues found" in result.final_text
    tc = result.tool_calls[0]
    assert tc["agent"] == "agent_tuning_agent"
    assert tc["tool"] == "evaluate_agent_rules"
    report = tc["result"]
    assert "overall_score" in report
    assert "rulesets" in report


def test_enterprise_automation_agent_calls_real_engine():
    client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_enterprise_rules",
            {"context": {"automation_enabled": True, "triggered_rule_indices": [1, 2]}},
        )),
        fake_response(text_block("Headline: automation looks healthy.")),
    ])
    agent = EnterpriseAutomationAgent(client=client)
    result = agent.run("Audit this enterprise automation setup.")

    assert "automation looks healthy" in result.final_text
    assert len(result.tool_calls) == 1
    tc = result.tool_calls[0]
    assert tc["agent"] == "enterprise_automation_agent"
    assert tc["tool"] == "evaluate_enterprise_rules"
    report = tc["result"]
    assert "overall_score" in report
    assert "rulesets" in report
    assert isinstance(report["rulesets"], list)


def test_workforce_skill_agent_calls_real_engine():
    client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_workforce_rules",
            {"context": {"role": "developer", "skills": {"python": 1}, "certification_status": "none", "project_risk_level": "high"}},
        )),
        fake_response(text_block("Headline: skill gaps detected.")),
    ])
    agent = WorkforceSkillAgent(client=client)
    result = agent.run("Audit this team's readiness.")

    assert "skill gaps detected" in result.final_text
    assert len(result.tool_calls) == 1
    tc = result.tool_calls[0]
    assert tc["agent"] == "workforce_skill_agent"
    assert tc["tool"] == "evaluate_workforce_rules"
    report = tc["result"]
    assert "overall_score" in report
    assert "rulesets" in report
    assert isinstance(report["rulesets"], list)


# ══════════════════════════════════════════════════════════════════════════════
#  SupervisorAgent routing
# ══════════════════════════════════════════════════════════════════════════════

def test_supervisor_routes_to_token_agent_only():
    # Token specialist's own LLM turn (called via consult_token_optimization_agent).
    token_client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_token_rules", {"context": {"provider": "openai", "input_tokens": 100000}},
        )),
        fake_response(text_block("Token findings: high input token usage.")),
    ])
    token_agent = TokenOptimizationAgent(client=token_client)
    agent_tuning_agent = AgentTuningAgent(client=FakeClient([]))  # should not be called

    # Supervisor's own LLM turns: consult token agent, then summarize.
    supervisor_client = FakeClient([
        fake_response(tool_use_block(
            "consult_token_optimization_agent",
            {"context": {"provider": "openai", "input_tokens": 100000}, "notes": "check tokens"},
        )),
        fake_response(text_block("Summary: token usage is high; see details.")),
    ])
    supervisor = SupervisorAgent(
        client=supervisor_client,
        token_agent=token_agent,
        agent_tuning_agent=agent_tuning_agent,
    )

    result = supervisor.run("We're using a lot of OpenAI input tokens, can you check?")

    assert "token usage is high" in result.final_text
    assert len(result.tool_calls) == 1  # supervisor's own tool call (consult)
    assert result.tool_calls[0]["agent"] == "supervisor_agent"
    assert result.tool_calls[0]["tool"] == "consult_token_optimization_agent"
    assert "Token findings" in result.tool_calls[0]["result"]["report"]

    # The token specialist's own tool trace is nested in the consult result.
    nested = result.tool_calls[0]["result"]["tool_calls"]
    assert len(nested) == 1
    assert nested[0]["agent"] == "token_optimization_agent"
    assert nested[0]["tool"] == "evaluate_token_rules"

    # Agent-tuning specialist was never consulted.
    assert agent_tuning_agent._client.messages.calls == []


def test_supervisor_handle_evaluation_request_consults_both():
    token_client = FakeClient([
        fake_response(tool_use_block("evaluate_token_rules", {"context": {"provider": "anthropic"}})),
        fake_response(text_block("Token: all good.")),
    ])
    agent_tuning_client = FakeClient([
        fake_response(tool_use_block("evaluate_agent_rules", {"context": {"provider": "anthropic"}})),
        fake_response(text_block("Agent tuning: all good.")),
    ])
    token_agent = TokenOptimizationAgent(client=token_client)
    agent_tuning_agent = AgentTuningAgent(client=agent_tuning_client)

    supervisor_client = FakeClient([
        fake_response(
            tool_use_block("consult_token_optimization_agent", {"context": {"provider": "anthropic"}}, "toolu_a"),
            tool_use_block("consult_agent_tuning_agent", {"context": {"provider": "anthropic"}}, "toolu_b"),
        ),
        fake_response(text_block("Consolidated: everything looks healthy.")),
    ])
    supervisor = SupervisorAgent(
        client=supervisor_client,
        token_agent=token_agent,
        agent_tuning_agent=agent_tuning_agent,
    )

    result = supervisor.handle_evaluation_request({
        "request_text": "Full audit please.",
        "token_context": {"provider": "anthropic"},
        "agent_context": {"provider": "anthropic"},
    })

    assert "everything looks healthy" in result.final_text
    tools_called = {tc["tool"] for tc in result.tool_calls}
    assert "consult_token_optimization_agent" in tools_called
    assert "consult_agent_tuning_agent" in tools_called

    nested_tools = set()
    for tc in result.tool_calls:
        for nested in tc["result"].get("tool_calls", []):
            nested_tools.add(nested["tool"])
    assert "evaluate_token_rules" in nested_tools
    assert "evaluate_agent_rules" in nested_tools


def test_supervisor_routes_to_enterprise_and_workforce_agents():
    enterprise_client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_enterprise_rules", {"context": {"automation_enabled": True, "triggered_rule_indices": [1]}},
        )),
        fake_response(text_block("Enterprise: automation triggers look fine.")),
    ])
    workforce_client = FakeClient([
        fake_response(tool_use_block(
            "evaluate_workforce_rules", {"context": {"role": "developer", "project_risk_level": "high"}},
        )),
        fake_response(text_block("Workforce: skill gaps found for the high-risk project.")),
    ])
    enterprise_agent = EnterpriseAutomationAgent(client=enterprise_client)
    workforce_agent = WorkforceSkillAgent(client=workforce_client)

    supervisor_client = FakeClient([
        fake_response(
            tool_use_block("consult_enterprise_automation_agent", {"context": {"automation_enabled": True}}, "toolu_a"),
            tool_use_block("consult_workforce_skill_agent", {"context": {"role": "developer"}}, "toolu_b"),
        ),
        fake_response(text_block("Consolidated: automation is fine, but staff the project with stronger skills.")),
    ])
    supervisor = SupervisorAgent(
        client=supervisor_client,
        token_agent=TokenOptimizationAgent(client=FakeClient([])),
        agent_tuning_agent=AgentTuningAgent(client=FakeClient([])),
        enterprise_agent=enterprise_agent,
        workforce_agent=workforce_agent,
    )

    result = supervisor.handle_evaluation_request({
        "request_text": "Check our automation triggers and whether the dev team can handle this high-risk project.",
        "enterprise_context": {"automation_enabled": True, "triggered_rule_indices": [1]},
        "workforce_context": {"role": "developer", "project_risk_level": "high"},
    })

    assert "Consolidated" in result.final_text
    tools_called = {tc["tool"] for tc in result.tool_calls}
    assert "consult_enterprise_automation_agent" in tools_called
    assert "consult_workforce_skill_agent" in tools_called

    nested_tools = set()
    for tc in result.tool_calls:
        for nested in tc["result"].get("tool_calls", []):
            nested_tools.add(nested["tool"])
    assert "evaluate_enterprise_rules" in nested_tools
    assert "evaluate_workforce_rules" in nested_tools


# ══════════════════════════════════════════════════════════════════════════════
#  FastAPI endpoints
# ══════════════════════════════════════════════════════════════════════════════

@pytest.fixture()
def client():
    return TestClient(app)


def test_agents_status_endpoint_no_api_key_required(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.get("/api/agents/status")
    assert resp.status_code == 200
    body = resp.json()
    assert body["anthropic_api_key_configured"] is False
    assert body["model"] == SupervisorAgent.model
    names = {a["name"] for a in body["agents"]}
    assert names == {
        "supervisor_agent", "token_optimization_agent", "agent_tuning_agent",
        "enterprise_automation_agent", "workforce_skill_agent",
    }


def test_agents_status_endpoint_reports_configured_key(client, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test-123")
    resp = client.get("/api/agents/status")
    assert resp.status_code == 200
    assert resp.json()["anthropic_api_key_configured"] is True


def test_agents_token_evaluate_endpoint_with_fake_client(client, monkeypatch):
    fake = FakeClient([
        fake_response(tool_use_block("evaluate_token_rules", {"context": {"provider": "openai"}})),
        fake_response(text_block("Token report: nothing urgent.")),
    ])
    monkeypatch.setattr(api_main, "_make_token_agent", lambda: TokenOptimizationAgent(client=fake))

    resp = client.post("/api/agents/token/evaluate", json={
        "request_text": "check my openai usage",
        "token_context": {"provider": "openai", "input_tokens": 1000},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "nothing urgent" in body["final_text"]
    assert body["tool_calls"][0]["tool"] == "evaluate_token_rules"


def test_agents_agent_tuning_evaluate_endpoint_with_fake_client(client, monkeypatch):
    fake = FakeClient([
        fake_response(tool_use_block("evaluate_agent_rules", {"context": {"provider": "openai"}})),
        fake_response(text_block("Agent tuning report: looks reasonable.")),
    ])
    monkeypatch.setattr(api_main, "_make_agent_tuning_agent", lambda: AgentTuningAgent(client=fake))

    resp = client.post("/api/agents/agent-tuning/evaluate", json={
        "request_text": "check my agent setup",
        "agent_context": {"provider": "openai", "framework": "custom"},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "looks reasonable" in body["final_text"]
    assert body["tool_calls"][0]["tool"] == "evaluate_agent_rules"


def test_agents_evaluate_endpoint_with_fake_supervisor(client, monkeypatch):
    token_client = FakeClient([
        fake_response(tool_use_block("evaluate_token_rules", {"context": {"provider": "openai"}})),
        fake_response(text_block("Token: fine.")),
    ])
    agent_tuning_client = FakeClient([])  # not consulted in this scenario

    supervisor_client = FakeClient([
        fake_response(tool_use_block("consult_token_optimization_agent", {"context": {"provider": "openai"}})),
        fake_response(text_block("Overall: token usage is fine, nothing else to flag.")),
    ])

    def make_supervisor():
        return SupervisorAgent(
            client=supervisor_client,
            token_agent=TokenOptimizationAgent(client=token_client),
            agent_tuning_agent=AgentTuningAgent(client=agent_tuning_client),
        )

    monkeypatch.setattr(api_main, "_make_supervisor_agent", make_supervisor)

    resp = client.post("/api/agents/evaluate", json={
        "request_text": "Audit our OpenAI token usage.",
        "token_context": {"provider": "openai"},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "token usage is fine" in body["final_text"]
    tools_called = {tc["tool"] for tc in body["tool_calls"]}
    assert "consult_token_optimization_agent" in tools_called
    nested_tools = {
        nested["tool"]
        for tc in body["tool_calls"]
        for nested in tc["result"].get("tool_calls", [])
    }
    assert "evaluate_token_rules" in nested_tools


def test_agents_evaluate_endpoint_returns_503_on_agent_failure(client, monkeypatch):
    class ExplodingAgent(SupervisorAgent):
        def handle_evaluation_request(self, payload):
            raise RuntimeError("ANTHROPIC_API_KEY not set")

    monkeypatch.setattr(
        api_main, "_make_supervisor_agent",
        lambda: ExplodingAgent(client=FakeClient([]), token_agent=TokenOptimizationAgent(client=FakeClient([])),
                                agent_tuning_agent=AgentTuningAgent(client=FakeClient([]))),
    )

    resp = client.post("/api/agents/evaluate", json={"request_text": "hello"})
    assert resp.status_code == 503
    assert "ANTHROPIC_API_KEY" in resp.json()["detail"]


def test_agents_enterprise_automation_evaluate_endpoint_with_fake_client(client, monkeypatch):
    fake = FakeClient([
        fake_response(tool_use_block("evaluate_enterprise_rules", {"context": {"automation_enabled": True}})),
        fake_response(text_block("Enterprise report: automation triggers look healthy.")),
    ])
    monkeypatch.setattr(api_main, "_make_enterprise_agent", lambda: EnterpriseAutomationAgent(client=fake))

    resp = client.post("/api/agents/enterprise-automation/evaluate", json={
        "request_text": "check our automation triggers",
        "enterprise_context": {"automation_enabled": True, "triggered_rule_indices": [1, 2]},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "automation triggers look healthy" in body["final_text"]
    assert body["tool_calls"][0]["tool"] == "evaluate_enterprise_rules"


def test_agents_workforce_skill_evaluate_endpoint_with_fake_client(client, monkeypatch):
    fake = FakeClient([
        fake_response(tool_use_block("evaluate_workforce_rules", {"context": {"role": "developer"}})),
        fake_response(text_block("Workforce report: a few skill gaps to address.")),
    ])
    monkeypatch.setattr(api_main, "_make_workforce_agent", lambda: WorkforceSkillAgent(client=fake))

    resp = client.post("/api/agents/workforce-skill/evaluate", json={
        "request_text": "check the dev team's readiness",
        "workforce_context": {"role": "developer", "skills": {"python": 1}, "project_risk_level": "high"},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "skill gaps to address" in body["final_text"]
    assert body["tool_calls"][0]["tool"] == "evaluate_workforce_rules"


# ══════════════════════════════════════════════════════════════════════════════
#  Deterministic fast-path (no LLM, no ANTHROPIC_API_KEY required)
# ══════════════════════════════════════════════════════════════════════════════

def test_agents_evaluate_deterministic_fast_path_enterprise(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={
        "domain": "enterprise",
        "enterprise_context": {"automation_enabled": True, "triggered_rule_indices": [1, 2]},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "Deterministic enterprise evaluation complete" in body["final_text"]
    tc = body["tool_calls"][0]
    assert tc["agent"] == "enterprise_automation_agent"
    assert tc["tool"] == "evaluate_enterprise_rules"
    assert "overall_score" in tc["result"]
    assert "rulesets" in tc["result"]


def test_agents_evaluate_deterministic_fast_path_workforce(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={
        "domain": "workforce",
        "workforce_context": {"role": "developer", "skills": {"python": 1}, "project_risk_level": "high"},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "Deterministic workforce evaluation complete" in body["final_text"]
    tc = body["tool_calls"][0]
    assert tc["agent"] == "workforce_skill_agent"
    assert tc["tool"] == "evaluate_workforce_rules"
    assert "overall_score" in tc["result"]


def test_agents_evaluate_deterministic_fast_path_token(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={
        "domain": "token",
        "token_context": {"provider": "openai", "input_tokens": 100000},
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "Deterministic token evaluation complete" in body["final_text"]
    tc = body["tool_calls"][0]
    assert tc["agent"] == "token_optimization_agent"
    assert tc["tool"] == "evaluate_token_rules"


def test_agents_evaluate_deterministic_fast_path_agent(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={
        "domain": "agent",
        "agent_context": {"provider": "openai", "framework": "custom", "max_iterations": 50},
        "ruleset_ids": ["agent-openai"],
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "Deterministic agent evaluation complete" in body["final_text"]
    tc = body["tool_calls"][0]
    assert tc["agent"] == "agent_tuning_agent"
    assert tc["tool"] == "evaluate_agent_rules"
    assert tc["input"]["ruleset_ids"] == ["agent-openai"]


def test_agents_evaluate_deterministic_fast_path_unknown_domain(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={"domain": "unknown-domain"})
    assert resp.status_code == 400
    assert "Unknown domain" in resp.json()["detail"]


def test_agents_evaluate_deterministic_fast_path_unknown_ruleset_id(client, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    resp = client.post("/api/agents/evaluate", json={
        "domain": "enterprise",
        "enterprise_context": {"automation_enabled": True},
        "ruleset_ids": ["does-not-exist"],
    })
    assert resp.status_code == 200
    body = resp.json()
    assert "evaluation failed" in body["final_text"]
    assert "Unknown enterprise ruleset_id" in body["tool_calls"][0]["result"]["error"]
