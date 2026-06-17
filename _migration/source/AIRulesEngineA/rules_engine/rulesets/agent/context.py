"""AgentTuningContext — evaluation context for AI Agent Tuning rule sets.

This context captures every configuration dimension that affects an AI agent's
performance, cost, reliability, and safety across frameworks and providers.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AgentAppType(str, Enum):
    """The primary use-case pattern of the agent."""
    CUSTOMER_SERVICE    = "customer_service"    # Support, helpdesk, FAQ
    DATA_PIPELINE       = "data_pipeline"       # ETL, data extraction, transformation
    RESEARCH            = "research"            # Web research, synthesis, summarisation
    CODING              = "coding"              # Code generation, review, debugging
    CONTENT_CREATION    = "content_creation"    # Writing, editing, media generation
    WORKFLOW_AUTOMATION = "workflow_automation" # Business process, RPA
    DECISION_SUPPORT    = "decision_support"    # Analysis, recommendations, forecasting
    DEVOPS              = "devops"              # CI/CD, infra management, monitoring
    SALES               = "sales"               # CRM, lead qualification, outreach
    SECURITY            = "security"            # Threat detection, incident response
    MULTIMODAL          = "multimodal"          # Vision, audio, document agents
    CUSTOM              = "custom"


class AgentType(str, Enum):
    """The structural pattern of the agent system."""
    SINGLE          = "single"          # One agent handles all tasks
    MULTI_AGENT     = "multi_agent"     # Multiple specialised agents
    HIERARCHICAL    = "hierarchical"    # Orchestrator + subagents
    COLLABORATIVE   = "collaborative"   # Peer agents with shared state
    SUPERVISOR      = "supervisor"      # Supervisor routes to workers
    SEQUENTIAL      = "sequential"      # Agents in a fixed pipeline


class MemoryType(str, Enum):
    """How the agent stores and retrieves past context."""
    NONE        = "none"        # No persistent memory
    BUFFER      = "buffer"      # Simple message buffer (last N turns)
    SUMMARY     = "summary"     # LLM-compressed history
    VECTOR      = "vector"      # Vector store retrieval
    EPISODIC    = "episodic"    # Episode-based retrieval
    SEMANTIC    = "semantic"    # Knowledge-graph / semantic memory
    HYBRID      = "hybrid"      # Combines buffer + vector


class AgentFramework(str, Enum):
    """The orchestration framework powering the agent."""
    LANGCHAIN           = "langchain"
    LLAMAINDEX          = "llamaindex"
    AUTOGEN             = "autogen"
    CREWAI              = "crewai"
    SEMANTIC_KERNEL     = "semantic_kernel"
    BEDROCK_AGENTS      = "bedrock_agents"
    VERTEX_AGENTS       = "vertex_agents"
    OPENAI_ASSISTANTS   = "openai_assistants"
    LLAMA_STACK         = "llama_stack"
    CUSTOM              = "custom"
    NONE                = "none"


@dataclass
class AgentTuningContext:
    """Full configuration context for an AI agent deployment.

    Pass realistic production values for the most actionable recommendations.
    """
    # ── Identity ────────────────────────────────────────────────────────────
    provider: str = ""               # e.g. "anthropic", "openai", "google"
    model: str = ""                  # e.g. "claude-sonnet-4-6", "gpt-4.1"
    framework: AgentFramework = AgentFramework.CUSTOM
    agent_type: AgentType = AgentType.SINGLE
    application_type: AgentAppType = AgentAppType.CUSTOM

    # ── Tool & execution config ─────────────────────────────────────────────
    tool_count: int = 0              # Total tools available to the agent
    avg_tool_calls_per_run: float = 0.0   # Avg tool invocations per agent run
    parallel_tool_calls: bool = False     # Can tools run concurrently?
    dynamic_tool_selection: bool = False  # Agent selects tools at runtime
    structured_tool_output: bool = False  # Tools return typed/schema'd responses
    tool_timeout_ms: int = 0             # 0 = no timeout configured
    retry_on_tool_failure: bool = False   # Retry failed tool calls
    max_iterations: int = 0              # 0 = unlimited (loop risk!)

    # ── Memory & state ──────────────────────────────────────────────────────
    memory_type: MemoryType = MemoryType.NONE
    memory_compression_enabled: bool = False  # Compress/summarise memory
    checkpoint_enabled: bool = False          # Can resume from last checkpoint
    agent_state_tokens: int = 0              # Tokens in current agent state/memory

    # ── Planning & reasoning ────────────────────────────────────────────────
    planning_enabled: bool = False       # Structured plan before execution
    reflection_enabled: bool = False     # Self-evaluation / critique loops
    goal_decomposition: bool = False     # Break goals into sub-tasks
    extended_thinking: bool = False      # Provider reasoning tokens enabled

    # ── Token & cost config ─────────────────────────────────────────────────
    token_budget_per_run: int = 0        # 0 = no per-run token budget
    avg_input_tokens_per_run: int = 0
    avg_output_tokens_per_run: int = 0
    avg_tool_response_tokens: int = 0
    daily_agent_runs: int = 0
    monthly_budget_usd: float = 0.0
    orchestrator_model: str = ""         # Model used for orchestrator (if hierarchical)
    subagent_model: str = ""             # Model used for subagents (if hierarchical)

    # ── Safety & governance ─────────────────────────────────────────────────
    guardrails_enabled: bool = False      # Input/output safety filters
    human_in_the_loop: bool = False       # Human approval for high-stakes actions
    observability_enabled: bool = False   # Tracing / logging / metrics
    audit_logging: bool = False           # Immutable audit trail

    # ── Optimisations ───────────────────────────────────────────────────────
    prompt_caching_enabled: bool = False
    cache_hit_rate: float = 0.0
    model_routing_enabled: bool = False   # Route sub-tasks to cheaper models
    streaming_enabled: bool = False       # Stream agent output to client
    fallback_model_enabled: bool = False  # Fallback when primary model fails
    context_compression_enabled: bool = False  # Compress long contexts mid-run

    # ── Misc ────────────────────────────────────────────────────────────────
    metadata: dict[str, Any] = field(default_factory=dict)

    # ── Computed properties ─────────────────────────────────────────────────
    @property
    def total_tokens_per_run(self) -> int:
        tool_tokens = int(self.avg_tool_calls_per_run * self.avg_tool_response_tokens)
        return self.avg_input_tokens_per_run + self.avg_output_tokens_per_run + tool_tokens

    @property
    def monthly_token_volume(self) -> int:
        return self.total_tokens_per_run * self.daily_agent_runs * 30

    @property
    def is_multi_agent(self) -> bool:
        return self.agent_type in (
            AgentType.MULTI_AGENT, AgentType.HIERARCHICAL,
            AgentType.COLLABORATIVE, AgentType.SUPERVISOR,
        )

    @property
    def high_tool_count(self) -> bool:
        return self.tool_count > 20

    def __str__(self) -> str:
        return (
            f"AgentTuningContext(provider={self.provider!r}, model={self.model!r}, "
            f"framework={self.framework.value}, type={self.agent_type.value}, "
            f"app={self.application_type.value}, tools={self.tool_count})"
        )
