"""MicrosoftAgentTuningRuleSet — Azure OpenAI / Copilot Studio agent optimisation.

Microsoft agent strengths:
  • Azure AI Agent Service (fully managed, integrated with Azure ecosystem)
  • Semantic Kernel for enterprise .NET/Python agent orchestration
  • AutoGen for research-grade multi-agent experimentation
  • Azure AI Foundry for agent lifecycle management
  • Provisioned Throughput Units (PTU) for high-volume predictable cost
  • Microsoft 365 Copilot extensibility for enterprise workflow agents
"""
from __future__ import annotations
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.agent.base import BaseAgentTuningRuleSet
from rules_engine.rulesets.agent.context import AgentAppType, AgentType


@RuleSetRegistry.register
class MicrosoftAgentTuningRuleSet(BaseAgentTuningRuleSet):
    ruleset_id   = "agent-microsoft"
    ruleset_name = "Microsoft Azure — Agent Tuning"
    provider     = "microsoft"
    metadata     = {
        "version": "1.0.0",
        "docs": "https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/assistants",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + [
            self._make_caching_rule(
                "MSFT-AGT-001", "Microsoft Azure",
                "Azure OpenAI auto-caches prompt prefixes ≥1024 tokens at 50% discount.",
                "https://learn.microsoft.com/en-us/azure/ai-services/openai/how-to/prompt-caching",
            ),
            Rule(
                "MSFT-AGT-002", "Azure AI Agent Service not used",
                "Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service "
                "provides fully managed execution with built-in thread/file/tool management.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: True,
                RuleAction(
                    "Migrate to Azure AI Agent Service for managed agent infrastructure.",
                    "Eliminates custom orchestration code; native Azure RBAC and monitoring",
                    "agent = project_client.agents.create_agent(model=..., instructions=...)",
                    "https://learn.microsoft.com/en-us/azure/ai-services/agents/overview",
                ),
                ["orchestration", "azure", "microsoft"],
            ),
            Rule(
                "MSFT-AGT-003", "Semantic Kernel not evaluated for .NET/enterprise agents",
                "Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers "
                "when Semantic Kernel provides native plugin architecture and planners.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: ctx.application_type in (
                    AgentAppType.WORKFLOW_AUTOMATION,
                    AgentAppType.DECISION_SUPPORT,
                    AgentAppType.CUSTOMER_SERVICE,
                ),
                RuleAction(
                    "Evaluate Semantic Kernel for enterprise orchestration with plugin architecture.",
                    "Native Microsoft 365 integration, function calling, and planner strategies",
                    "kernel = Kernel(); kernel.add_plugin(MyPlugin(), 'MyPlugin')",
                    "https://learn.microsoft.com/en-us/semantic-kernel/overview/",
                ),
                ["orchestration", "semantic-kernel", "microsoft"],
            ),
            Rule(
                "MSFT-AGT-004", "AutoGen not evaluated for multi-agent research tasks",
                "Complex multi-agent coordination implemented from scratch; AutoGen provides "
                "battle-tested conversation patterns, group chats, and agent topologies.",
                Severity.OPTIMIZATION, "orchestration",
                lambda ctx: ctx.is_multi_agent and ctx.application_type in (
                    AgentAppType.RESEARCH,
                    AgentAppType.CODING,
                    AgentAppType.DECISION_SUPPORT,
                ),
                RuleAction(
                    "Evaluate AutoGen 0.4 for multi-agent coordination patterns.",
                    "Native group chat, nested chat, and code execution environments",
                    "from autogen import AssistantAgent, UserProxyAgent, GroupChat",
                    "https://microsoft.github.io/autogen/",
                ),
                ["multi-agent", "autogen", "microsoft"],
            ),
            Rule(
                "MSFT-AGT-005", "PTU not used for high-volume agent workloads",
                "High-volume agent deployment billed on pay-per-token; Provisioned "
                "Throughput Units offer 2–3× better cost at sustained high QPS.",
                Severity.WARNING, "cost",
                lambda ctx: ctx.daily_agent_runs > 5000 and ctx.monthly_budget_usd > 0,
                RuleAction(
                    "Evaluate Provisioned Throughput Units (PTU) for >5,000 agent runs/day.",
                    "2–3× better unit economics at scale; predictable monthly cost",
                    "Deploy a PTU deployment in Azure AI Foundry portal",
                    "https://learn.microsoft.com/en-us/azure/ai-services/openai/concepts/provisioned-throughput",
                ),
                ["cost", "ptu", "microsoft"],
            ),
            Rule(
                "MSFT-AGT-006", "Azure Monitor / Application Insights not integrated",
                "Agent runs produce no Azure-native telemetry — no dashboards, "
                "no alerts, no cost attribution by agent run type.",
                Severity.WARNING, "observability",
                lambda ctx: not ctx.observability_enabled,
                RuleAction(
                    "Integrate Azure Monitor + Application Insights for agent telemetry.",
                    "Native Azure dashboards, alerting, and cost attribution",
                    "from azure.monitor.opentelemetry import configure_azure_monitor; configure_azure_monitor()",
                    "https://learn.microsoft.com/en-us/azure/azure-monitor/app/opentelemetry-overview",
                ),
                ["observability", "azure-monitor", "microsoft"],
            ),
            Rule(
                "MSFT-AGT-007", "Content Safety not applied to agent I/O",
                "Agent inputs and outputs bypass Azure AI Content Safety — "
                "no jailbreak detection, no harmful content filtering.",
                Severity.CRITICAL, "safety",
                lambda ctx: not ctx.guardrails_enabled,
                RuleAction(
                    "Apply Azure AI Content Safety to all agent inputs and tool outputs.",
                    "Blocks prompt injection, jailbreaks, and policy violations",
                    "from azure.ai.contentsafety import ContentSafetyClient; client.analyze_text(...)",
                    "https://azure.microsoft.com/en-us/products/ai-services/ai-content-safety",
                ),
                ["safety", "content-safety", "microsoft"],
            ),
        ]
