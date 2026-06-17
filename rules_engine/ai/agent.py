"""OpenAI-native report agent for AIRulesEngineO."""

from __future__ import annotations

import json
from typing import Any

from rules_engine.ai.openai_adapter import OpenAIResponsesAdapter
from rules_engine.ai.prompts import REPORT_INSTRUCTIONS
from rules_engine.ai.schemas import AgentReport, AgentReportRequest
from rules_engine.ai.tools import ToolRegistry, build_default_tool_registry


class RuleEngineReportAgent:
    """Generate structured rule reports using OpenAI Responses API plus tools."""

    def __init__(
        self,
        *,
        adapter: OpenAIResponsesAdapter | None = None,
        tools: ToolRegistry | None = None,
        instructions: str = REPORT_INSTRUCTIONS,
    ) -> None:
        self.adapter = adapter or OpenAIResponsesAdapter()
        self.tools = tools or build_default_tool_registry()
        self.instructions = instructions

    def run(self, request: AgentReportRequest | dict[str, Any]) -> AgentReport:
        report_request = (
            request if isinstance(request, AgentReportRequest) else AgentReportRequest.model_validate(request)
        )
        result = self.adapter.run(
            input_text=self._build_input(report_request),
            instructions=self.instructions,
            tools=self.tools,
            output_schema=AgentReport,
            metadata={"component": "airulesengineo_phase3"},
        )
        report = AgentReport.model_validate_json(result.output_text)
        report.tool_calls.extend(result.tool_calls)
        return report

    def _build_input(self, request: AgentReportRequest) -> str:
        return json.dumps(
            {
                "task": "Create a structured AIRulesEngineO report. Use tools before finalizing.",
                "request": request.model_dump(mode="json"),
            },
            sort_keys=True,
        )

