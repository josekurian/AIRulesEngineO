from rules_engine import RulesEngine
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.openai_tuning import (
    OpenAITuningContext,
    OpenAITuningRuleSet,
    OpenAITuningRuleSetRegistry,
)


def setup_function():
    RuleSetRegistry.clear()


def _compliant_context() -> OpenAITuningContext:
    return OpenAITuningContext(
        is_new_project=True,
        is_coding_workflow=True,
        is_agentic_workflow=True,
        is_reasoning_workflow=True,
        is_tool_heavy=True,
        is_long_running=True,
        is_multi_turn=True,
        is_latency_sensitive=False,
        requires_structured_output=True,
        high_risk_environment=True,
        data_retention_requirement="zdr",
        model="gpt-5.5",
        api_surface="agents_sdk",
        reasoning_effort="medium",
        text_verbosity="low",
        max_output_tokens=32_000,
        reserved_reasoning_and_output_tokens=25_000,
        handles_incomplete_responses=True,
        state_strategy="manual_items",
        store_enabled=False,
        encrypted_reasoning_included=True,
        preserves_reasoning_items=True,
        preserves_phase_values=True,
        outcome_first_prompt=True,
        success_criteria_defined=True,
        stop_conditions_defined=True,
        uses_structured_outputs=True,
        handles_structured_refusals=True,
        stable_prompt_prefix=True,
        dynamic_context_at_end=True,
        prompt_cache_key_configured=True,
        logs_cached_tokens=True,
        response_cache_enabled=True,
        conversation_summary_memory=True,
        query_classification_enabled=True,
        rag_enabled=True,
        rag_relevance_filtering=True,
        batch_processing_enabled=True,
        repeated_queries_expected=True,
        async_batch_candidate=True,
        mixed_complexity_queries=True,
        tool_count=12,
        hosted_tools_used_where_fit=True,
        tool_descriptions_complete=True,
        tool_side_effects_classified=True,
        mcp_servers_configured=True,
        mcp_tool_allowlists=True,
        mcp_approval_modes=True,
        mcp_timeouts_configured=True,
        uses_agents_sdk=True,
        owns_orchestration_state=True,
        agents_md_present=True,
        agents_md_has_setup=True,
        agents_md_has_test_commands=True,
        agents_md_has_done_when=True,
        instructions_under_byte_limit=True,
        sandbox_mode="workspace-write",
        approval_policy="on-request",
        rules_files_enabled=True,
        hooks_enabled=True,
        hooks_trusted=True,
        goal_or_plan_used_for_complex_work=True,
        tests_run_required=True,
        diff_review_required=True,
        observability_enabled=True,
        traces_include_tool_calls=True,
        golden_evals_defined=True,
        canary_rollout_plan=True,
        rollback_plan=True,
        metrics_track_latency_cost_quality=True,
        compaction_strategy=True,
        compaction_preserves_state=True,
    )


def test_openai_tuning_registry_registers_ruleset():
    ruleset = OpenAITuningRuleSetRegistry.get()

    assert isinstance(ruleset, OpenAITuningRuleSet)
    assert ruleset.ruleset_id == "openai-tuning"
    assert len(ruleset.rules) == 45
    assert "openai-tuning" in OpenAITuningRuleSetRegistry.catalog()


def test_compliant_context_has_no_violations():
    report = OpenAITuningRuleSet().evaluate(_compliant_context())

    assert report.violation_count == 0
    assert report.passed_count == 45


def test_risky_context_surfaces_expected_findings():
    ctx = OpenAITuningContext(
        model="gpt-4.1",
        api_surface="chat_completions",
        reasoning_effort="none",
        is_latency_sensitive=True,
        is_tool_heavy=True,
        is_long_running=True,
        is_multi_turn=True,
        requires_structured_output=True,
        data_retention_requirement="zdr",
        tool_count=25,
        mcp_servers_configured=True,
        high_risk_environment=True,
        sandbox_mode="danger-full-access",
        approval_policy="never",
        owns_orchestration_state=True,
    )

    result = OpenAITuningRuleSet().evaluate(ctx)
    violated_ids = {violation.rule_id for violation in result.violations}

    assert "OAI-TUNE-001" in violated_ids
    assert "OAI-TUNE-002" in violated_ids
    assert "OAI-TUNE-010" in violated_ids
    assert "OAI-TUNE-023" in violated_ids
    assert "OAI-TUNE-026" in violated_ids
    assert "OAI-TUNE-032" in violated_ids
    assert result.violation_count >= 20


def test_cost_optimization_context_surfaces_new_image_inspired_findings():
    ctx = _compliant_context()
    ctx.conversation_summary_memory = False
    ctx.response_cache_enabled = False
    ctx.rag_relevance_filtering = False
    ctx.batch_processing_enabled = False
    ctx.query_classification_enabled = False

    result = OpenAITuningRuleSet().evaluate(ctx)
    violated_ids = {violation.rule_id for violation in result.violations}

    assert "OAI-TUNE-041" in violated_ids
    assert "OAI-TUNE-042" in violated_ids
    assert "OAI-TUNE-043" in violated_ids
    assert "OAI-TUNE-044" in violated_ids
    assert "OAI-TUNE-045" in violated_ids


def test_rules_engine_can_evaluate_openai_tuning_domain():
    engine = RulesEngine().register_ruleset(OpenAITuningRuleSetRegistry.get())

    report = engine.evaluate(_compliant_context())

    assert report.total_violations == 0
    assert report.results[0].ruleset_id == "openai-tuning"
