"""Structured output schemas for OpenAI-assisted rule reports."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ToolCallTrace(BaseModel):
    """Audit trace for one local function-tool call."""

    model_config = ConfigDict(extra="forbid")

    tool: str
    input: dict[str, Any]
    output: dict[str, Any]


class AgentReportRequest(BaseModel):
    """Input contract for AI-assisted rule reports."""

    model_config = ConfigDict(extra="forbid")

    request_text: str
    facts: dict[str, Any] = Field(default_factory=dict)
    provider: str | None = None
    rule_type: Literal[
        "token",
        "agent",
        "enterprise-automation",
        "workforce-skill",
        "openai-tuning",
        "security-tuning",
    ] | None = None
    severity: str | None = None
    tags: list[str] = Field(default_factory=list)
    max_findings: int = 10


class AgentFinding(BaseModel):
    """One prioritized finding in an AI-assisted report."""

    model_config = ConfigDict(extra="forbid")

    rule_id: str
    title: str
    severity: str
    category: str
    rationale: str
    recommendation: str
    source: Literal["deterministic", "ai"]


class AgentReportSummary(BaseModel):
    """Top-level report summary."""

    model_config = ConfigDict(extra="forbid")

    headline: str
    overall_risk: Literal["low", "medium", "high", "critical"]
    total_findings: int


class AgentReport(BaseModel):
    """Schema expected from OpenAI Structured Outputs for final reports."""

    model_config = ConfigDict(extra="forbid")

    summary: AgentReportSummary
    findings: list[AgentFinding]
    next_steps: list[str]
    tool_calls: list[ToolCallTrace]
