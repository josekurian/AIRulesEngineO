"""Evaluation context for OpenAI/Codex coding optimization rules.

The OpenAITuning domain models practical checks for Codex coding workflows and
OpenAI API-backed coding agents. It intentionally keeps facts explicit so a
caller can populate the context from config files, prompts, traces, or platform
inventory without coupling this package to one scanner.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


ApiSurface = Literal["responses", "chat_completions", "assistants", "agents_sdk", "codex"]
ReasoningEffort = Literal["none", "minimal", "low", "medium", "high", "xhigh", ""]
StateStrategy = Literal["previous_response_id", "manual_items", "conversations_api", "transcript", "none", ""]
SandboxMode = Literal["read-only", "workspace-write", "danger-full-access", "unknown", ""]
ApprovalPolicy = Literal["untrusted", "on-request", "on-failure", "never", "unknown", ""]


@dataclass
class OpenAITuningContext:
    """Runtime/configuration facts for OpenAI and Codex tuning checks."""

    # Workload shape
    is_new_project: bool = True
    is_coding_workflow: bool = True
    is_agentic_workflow: bool = True
    is_reasoning_workflow: bool = True
    is_tool_heavy: bool = False
    is_long_running: bool = False
    is_multi_turn: bool = False
    is_latency_sensitive: bool = False
    requires_structured_output: bool = False
    high_risk_environment: bool = False
    data_retention_requirement: Literal["standard", "zdr", "regional", "unknown"] = "standard"

    # Model and API configuration
    model: str = "gpt-5.5"
    api_surface: ApiSurface = "responses"
    reasoning_effort: ReasoningEffort = "medium"
    text_verbosity: Literal["low", "medium", "high", ""] = "medium"
    max_output_tokens: int = 0
    reserved_reasoning_and_output_tokens: int = 0
    handles_incomplete_responses: bool = False
    state_strategy: StateStrategy = ""
    store_enabled: bool = True
    encrypted_reasoning_included: bool = False
    preserves_reasoning_items: bool = False
    preserves_phase_values: bool = False

    # Prompting and output contracts
    outcome_first_prompt: bool = False
    success_criteria_defined: bool = False
    stop_conditions_defined: bool = False
    prompt_contains_step_by_step_process: bool = False
    current_date_in_prompt: bool = False
    uses_structured_outputs: bool = False
    prompt_embeds_output_schema: bool = False
    uses_json_mode: bool = False
    handles_structured_refusals: bool = False

    # Prompt caching
    stable_prompt_prefix: bool = False
    dynamic_context_at_end: bool = False
    prompt_cache_key_configured: bool = False
    logs_cached_tokens: bool = False
    response_cache_enabled: bool = False
    conversation_summary_memory: bool = False
    query_classification_enabled: bool = False
    rag_enabled: bool = False
    rag_relevance_filtering: bool = False
    batch_processing_enabled: bool = False
    repeated_queries_expected: bool = False
    async_batch_candidate: bool = False
    mixed_complexity_queries: bool = False

    # Tools, MCP, and orchestration
    tool_count: int = 0
    tool_search_enabled: bool = False
    hosted_tools_used_where_fit: bool = False
    tool_descriptions_complete: bool = False
    tool_side_effects_classified: bool = False
    mcp_servers_configured: bool = False
    mcp_tool_allowlists: bool = False
    mcp_approval_modes: bool = False
    mcp_timeouts_configured: bool = False
    uses_agents_sdk: bool = False
    owns_orchestration_state: bool = False
    subagents_used_for_parallel_read_work: bool = False
    parallel_write_conflict_controls: bool = False

    # Codex repository and runtime controls
    agents_md_present: bool = False
    agents_md_has_setup: bool = False
    agents_md_has_test_commands: bool = False
    agents_md_has_done_when: bool = False
    instructions_under_byte_limit: bool = True
    sandbox_mode: SandboxMode = "unknown"
    approval_policy: ApprovalPolicy = "unknown"
    rules_files_enabled: bool = False
    hooks_enabled: bool = False
    hooks_trusted: bool = False
    goal_or_plan_used_for_complex_work: bool = False

    # Verification, observability, and rollout
    tests_run_required: bool = False
    diff_review_required: bool = False
    observability_enabled: bool = False
    traces_include_tool_calls: bool = False
    golden_evals_defined: bool = False
    canary_rollout_plan: bool = False
    rollback_plan: bool = False
    metrics_track_latency_cost_quality: bool = False
    compaction_strategy: bool = False
    compaction_preserves_state: bool = False

    metadata: dict[str, Any] = field(default_factory=dict)

    def uses_latest_gpt_model(self) -> bool:
        """Return True when the context uses the current documented default."""
        return self.model == "gpt-5.5" or self.model == "gpt-5.5-pro"

    def is_responses_like(self) -> bool:
        return self.api_surface in {"responses", "agents_sdk", "codex"}

    def needs_state_strategy(self) -> bool:
        return self.is_multi_turn or self.is_tool_heavy or self.is_long_running

    def uses_tools(self) -> bool:
        return self.tool_count > 0 or self.is_tool_heavy or self.mcp_servers_configured

    def __str__(self) -> str:
        return (
            "OpenAITuningContext("
            f"model={self.model!r}, api_surface={self.api_surface!r}, "
            f"reasoning_effort={self.reasoning_effort!r}, tool_count={self.tool_count})"
        )
