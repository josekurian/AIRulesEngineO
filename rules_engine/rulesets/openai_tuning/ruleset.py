"""OpenAITuningRuleSet — OpenAI/Codex coding optimization rules."""
from __future__ import annotations

from typing import Callable

from rules_engine.core.registry import RuleSetRegistry
from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.ruleset import BaseRuleSet
from rules_engine.rulesets.openai_tuning.context import OpenAITuningContext
from rules_engine.rulesets.openai_tuning.data import OPENAI_TUNING_RULES

_SEVERITY_MAP = {
    "critical": Severity.CRITICAL,
    "warning": Severity.WARNING,
    "optimization": Severity.OPTIMIZATION,
    "info": Severity.INFO,
}


def _condition_map() -> dict[str, Callable[[OpenAITuningContext], bool]]:
    return {
        "latest_model_for_coding": lambda ctx: ctx.is_coding_workflow and not ctx.uses_latest_gpt_model(),
        "responses_for_reasoning": lambda ctx: (
            (ctx.is_new_project or ctx.is_reasoning_workflow or ctx.is_tool_heavy)
            and not ctx.is_responses_like()
        ),
        "reasoning_effort_missing": lambda ctx: ctx.is_reasoning_workflow and not ctx.reasoning_effort,
        "latency_reasoning_none": lambda ctx: (
            ctx.is_latency_sensitive
            and ctx.reasoning_effort in {"none", "minimal"}
            and (ctx.is_tool_heavy or ctx.is_coding_workflow or ctx.is_agentic_workflow)
        ),
        "max_output_tokens_missing": lambda ctx: ctx.is_reasoning_workflow and ctx.max_output_tokens <= 0,
        "reasoning_buffer_low": lambda ctx: (
            ctx.is_reasoning_workflow
            and (ctx.is_tool_heavy or ctx.is_long_running)
            and 0 < ctx.reserved_reasoning_and_output_tokens < 25_000
        ),
        "incomplete_unhandled": lambda ctx: ctx.is_reasoning_workflow and not ctx.handles_incomplete_responses,
        "state_strategy_missing": lambda ctx: ctx.needs_state_strategy() and ctx.state_strategy in {"", "none", "transcript"},
        "reasoning_items_dropped": lambda ctx: (
            ctx.is_reasoning_workflow
            and ctx.uses_tools()
            and ctx.state_strategy == "manual_items"
            and not ctx.preserves_reasoning_items
        ),
        "zdr_encrypted_reasoning_missing": lambda ctx: (
            ctx.data_retention_requirement == "zdr"
            and ctx.needs_state_strategy()
            and (ctx.store_enabled or not ctx.encrypted_reasoning_included)
        ),
        "phase_not_preserved": lambda ctx: (
            ctx.is_responses_like()
            and (ctx.is_long_running or ctx.is_tool_heavy)
            and ctx.state_strategy == "manual_items"
            and not ctx.preserves_phase_values
        ),
        "outcome_first_missing": lambda ctx: ctx.is_coding_workflow and not ctx.outcome_first_prompt,
        "success_criteria_missing": lambda ctx: ctx.is_coding_workflow and not ctx.success_criteria_defined,
        "stop_conditions_missing": lambda ctx: (
            (ctx.is_long_running or ctx.is_tool_heavy)
            and not ctx.stop_conditions_defined
        ),
        "over_prescribed_process": lambda ctx: (
            ctx.prompt_contains_step_by_step_process
            and ctx.outcome_first_prompt
            and ctx.success_criteria_defined
        ),
        "current_date_unneeded": lambda ctx: ctx.current_date_in_prompt,
        "structured_outputs_missing": lambda ctx: (
            ctx.requires_structured_output
            and not ctx.uses_structured_outputs
        ),
        "json_mode_instead_of_structured": lambda ctx: (
            ctx.requires_structured_output
            and ctx.uses_json_mode
            and not ctx.uses_structured_outputs
        ),
        "structured_refusal_unhandled": lambda ctx: (
            ctx.uses_structured_outputs
            and not ctx.handles_structured_refusals
        ),
        "cache_prefix_unstable": lambda ctx: (
            (ctx.is_tool_heavy or ctx.is_multi_turn)
            and not (ctx.stable_prompt_prefix and ctx.dynamic_context_at_end)
        ),
        "prompt_cache_key_missing": lambda ctx: (
            (ctx.is_tool_heavy or ctx.is_multi_turn)
            and ctx.stable_prompt_prefix
            and not ctx.prompt_cache_key_configured
        ),
        "cached_tokens_not_logged": lambda ctx: (
            (ctx.prompt_cache_key_configured or ctx.stable_prompt_prefix)
            and not ctx.logs_cached_tokens
        ),
        "conversation_summary_missing": lambda ctx: (
            (ctx.is_long_running or ctx.is_multi_turn)
            and ctx.is_agentic_workflow
            and not ctx.conversation_summary_memory
        ),
        "response_cache_missing": lambda ctx: (
            ctx.repeated_queries_expected and not ctx.response_cache_enabled
        ),
        "rag_relevance_missing": lambda ctx: (
            ctx.rag_enabled and not ctx.rag_relevance_filtering
        ),
        "batch_processing_missing": lambda ctx: (
            ctx.async_batch_candidate and not ctx.batch_processing_enabled
        ),
        "query_classification_missing": lambda ctx: (
            ctx.mixed_complexity_queries and not ctx.query_classification_enabled
        ),
        "tool_search_missing": lambda ctx: ctx.tool_count > 20 and not ctx.tool_search_enabled,
        "hosted_tools_missing": lambda ctx: ctx.uses_tools() and not ctx.hosted_tools_used_where_fit,
        "tool_descriptions_incomplete": lambda ctx: ctx.uses_tools() and (
            not ctx.tool_descriptions_complete or not ctx.tool_side_effects_classified
        ),
        "mcp_policy_missing": lambda ctx: ctx.mcp_servers_configured and (
            not ctx.mcp_tool_allowlists or not ctx.mcp_approval_modes
        ),
        "mcp_timeouts_missing": lambda ctx: ctx.mcp_servers_configured and not ctx.mcp_timeouts_configured,
        "agents_sdk_missing": lambda ctx: (
            ctx.owns_orchestration_state
            and ctx.is_agentic_workflow
            and ctx.api_surface != "agents_sdk"
            and not ctx.uses_agents_sdk
        ),
        "agents_md_missing": lambda ctx: ctx.is_coding_workflow and not ctx.agents_md_present,
        "agents_md_verification_missing": lambda ctx: ctx.agents_md_present and not (
            ctx.agents_md_has_setup
            and ctx.agents_md_has_test_commands
            and ctx.agents_md_has_done_when
        ),
        "instructions_too_large": lambda ctx: not ctx.instructions_under_byte_limit,
        "unsafe_permissions": lambda ctx: ctx.high_risk_environment and (
            ctx.sandbox_mode == "danger-full-access" or ctx.approval_policy == "never"
        ),
        "rules_files_missing": lambda ctx: ctx.high_risk_environment and not ctx.rules_files_enabled,
        "hooks_missing": lambda ctx: ctx.high_risk_environment and (not ctx.hooks_enabled or not ctx.hooks_trusted),
        "plan_goal_missing": lambda ctx: (
            (ctx.is_long_running or ctx.is_tool_heavy)
            and ctx.is_coding_workflow
            and not ctx.goal_or_plan_used_for_complex_work
        ),
        "tests_required_missing": lambda ctx: ctx.is_coding_workflow and not ctx.tests_run_required,
        "diff_review_missing": lambda ctx: ctx.is_coding_workflow and not ctx.diff_review_required,
        "observability_missing": lambda ctx: ctx.is_agentic_workflow and (
            not ctx.observability_enabled or not ctx.traces_include_tool_calls
        ),
        "eval_rollout_missing": lambda ctx: not (
            ctx.golden_evals_defined
            and ctx.canary_rollout_plan
            and ctx.rollback_plan
            and ctx.metrics_track_latency_cost_quality
        ),
        "compaction_missing": lambda ctx: ctx.is_long_running and not (
            ctx.compaction_strategy and ctx.compaction_preserves_state
        ),
    }


@RuleSetRegistry.register
class OpenAITuningRuleSet(BaseRuleSet):
    """OpenAI and Codex coding-agent optimization rules."""

    ruleset_id = "openai-tuning"
    ruleset_name = "OpenAI Codex Coding Optimization"
    provider = "openai"
    metadata = {
        "version": "1.0",
        "source_catalog": "OpenAI latest model/API docs + Codex manual + enterprise tuning manuals",
        "rule_count": len(OPENAI_TUNING_RULES),
    }

    def _build_rules(self) -> list[Rule]:
        predicates = _condition_map()
        rules: list[Rule] = []
        for entry in OPENAI_TUNING_RULES:
            condition_key = entry["condition_key"]
            rules.append(
                Rule(
                    entry["id"],
                    entry["name"],
                    entry["description"],
                    _SEVERITY_MAP[entry["severity"]],
                    entry["category"],
                    predicates[condition_key],
                    RuleAction(
                        entry["recommendation"],
                        "",
                        entry["implementation_hint"],
                        entry["documentation_url"],
                    ),
                    list(entry["tags"]),
                )
            )
        return rules
