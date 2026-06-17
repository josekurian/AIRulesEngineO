"""OpenAI Responses API adapter with local function-tool dispatch."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel

from rules_engine.ai.schemas import ToolCallTrace
from rules_engine.ai.tools import ToolRegistry


DEFAULT_OPENAI_MODEL = "gpt-5.5"


@dataclass
class ResponsesRunResult:
    """Normalized result from a Responses API run."""

    output_text: str
    response_id: str | None = None
    raw_response: Any = None
    tool_calls: list[ToolCallTrace] = field(default_factory=list)


class OpenAIResponsesAdapter:
    """Small testable wrapper around ``client.responses.create``."""

    def __init__(
        self,
        *,
        client: Any = None,
        model: str = DEFAULT_OPENAI_MODEL,
        reasoning_effort: str = "medium",
        verbosity: str = "low",
        max_tool_turns: int = 6,
        prompt_cache_key: str | None = "airulesengineo-report-v1",
    ) -> None:
        self._client = client
        self.model = model
        self.reasoning_effort = reasoning_effort
        self.verbosity = verbosity
        self.max_tool_turns = max_tool_turns
        self.prompt_cache_key = prompt_cache_key

    @property
    def client(self) -> Any:
        if self._client is None:
            from openai import OpenAI

            self._client = OpenAI()
        return self._client

    def run(
        self,
        *,
        input_text: str,
        instructions: str,
        tools: ToolRegistry | None = None,
        output_schema: type[BaseModel] | None = None,
        metadata: dict[str, str] | None = None,
    ) -> ResponsesRunResult:
        """Run a Responses API request and dispatch local function calls."""
        tool_traces: list[ToolCallTrace] = []
        current_input: Any = input_text
        raw_response: Any = None

        for _ in range(self.max_tool_turns):
            raw_response = self.client.responses.create(
                **self._request_kwargs(
                    current_input=current_input,
                    instructions=instructions,
                    tools=tools,
                    output_schema=output_schema,
                    metadata=metadata,
                )
            )
            function_calls = _function_calls(raw_response)
            if not function_calls:
                return ResponsesRunResult(
                    output_text=_output_text(raw_response),
                    response_id=_attr(raw_response, "id"),
                    raw_response=raw_response,
                    tool_calls=tool_traces,
                )

            if tools is None:
                raise RuntimeError("Model requested function tools but no ToolRegistry was configured")

            current_input = []
            for call in function_calls:
                name = _call_name(call)
                arguments = _call_arguments(call)
                result = tools.call(name, arguments)
                tool_traces.append(ToolCallTrace(tool=name, input=arguments, output=result))
                current_input.append(
                    {
                        "type": "function_call_output",
                        "call_id": _call_id(call),
                        "output": json.dumps(result, default=str),
                    }
                )

        return ResponsesRunResult(
            output_text="",
            response_id=_attr(raw_response, "id") if raw_response is not None else None,
            raw_response=raw_response,
            tool_calls=tool_traces,
        )

    def _request_kwargs(
        self,
        *,
        current_input: Any,
        instructions: str,
        tools: ToolRegistry | None,
        output_schema: type[BaseModel] | None,
        metadata: dict[str, str] | None,
    ) -> dict[str, Any]:
        text: dict[str, Any] = {"verbosity": self.verbosity}
        if output_schema is not None:
            text["format"] = {
                "type": "json_schema",
                "name": output_schema.__name__,
                "strict": True,
                "schema": output_schema.model_json_schema(),
            }

        kwargs: dict[str, Any] = {
            "model": self.model,
            "instructions": instructions,
            "input": current_input,
            "reasoning": {"effort": self.reasoning_effort},
            "text": text,
        }
        if tools is not None:
            kwargs["tools"] = tools.schemas()
        if self.prompt_cache_key:
            kwargs["prompt_cache_key"] = self.prompt_cache_key
        if metadata:
            kwargs["metadata"] = metadata
        return kwargs


def _function_calls(response: Any) -> list[Any]:
    output = _attr(response, "output", default=[]) or []
    return [item for item in output if _attr(item, "type") == "function_call"]


def _call_name(call: Any) -> str:
    return _attr(call, "name") or ""


def _call_id(call: Any) -> str:
    return _attr(call, "call_id") or _attr(call, "id") or ""


def _call_arguments(call: Any) -> dict[str, Any]:
    arguments = _attr(call, "arguments", default={})
    if isinstance(arguments, str):
        if not arguments:
            return {}
        return json.loads(arguments)
    if isinstance(arguments, dict):
        return arguments
    return {}


def _output_text(response: Any) -> str:
    direct = _attr(response, "output_text")
    if isinstance(direct, str):
        return direct

    parts: list[str] = []
    for item in _attr(response, "output", default=[]) or []:
        if _attr(item, "type") == "message":
            for content in _attr(item, "content", default=[]) or []:
                text = _attr(content, "text")
                if isinstance(text, str):
                    parts.append(text)
    return "".join(parts)


def _attr(value: Any, name: str, default: Any = None) -> Any:
    if isinstance(value, dict):
        return value.get(name, default)
    return getattr(value, name, default)

