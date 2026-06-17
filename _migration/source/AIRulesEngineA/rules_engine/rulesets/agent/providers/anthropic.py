"""AnthropicAgentTuningRuleSet — Claude-specific agent optimisation rules.

Claude is uniquely suited for:
  • Extended thinking for complex multi-step planning
  • Tool use with cache_control on tool schemas (90% cache discount)
  • Computer Use API for desktop/browser automation
  • Streaming with tool_use events for interactive agents
  • Orchestrator (Opus) + worker (Haiku) cost tiering
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType, MemoryType


@RuleSetRegistry.register
class AnthropicAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-anthropic"
    ruleset_name = "Anthropic Claude — Agent Tuning"
    provider     = "anthropic"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://docs.anthropic.com/en/docs/build-with-claude/tool-use",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "ANTH-AGT-001", "Anthropic",
                'Add cache_control={"type":"ephemeral"} to tool definitions and system prompt.',
                "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching",
            ),
            Rule(
                "ANTH-AGT-002", "Extended thinking not used for planning-heavy agent",
                "Claude's extended thinking dramatically improves plan quality for "
                "research, coding, and decision-support agents — but it's disabled.",
                Severity.WARNING, "planning",
                lambda ctx: (
                    not ctx.extended_thinking
                    and ctx.application_type in (
                        AgentAppType.RESEARCH,
                        AgentAppType.CODING,
                        AgentAppType.DECISION_SUPPORT,
                        AgentAppType.SECURITY,
                    )
                ),
                RuleAction(
                    "Enable extended thinking for the planning/orchestration step.",
                    "30–60% improvement in plan coherence; reduces tool call backtracking",
                    'thinking={"type":"enabled","budget_tokens":8000}',
                    "https://docs.anthropic.com/en/docs/build-with-claude/extended-thinking",
                ),
                ["thinking", "planning", "anthropic"],
            ),
            Rule(
                "ANTH-AGT-003", "Computer Use API not leveraged for desktop automation",
                "Agent performs desktop/browser automation via fragile shell scripts or "
                "Selenium, when Claude's Computer Use API provides a native solution.",
                Severity.OPTIMIZATION, "tools",
                lambda ctx: (
                    ctx.application_type in (
                        AgentAppType.DEVOPS,
                        AgentAppType.WORKFLOW_AUTOMATION,
                        AgentAppType.DATA_PIPELINE,
                    )
                    and "computer" not in ctx.metadata.get("tools_used", "")
                    and "anthropic" in ctx.provider.lower()
                ),
                RuleAction(
                    "Evaluate Claude's Computer Use API for UI automation tasks.",
                    "Eliminates fragile selector-based automation; resilient to UI changes",
                    'tools=[{"type":"computer_20241022","name":"computer","display_width_px":1024}]',
                    "https://docs.anthropic.com/en/docs/build-with-claude/computer-use",
                ),
                ["computer-use", "automation", "anthropic"],
            ),
            Rule(
                "ANTH-AGT-004", "Opus used for all subagent steps",
                "All agent steps use Claude Opus ($5/$25 per MTok) — subagent tasks "
                "like tool parsing and summarisation can run on Haiku ($0.80/$4).",
                Severity.WARNING, "cost",
                lambda ctx: (
                    "opus" in ctx.model.lower()
                    and ctx.is_multi_agent
                    and not ctx.subagent_model
                    and not ctx.model_routing_enabled
                ),
                RuleAction(
                    "Use Opus for orchestration/planning; Haiku for subagent execution steps.",
                    "60–80% reduction in subagent token cost",
                    "orchestrator=claude-opus-4-6, subagents=claude-haiku-4-5",
                ),
                ["model-routing", "cost", "anthropic"],
            ),
            Rule(
                "ANTH-AGT-005", "Tool schemas not cached between agent steps",
                "Tool JSON schemas are re-sent on every agent step — at 20 tools × "
                "~300 tokens each, that's 6,000 tokens of repeated overhead per step.",
                Severity.CRITICAL, "caching",
                lambda ctx: (
                    not ctx.prompt_caching_enabled
                    and ctx.tool_count >= 5
                    and ctx.avg_tool_calls_per_run >= 3
                ),
                RuleAction(
                    "Cache tool definitions with cache_control on the tools array.",
                    "Up to 6,000 tokens × steps × runs saved per day",
                    'tools=[{...,"cache_control":{"type":"ephemeral"}}]',
                    "https://docs.anthropic.com/en/docs/build-with-claude/prompt-caching",
                ),
                ["caching", "tools", "anthropic"],
            ),
            Rule(
                "ANTH-AGT-006", "Streaming not enabled for interactive agent",
                "Interactive agent returns final output only — users wait the full "
                "multi-step execution time with no progress feedback.",
                Severity.OPTIMIZATION, "performance",
                lambda ctx: (
                    not ctx.streaming_enabled
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.CODING,
                        AgentAppType.RESEARCH,
                    )
                ),
                RuleAction(
                    "Enable streaming to surface tool_use and text events as they occur.",
                    "Dramatically improves perceived responsiveness",
                    "with client.messages.stream(...) as stream: ...",
                    "https://docs.anthropic.com/en/docs/build-with-claude/streaming",
                ),
                ["streaming", "ux", "anthropic"],
            ),
            Rule(
                "ANTH-AGT-007", "No audit logging for autonomous agent actions",
                "Agent performs real-world actions (API calls, DB writes, emails) "
                "without an immutable audit log — no accountability trail.",
                Severity.WARNING, "governance",
                lambda ctx: (
                    not ctx.audit_logging
                    and ctx.application_type in (
                        AgentAppType.DEVOPS,
                        AgentAppType.SALES,
                        AgentAppType.SECURITY,
                        AgentAppType.WORKFLOW_AUTOMATION,
                    )
                ),
                RuleAction(
                    "Log every tool call, its parameters, and outcome to an append-only store.",
                    "Required for compliance and incident forensics",
                    "audit_log.append({'ts':now(),'tool':name,'args':args,'result':result})",
                ),
                ["governance", "audit", "anthropic"],
            ),
        ]
