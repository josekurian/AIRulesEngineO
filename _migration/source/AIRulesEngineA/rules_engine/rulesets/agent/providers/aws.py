"""AWSAgentTuningRuleSet — Amazon Bedrock agent optimisation rules.

AWS Bedrock agent strengths:
  • Bedrock Agents (fully managed orchestration, action groups, Lambda tools)
  • Bedrock Knowledge Bases (managed RAG with OpenSearch/Kendra)
  • Bedrock Guardrails (content filtering, PII redaction, grounding checks)
  • Bedrock Agent Memory (cross-session state, managed)
  • Multi-agent collaboration (supervisor + subagents, native)
  • Inline agents for dynamic, per-request agent configuration
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType, MemoryType


@RuleSetRegistry.register
class AWSAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-aws"
    ruleset_name = "AWS Bedrock — Agent Tuning"
    provider     = "aws"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "AWS-AGT-001", "AWS Bedrock",
                "Enable Bedrock prompt caching for Claude/Nova models in agent instruction blocks.",
                "https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-caching.html",
            ),
            Rule(
                "AWS-AGT-002", "Bedrock Agents not used for managed orchestration",
                "Agent orchestration built on custom Lambda functions; Bedrock Agents provides "
                "managed action groups, session state, and execution trace natively.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: True,
                RuleAction(
                    "Migrate to Amazon Bedrock Agents for fully managed agent orchestration.",
                    "Native session management, action groups, and execution trace logging",
                    "bedrock_agent.invoke_agent(agentId=..., sessionId=..., inputText=...)",
                    "https://docs.aws.amazon.com/bedrock/latest/userguide/agents.html",
                ),
                ["orchestration", "bedrock-agents", "aws"],
            ),
            Rule(
                "AWS-AGT-003", "Bedrock Knowledge Bases not used for RAG",
                "Agent retrieves documents via custom vector store; Bedrock Knowledge Bases "
                "provides managed RAG with OpenSearch, Kendra, or S3 as data sources.",
                Severity.OPTIMIZATION, "memory",
                lambda ctx: (
                    ctx.memory_type == MemoryType.VECTOR
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.RESEARCH,
                        AgentAppType.DATA_PIPELINE,
                    )
                ),
                RuleAction(
                    "Replace custom vector store with Bedrock Knowledge Bases.",
                    "Managed embeddings, chunking, and retrieval — no infra to maintain",
                    "bedrock_agent_runtime.retrieve(knowledgeBaseId=..., retrievalQuery=...)",
                    "https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html",
                ),
                ["rag", "knowledge-base", "aws"],
            ),
            Rule(
                "AWS-AGT-004", "Bedrock Guardrails not configured",
                "Agent I/O bypasses content filtering; Bedrock Guardrails provides "
                "topic blocking, PII redaction, grounding, and word filters managed in console.",
                Severity.CRITICAL, "safety",
                lambda ctx: not ctx.guardrails_enabled,
                RuleAction(
                    "Create a Bedrock Guardrail and apply it to the agent's API calls.",
                    "Prevents policy violations, PII leaks, and hallucinated grounding",
                    "bedrock.apply_guardrail(guardrailIdentifier=..., content=[...])",
                    "https://docs.aws.amazon.com/bedrock/latest/userguide/guardrails.html",
                ),
                ["safety", "guardrails", "aws"],
            ),
            Rule(
                "AWS-AGT-005", "Bedrock Agent Memory not enabled for stateful agent",
                "Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory "
                "provides managed cross-session memory with configurable retention.",
                Severity.OPTIMIZATION, "memory",
                lambda ctx: (
                    ctx.memory_type == MemoryType.NONE
                    and ctx.application_type in (
                        AgentAppType.CUSTOMER_SERVICE,
                        AgentAppType.SALES,
                        AgentAppType.CODING,
                    )
                ),
                RuleAction(
                    "Enable Bedrock Agent Memory for cross-session state management.",
                    "Eliminates custom DynamoDB state code; managed retention policies",
                    "agentAliasId=... with memoryConfiguration={storageType: 'SESSION_SUMMARY'}",
                    "https://docs.aws.amazon.com/bedrock/latest/userguide/agents-configure-memory.html",
                ),
                ["memory", "bedrock-memory", "aws"],
            ),
            Rule(
                "AWS-AGT-006", "Lambda cold starts not mitigated for tool execution",
                "Agent tools implemented as Lambda functions without provisioned concurrency — "
                "cold starts add 500ms–3s latency to the first tool call per run.",
                Severity.WARNING, "performance",
                lambda ctx: (
                    ctx.avg_tool_calls_per_run > 0
                    and "lambda" in ctx.metadata.get("tool_runtime", "").lower()
                ),
                RuleAction(
                    "Use Lambda provisioned concurrency or keep-warm pings for time-sensitive agents.",
                    "Eliminates cold start latency for interactive agent workflows",
                    "aws lambda put-provisioned-concurrency-config --function-name ... --qualifier ...",
                ),
                ["performance", "lambda", "aws"],
            ),
            Rule(
                "AWS-AGT-007", "Multi-agent collaboration not used for complex pipelines",
                "Complex workflows run as a single Bedrock Agent; Bedrock now supports "
                "native multi-agent collaboration (supervisor + subagents) without custom routing.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: (
                    ctx.is_multi_agent is False
                    and ctx.application_type in (
                        AgentAppType.DATA_PIPELINE,
                        AgentAppType.RESEARCH,
                        AgentAppType.WORKFLOW_AUTOMATION,
                    )
                    and ctx.avg_tool_calls_per_run > 6
                ),
                RuleAction(
                    "Decompose into a Bedrock supervisor agent + specialised subagents.",
                    "Better parallelism, specialisation, and independent scaling",
                    "collaborationMode='SUPERVISOR' in agent configuration",
                    "https://docs.aws.amazon.com/bedrock/latest/userguide/agents-multi-agent-collaboration.html",
                ),
                ["multi-agent", "collaboration", "aws"],
            ),
        ]
