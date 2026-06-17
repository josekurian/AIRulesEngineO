"""
BaseAgent — a minimal Claude tool-use agent.

This is intentionally small: it implements just enough of the standard
Anthropic "messages + tools" loop to support a Supervisor agent that
delegates to specialist agents, each of which can call back into the
deterministic RulesEngine as a tool.

Design goals:
  * No hidden global state — every agent owns its own ``client`` and
    ``tools``.
  * The ``client`` is injectable so tests can supply a fake/mock that
    returns scripted responses without hitting the network or requiring
    ``ANTHROPIC_API_KEY``.
  * Tool dispatch is local Python function calls — no extra processes or
    servers required.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

# Default model for all agents. Override per-agent via the `model` class
# attribute if a cheaper/faster model is preferred for a given role.
DEFAULT_MODEL = "claude-sonnet-4-6"

# Safety cap on the tool-use loop so a misbehaving agent can't loop forever.
MAX_TOOL_TURNS = 6


@dataclass
class ToolSpec:
    """Describes one tool an agent can call.

    ``input_schema`` is a JSON Schema object, passed verbatim to the
    Anthropic API. ``handler`` is a local Python callable that receives the
    tool's input dict and returns a JSON-serializable result.
    """

    name: str
    description: str
    input_schema: dict[str, Any]
    handler: Callable[[dict[str, Any]], Any]


@dataclass
class AgentRunResult:
    """Outcome of one ``BaseAgent.run()`` call."""

    final_text: str
    tool_calls: list[dict[str, Any]] = field(default_factory=list)
    raw_messages: list[dict[str, Any]] = field(default_factory=list)

    def as_dict(self) -> dict[str, Any]:
        return {
            "final_text": self.final_text,
            "tool_calls": self.tool_calls,
        }


class BaseAgent:
    """A Claude agent with an optional set of local tools.

    Subclasses set ``name``, ``system_prompt``, and (optionally) ``model``
    / ``max_tokens``, and pass a list of :class:`ToolSpec` to ``__init__``
    (or hard-code them by overriding ``__init__``).
    """

    name: str = "agent"
    system_prompt: str = "You are a helpful assistant."
    model: str = DEFAULT_MODEL
    max_tokens: int = 1024

    def __init__(self, client: Any = None, tools: Optional[list[ToolSpec]] = None):
        self._client = client
        self.tools: list[ToolSpec] = tools or []

    @property
    def client(self):
        """Lazily construct a real ``anthropic.Anthropic()`` client.

        Only invoked if no client was injected. Importing ``anthropic``
        lazily means agents can be constructed (and their tool-dispatch
        logic unit-tested) even in environments where the package isn't
        installed, as long as a fake client is supplied.
        """
        if self._client is None:
            import anthropic  # local import: optional dependency

            self._client = anthropic.Anthropic()
        return self._client

    def _tool_schemas(self) -> list[dict[str, Any]]:
        return [
            {"name": t.name, "description": t.description, "input_schema": t.input_schema}
            for t in self.tools
        ]

    def _dispatch_tool(self, name: str, tool_input: dict[str, Any]) -> Any:
        for t in self.tools:
            if t.name == name:
                try:
                    return t.handler(tool_input)
                except Exception as exc:  # never let a tool crash the agent loop
                    return {"error": f"{type(exc).__name__}: {exc}"}
        return {"error": f"Unknown tool: {name}"}

    def run(self, user_message: str, max_turns: int = MAX_TOOL_TURNS) -> AgentRunResult:
        """Run the tool-use loop until Claude returns a plain-text answer.

        Returns an :class:`AgentRunResult` with the final text and a trace
        of every tool call made along the way (useful for audit logging —
        see Universal Rule Format step 6, "persist findings/audit logs").
        """
        messages: list[dict[str, Any]] = [{"role": "user", "content": user_message}]
        tool_calls: list[dict[str, Any]] = []

        for _ in range(max_turns):
            kwargs: dict[str, Any] = dict(
                model=self.model,
                max_tokens=self.max_tokens,
                system=self.system_prompt,
                messages=messages,
            )
            if self.tools:
                kwargs["tools"] = self._tool_schemas()

            response = self.client.messages.create(**kwargs)

            messages.append({"role": "assistant", "content": response.content})

            tool_use_blocks = [
                block for block in response.content if getattr(block, "type", None) == "tool_use"
            ]
            if not tool_use_blocks:
                final_text = "".join(
                    getattr(block, "text", "")
                    for block in response.content
                    if getattr(block, "type", None) == "text"
                )
                return AgentRunResult(final_text=final_text, tool_calls=tool_calls, raw_messages=messages)

            tool_results = []
            for block in tool_use_blocks:
                result = self._dispatch_tool(block.name, block.input)
                tool_calls.append({"agent": self.name, "tool": block.name, "input": block.input, "result": result})
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": json.dumps(result, default=str),
                    }
                )

            messages.append({"role": "user", "content": tool_results})

        return AgentRunResult(
            final_text="(max tool turns reached without a final text answer)",
            tool_calls=tool_calls,
            raw_messages=messages,
        )
