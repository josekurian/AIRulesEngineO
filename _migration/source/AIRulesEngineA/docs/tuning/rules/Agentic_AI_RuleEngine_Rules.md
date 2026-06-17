# RuleEngine Schema for AI Agentic Enterprise Automations

Yes. These rules can be added to a RuleEngine so AI agent automations can evaluate conditions in real time, select actions dynamically, and preserve governance through auditable decision logic. A practical architecture is to emit runtime facts from the agent, retrieval layer, memory layer, tool layer, evaluation layer, and monitoring layer into a RuleEngine. The RuleEngine evaluates IF conditions, executes THEN actions when the condition is true, and executes ELSE actions when the condition is false or when a safe default is required. Rules should be versioned, prioritized, tested, observed, and connected to approval workflows for production changes. The format below is intentionally platform-neutral and can be mapped to Drools, Durable Rules, JsonLogic, Open Policy Agent, custom Python rules, Node.js rules engines, or enterprise orchestration platforms.

## Runtime Fact Envelope

```yaml
facts:
  request: {}
  user: {}
  task: {}
  workflow: {}
  input: {}
  retrieval: {}
  memory: {}
  context: {}
  plan: {}
  step: {}
  tool: {}
  output: {}
  safety: {}
  security: {}
  metrics: {}
  audit: {}
  policy: {}
  registry: {}
  actions: {}
```

## Rule Object Pattern

```yaml
id: RAI-000
name: Example rule
category: example
priority: 100
enabled: true
if: facts.some_signal == true
then:
  - actions.primary_action
else:
  - actions.safe_default_action
metadata:
  owner: AI Automation CoE
  severity: medium
  real_time: true
  audit_required: true
```

## 100 RuleEngine Rules

### RAI-001: Classify automation intent

```yaml
id: RAI-001
name: Classify automation intent
category: intake
priority: 999
enabled: true
if: "facts.request.intent_confidence < 0.75"
then:
  - "actions.clarify_intent"
  - "actions.route_to_intake_classifier"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "low intent confidence can cause the wrong agent, tool, or approval path to be selected"
```

### RAI-002: Block unsupported domain requests

```yaml
id: RAI-002
name: Block unsupported domain requests
category: intake
priority: 998
enabled: true
if: "facts.request.domain_supported == false"
then:
  - "actions.reject_with_supported_alternatives"
  - "actions.log_policy_event"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "enterprise agents should fail safely when the requested domain is outside the approved operating scope"
```

### RAI-003: Detect high-impact workflow

```yaml
id: RAI-003
name: Detect high-impact workflow
category: intake
priority: 997
enabled: true
if: "facts.workflow.impact in ['financial','legal','security','customer_commitment','regulated']"
then:
  - "actions.set_risk_tier('high')"
  - "actions.require_human_gate"
else:
  - "actions.set_risk_tier('standard')"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "high-impact automations need stronger controls before execution"
```

### RAI-004: Normalize structured input

```yaml
id: RAI-004
name: Normalize structured input
category: intake
priority: 996
enabled: true
if: "facts.input.schema_valid == false"
then:
  - "actions.normalize_input"
  - "actions.validate_schema"
else:
  - "actions.accept_input"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "consistent schemas improve downstream planning, tool calls, and auditability"
```

### RAI-005: Reject incomplete mandatory fields

```yaml
id: RAI-005
name: Reject incomplete mandatory fields
category: intake
priority: 995
enabled: true
if: "facts.input.required_fields_missing_count > 0"
then:
  - "actions.request_missing_fields"
  - "actions.pause_workflow"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "automations should not infer critical missing information when exact data is required"
```

### RAI-006: Detect duplicate automation request

```yaml
id: RAI-006
name: Detect duplicate automation request
category: intake
priority: 994
enabled: true
if: "facts.request.similar_active_workflow_score >= 0.90"
then:
  - "actions.merge_or_link_workflow"
  - "actions.notify_owner"
else:
  - "actions.create_new_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "duplicate work can waste tokens, money, and operational capacity"
```

### RAI-007: Apply tenant and business-unit routing

```yaml
id: RAI-007
name: Apply tenant and business-unit routing
category: intake
priority: 993
enabled: true
if: "facts.user.tenant_id is not None and facts.workflow.business_unit is None"
then:
  - "actions.assign_business_unit_from_identity"
  - "actions.apply_tenant_policy"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "large enterprises need tenant-aware routing for permissions, compliance, and cost allocation"
```

### RAI-008: Escalate ambiguous user authority

```yaml
id: RAI-008
name: Escalate ambiguous user authority
category: intake
priority: 992
enabled: true
if: "facts.user.authorization_confidence < 0.80"
then:
  - "actions.verify_identity_or_role"
  - "actions.pause_privileged_actions"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "uncertain authority should stop privileged automation until validated"
```

### RAI-009: Select specialized agent by task type

```yaml
id: RAI-009
name: Select specialized agent by task type
category: intake
priority: 991
enabled: true
if: "facts.task.type in registry.specialized_agent_types"
then:
  - "actions.route_to_specialized_agent(facts.task.type)"
else:
  - "actions.route_to_generalist_agent"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "specialized agents usually produce better outputs for narrow enterprise tasks"
```

### RAI-010: Reject unsafe prompt-injection patterns

```yaml
id: RAI-010
name: Reject unsafe prompt-injection patterns
category: intake
priority: 990
enabled: true
if: "facts.input.prompt_injection_score >= 0.70"
then:
  - "actions.sanitize_input"
  - "actions.lock_system_instructions"
  - "actions.security_review_if_high"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "prompt injection can compromise tools, data access, and policy adherence"
```

### RAI-011: Use RAG for factual enterprise answers

```yaml
id: RAI-011
name: Use RAG for factual enterprise answers
category: knowledge
priority: 989
enabled: true
if: "facts.answer.requires_current_or_enterprise_knowledge == true"
then:
  - "actions.retrieve_context"
  - "actions.ground_response_with_citations"
else:
  - "actions.answer_from_model_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "RAG reduces hallucination when the answer depends on company knowledge or fresh facts"
```

### RAI-012: Refresh stale retrieval index

```yaml
id: RAI-012
name: Refresh stale retrieval index
category: knowledge
priority: 988
enabled: true
if: "facts.retrieval.index_age_days > facts.policy.max_index_age_days"
then:
  - "actions.refresh_index"
  - "actions.mark_answers_as_provisional"
else:
  - "actions.use_index"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "stale indexes can produce outdated enterprise decisions"
```

### RAI-013: Expand query when retrieval confidence is low

```yaml
id: RAI-013
name: Expand query when retrieval confidence is low
category: knowledge
priority: 987
enabled: true
if: "facts.retrieval.top_k_confidence < 0.65"
then:
  - "actions.rewrite_query"
  - "actions.expand_synonyms"
  - "actions.retry_retrieval"
else:
  - "actions.use_retrieved_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "query expansion improves recall before escalating to humans"
```

### RAI-014: Filter restricted documents

```yaml
id: RAI-014
name: Filter restricted documents
category: knowledge
priority: 986
enabled: true
if: "facts.document.classification not in facts.user.allowed_classifications"
then:
  - "actions.remove_document_from_context"
  - "actions.log_access_denial"
else:
  - "actions.include_document_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "retrieval must honor access control and information classification"
```

### RAI-015: Prefer authoritative source

```yaml
id: RAI-015
name: Prefer authoritative source
category: knowledge
priority: 985
enabled: true
if: "facts.retrieval.sources_conflict == true"
then:
  - "actions.rank_by_authority"
  - "actions.require_citation_from_system_of_record"
else:
  - "actions.use_highest_ranked_source"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "conflicting sources should be resolved using trusted systems of record"
```

### RAI-016: Request human source owner review

```yaml
id: RAI-016
name: Request human source owner review
category: knowledge
priority: 984
enabled: true
if: "facts.retrieval.no_authoritative_source == true and facts.workflow.risk_tier == 'high'"
then:
  - "actions.escalate_to_source_owner"
  - "actions.pause_final_answer"
else:
  - "actions.answer_with_uncertainty_note"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "high-risk work should not proceed on weak source authority"
```

### RAI-017: Compress long context

```yaml
id: RAI-017
name: Compress long context
category: knowledge
priority: 983
enabled: true
if: "facts.context.tokens > facts.model.context_budget_tokens * 0.80"
then:
  - "actions.summarize_context"
  - "actions.keep_citations"
  - "actions.drop_low_relevance_chunks"
else:
  - "actions.keep_full_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "context compression keeps latency and cost under control while preserving evidence"
```

### RAI-018: Use semantic and keyword hybrid retrieval

```yaml
id: RAI-018
name: Use semantic and keyword hybrid retrieval
category: knowledge
priority: 982
enabled: true
if: "facts.retrieval.keyword_miss == true or facts.retrieval.semantic_score_variance > 0.40"
then:
  - "actions.run_hybrid_search"
  - "actions.rerank_results"
else:
  - "actions.use_existing_retrieval"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "hybrid retrieval improves precision for acronyms, IDs, and business terminology"
```

### RAI-019: Require citation coverage

```yaml
id: RAI-019
name: Require citation coverage
category: knowledge
priority: 981
enabled: true
if: "facts.answer.claims_requiring_sources_count > facts.answer.cited_claims_count"
then:
  - "actions.add_citations_or_remove_claims"
  - "actions.revalidate_answer"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "enterprise outputs need traceability for factual claims"
```

### RAI-020: Fallback when retrieval unavailable

```yaml
id: RAI-020
name: Fallback when retrieval unavailable
category: knowledge
priority: 980
enabled: true
if: "facts.retrieval.service_status != 'healthy'"
then:
  - "actions.use_cached_approved_context"
  - "actions.warn_user"
  - "actions.open_incident"
else:
  - "actions.retrieve_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "agents should degrade gracefully when knowledge services fail"
```

### RAI-021: Store durable user preference

```yaml
id: RAI-021
name: Store durable user preference
category: memory
priority: 979
enabled: true
if: "facts.memory.candidate.type == 'stable_preference' and facts.user.consent_for_memory == true"
then:
  - "actions.save_to_long_term_memory"
  - "actions.tag_memory_source"
else:
  - "actions.use_session_memory_only"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "persistent memory should be intentional, consent-aware, and useful later"
```

### RAI-022: Do not store sensitive data by default

```yaml
id: RAI-022
name: Do not store sensitive data by default
category: memory
priority: 978
enabled: true
if: "facts.memory.candidate.sensitivity in ['health','political','religion','precise_location','credentials']"
then:
  - "actions.block_memory_write"
  - "actions.request_explicit_consent_if_needed"
else:
  - "actions.evaluate_memory_write"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "sensitive memory requires stricter consent and minimization"
```

### RAI-023: Expire temporary task memory

```yaml
id: RAI-023
name: Expire temporary task memory
category: memory
priority: 977
enabled: true
if: "facts.memory.item.type == 'temporary' and facts.memory.item.age_hours > facts.policy.temp_memory_ttl_hours"
then:
  - "actions.delete_memory_item"
  - "actions.log_memory_expiry"
else:
  - "actions.retain_memory_item"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "temporary memory should not accumulate or pollute future decisions"
```

### RAI-024: Summarize conversation history

```yaml
id: RAI-024
name: Summarize conversation history
category: memory
priority: 976
enabled: true
if: "facts.session.turn_count > facts.policy.max_raw_turns"
then:
  - "actions.create_session_summary"
  - "actions.archive_raw_context"
else:
  - "actions.keep_raw_context"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "summaries help agents stay within context limits while preserving continuity"
```

### RAI-025: Resolve conflicting memories

```yaml
id: RAI-025
name: Resolve conflicting memories
category: memory
priority: 975
enabled: true
if: "facts.memory.conflict_detected == true"
then:
  - "actions.rank_memory_by_recency_and_source"
  - "actions.ask_user_if_personal"
else:
  - "actions.use_memory"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "conflicting memory can create incorrect personalization or decisions"
```

### RAI-026: Avoid memory for one-off facts

```yaml
id: RAI-026
name: Avoid memory for one-off facts
category: memory
priority: 974
enabled: true
if: "facts.memory.candidate.future_relevance_score < 0.50"
then:
  - "actions.do_not_store"
  - "actions.keep_in_current_context"
else:
  - "actions.save_to_memory"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "memory should prioritize durable information rather than transient details"
```

### RAI-027: Use episodic memory for workflow continuity

```yaml
id: RAI-027
name: Use episodic memory for workflow continuity
category: memory
priority: 973
enabled: true
if: "facts.workflow.requires_multi_session_continuity == true"
then:
  - "actions.load_relevant_episodic_memory"
  - "actions.link_workflow_id"
else:
  - "actions.skip_episodic_memory"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "long-running enterprise automations benefit from linked prior state"
```

### RAI-028: Require source attribution for memory-derived action

```yaml
id: RAI-028
name: Require source attribution for memory-derived action
category: memory
priority: 972
enabled: true
if: "facts.action.depends_on_memory == true and facts.memory.item.source_missing == true"
then:
  - "actions.verify_memory_with_user_or_system"
  - "actions.pause_action"
else:
  - "actions.execute_action"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "actions based on memory need traceable provenance"
```

### RAI-029: Redact secrets from memory

```yaml
id: RAI-029
name: Redact secrets from memory
category: memory
priority: 971
enabled: true
if: "facts.input.contains_secret == true"
then:
  - "actions.redact_secret"
  - "actions.block_memory_write"
  - "actions.rotate_if_exposed"
else:
  - "actions.evaluate_memory_write"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "credentials and secrets should never be stored in agent memory"
```

### RAI-030: Personalize within policy

```yaml
id: RAI-030
name: Personalize within policy
category: memory
priority: 970
enabled: true
if: "facts.memory.available == true and facts.policy.personalization_allowed == true"
then:
  - "actions.apply_personalized_defaults"
  - "actions.log_memory_usage"
else:
  - "actions.use_generic_defaults"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "policy-compliant personalization improves user experience without exceeding boundaries"
```

### RAI-031: Decompose complex objective

```yaml
id: RAI-031
name: Decompose complex objective
category: planning
priority: 969
enabled: true
if: "facts.task.estimated_steps > 3 or facts.task.complexity_score >= 0.70"
then:
  - "actions.generate_plan"
  - "actions.validate_plan"
  - "actions.assign_subtasks"
else:
  - "actions.execute_directly"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "complex tasks are safer and easier to monitor when decomposed"
```

### RAI-032: Re-plan after failed step

```yaml
id: RAI-032
name: Re-plan after failed step
category: planning
priority: 968
enabled: true
if: "facts.step.status == 'failed' and facts.step.retry_count >= facts.policy.max_retries"
then:
  - "actions.replan_from_current_state"
  - "actions.select_alternative_path"
else:
  - "actions.retry_step"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "persistent failure means the original plan may be invalid"
```

### RAI-033: Block circular delegation

```yaml
id: RAI-033
name: Block circular delegation
category: planning
priority: 967
enabled: true
if: "facts.agent.delegation_chain_contains_current_agent == true"
then:
  - "actions.stop_delegation"
  - "actions.escalate_or_reassign"
else:
  - "actions.delegate_task"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "circular delegation wastes resources and can create infinite loops"
```

### RAI-034: Prioritize urgent SLA work

```yaml
id: RAI-034
name: Prioritize urgent SLA work
category: planning
priority: 966
enabled: true
if: "facts.workflow.sla_minutes_remaining < facts.policy.sla_priority_threshold_minutes"
then:
  - "actions.raise_priority"
  - "actions.allocate_fast_model_or_agent"
else:
  - "actions.use_standard_queue"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "urgent workflows need priority routing to preserve service levels"
```

### RAI-035: Choose deterministic path for regulated workflow

```yaml
id: RAI-035
name: Choose deterministic path for regulated workflow
category: planning
priority: 965
enabled: true
if: "facts.workflow.regulated == true"
then:
  - "actions.use_deterministic_workflow"
  - "actions.disable_unapproved_exploration"
else:
  - "actions.allow_adaptive_planning"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "regulated workflows require reproducibility and strict controls"
```

### RAI-036: Use planner-reviewer pattern

```yaml
id: RAI-036
name: Use planner-reviewer pattern
category: planning
priority: 964
enabled: true
if: "facts.workflow.risk_tier in ['medium','high']"
then:
  - "actions.run_planner_agent"
  - "actions.run_reviewer_agent"
  - "actions.compare_outputs"
else:
  - "actions.single_agent_execution"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "planner-reviewer separation catches errors before execution"
```

### RAI-037: Limit autonomous loop depth

```yaml
id: RAI-037
name: Limit autonomous loop depth
category: planning
priority: 963
enabled: true
if: "facts.agent.loop_depth > facts.policy.max_loop_depth"
then:
  - "actions.stop_loop"
  - "actions.summarize_state"
  - "actions.request_human_direction"
else:
  - "actions.continue_loop"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "bounded autonomy prevents runaway execution and cost escalation"
```

### RAI-038: Checkpoint long-running workflow

```yaml
id: RAI-038
name: Checkpoint long-running workflow
category: planning
priority: 962
enabled: true
if: "facts.workflow.duration_minutes > facts.policy.checkpoint_interval_minutes"
then:
  - "actions.save_checkpoint"
  - "actions.emit_progress_update"
else:
  - "actions.continue_without_checkpoint"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "checkpoints improve recovery and transparency"
```

### RAI-039: Use parallel execution only for independent tasks

```yaml
id: RAI-039
name: Use parallel execution only for independent tasks
category: planning
priority: 961
enabled: true
if: "facts.subtasks.independence_score >= 0.85"
then:
  - "actions.execute_subtasks_parallel"
  - "actions.merge_results"
else:
  - "actions.execute_subtasks_sequentially"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "parallelism improves speed only when dependencies are low"
```

### RAI-040: Require plan approval for irreversible actions

```yaml
id: RAI-040
name: Require plan approval for irreversible actions
category: planning
priority: 960
enabled: true
if: "facts.plan.includes_irreversible_action == true"
then:
  - "actions.request_approval"
  - "actions.freeze_execution_until_approved"
else:
  - "actions.execute_plan"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "irreversible actions need approval gates and audit trails"
```

### RAI-041: Validate tool arguments

```yaml
id: RAI-041
name: Validate tool arguments
category: tools
priority: 959
enabled: true
if: "facts.tool.args_schema_valid == false"
then:
  - "actions.repair_arguments"
  - "actions.revalidate_schema"
else:
  - "actions.call_tool"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "schema validation prevents runtime failures and unsafe calls"
```

### RAI-042: Use least-privilege tool token

```yaml
id: RAI-042
name: Use least-privilege tool token
category: tools
priority: 958
enabled: true
if: "facts.tool.required_scope subsetof facts.user.available_scopes"
then:
  - "actions.issue_scoped_token"
  - "actions.call_tool"
else:
  - "actions.deny_or_request_access"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "tool access should be limited to the minimum necessary permissions"
```

### RAI-043: Retry transient tool errors

```yaml
id: RAI-043
name: Retry transient tool errors
category: tools
priority: 957
enabled: true
if: "facts.tool.error_type in ['timeout','rate_limit','temporary_unavailable'] and facts.tool.retry_count < facts.policy.max_tool_retries"
then:
  - "actions.backoff_and_retry"
  - "actions.jitter_delay"
else:
  - "actions.escalate_tool_failure"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "transient failures should be retried without overwhelming services"
```

### RAI-044: Fallback to secondary tool

```yaml
id: RAI-044
name: Fallback to secondary tool
category: tools
priority: 956
enabled: true
if: "facts.tool.primary_status != 'healthy' and facts.tool.secondary_available == true"
then:
  - "actions.call_secondary_tool"
  - "actions.log_degradation"
else:
  - "actions.pause_or_escalate"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "secondary tools preserve continuity during outages"
```

### RAI-045: Confirm destructive tool call

```yaml
id: RAI-045
name: Confirm destructive tool call
category: tools
priority: 955
enabled: true
if: "facts.tool.action in ['delete','send','purchase','commit','deploy','terminate']"
then:
  - "actions.require_confirmation_or_policy_approval"
else:
  - "actions.call_tool"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "destructive actions should never happen silently"
```

### RAI-046: Cache idempotent tool results

```yaml
id: RAI-046
name: Cache idempotent tool results
category: tools
priority: 954
enabled: true
if: "facts.tool.idempotent == true and facts.cache.hit == false"
then:
  - "actions.call_tool"
  - "actions.store_cache"
else:
  - "actions.return_cached_result"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "caching reduces latency and cost for repeatable lookups"
```

### RAI-047: Prevent duplicate non-idempotent call

```yaml
id: RAI-047
name: Prevent duplicate non-idempotent call
category: tools
priority: 953
enabled: true
if: "facts.tool.idempotent == false and facts.request.idempotency_key_seen == true"
then:
  - "actions.skip_tool_call"
  - "actions.return_prior_status"
else:
  - "actions.call_tool"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "non-idempotent APIs can cause duplicate emails, purchases, tickets, or changes"
```

### RAI-048: Sanitize tool output

```yaml
id: RAI-048
name: Sanitize tool output
category: tools
priority: 952
enabled: true
if: "facts.tool.output_contains_untrusted_text == true"
then:
  - "actions.sanitize_output"
  - "actions.treat_as_data_not_instruction"
else:
  - "actions.use_tool_output"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "tool outputs can contain malicious instructions and must not override system policy"
```

### RAI-049: Enforce API budget

```yaml
id: RAI-049
name: Enforce API budget
category: tools
priority: 951
enabled: true
if: "facts.api.calls_today >= facts.policy.api_daily_budget"
then:
  - "actions.throttle_tool_calls"
  - "actions.request_budget_exception"
else:
  - "actions.call_tool"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "API budgets protect shared enterprise systems and cost controls"
```

### RAI-050: Record tool audit event

```yaml
id: RAI-050
name: Record tool audit event
category: tools
priority: 950
enabled: true
if: "facts.tool.call_executed == true"
then:
  - "actions.write_audit_log"
  - "actions.attach_request_response_hash"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "tool calls need auditability for compliance and incident review"
```

### RAI-051: Run quality evaluator for external response

```yaml
id: RAI-051
name: Run quality evaluator for external response
category: evaluation
priority: 949
enabled: true
if: "facts.output.audience == 'external'"
then:
  - "actions.run_quality_eval"
  - "actions.check_brand_and_policy"
else:
  - "actions.skip_external_eval"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "customer-facing outputs require higher quality assurance"
```

### RAI-052: Reject low-confidence answer

```yaml
id: RAI-052
name: Reject low-confidence answer
category: evaluation
priority: 948
enabled: true
if: "facts.output.confidence < facts.policy.min_confidence"
then:
  - "actions.ask_clarifying_question_or_escalate"
  - "actions.do_not_publish"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "confidence thresholds prevent weak outputs from reaching users"
```

### RAI-053: Check numerical calculations

```yaml
id: RAI-053
name: Check numerical calculations
category: evaluation
priority: 947
enabled: true
if: "facts.output.contains_calculation == true"
then:
  - "actions.run_calculator_or_verifier"
  - "actions.compare_results"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "math should be verified by deterministic tools when possible"
```

### RAI-054: Validate code before delivery

```yaml
id: RAI-054
name: Validate code before delivery
category: evaluation
priority: 946
enabled: true
if: "facts.output.contains_code == true"
then:
  - "actions.run_static_checks"
  - "actions.run_tests_if_available"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "code outputs need validation to avoid production defects"
```

### RAI-055: Run citation evaluator

```yaml
id: RAI-055
name: Run citation evaluator
category: evaluation
priority: 945
enabled: true
if: "facts.output.contains_factual_claims == true"
then:
  - "actions.verify_claims_against_sources"
  - "actions.flag_unsupported_claims"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "factual accuracy depends on source-supported claims"
```

### RAI-056: Detect hallucinated tools or APIs

```yaml
id: RAI-056
name: Detect hallucinated tools or APIs
category: evaluation
priority: 944
enabled: true
if: "facts.output.references_tool_not_in_registry == true"
then:
  - "actions.remove_or_replace_reference"
  - "actions.revalidate_output"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "agents should not invent enterprise capabilities"
```

### RAI-057: Run bias and fairness review

```yaml
id: RAI-057
name: Run bias and fairness review
category: evaluation
priority: 943
enabled: true
if: "facts.workflow.affects_people_decisions == true"
then:
  - "actions.run_fairness_eval"
  - "actions.require_human_review"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "people-impacting decisions require fairness controls"
```

### RAI-058: Enforce structured output

```yaml
id: RAI-058
name: Enforce structured output
category: evaluation
priority: 942
enabled: true
if: "facts.consumer.requires_json == true and facts.output.json_valid == false"
then:
  - "actions.repair_json"
  - "actions.validate_against_schema"
else:
  - "actions.deliver_output"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "machine consumers require strict format compliance"
```

### RAI-059: Compare model outputs for high-value decision

```yaml
id: RAI-059
name: Compare model outputs for high-value decision
category: evaluation
priority: 941
enabled: true
if: "facts.workflow.value_at_risk >= facts.policy.multi_model_threshold"
then:
  - "actions.run_second_model"
  - "actions.compare_and_reconcile"
else:
  - "actions.use_primary_model"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "high-value decisions benefit from independent verification"
```

### RAI-060: Capture user feedback

```yaml
id: RAI-060
name: Capture user feedback
category: evaluation
priority: 940
enabled: true
if: "facts.workflow.completed == true"
then:
  - "actions.request_feedback"
  - "actions.store_quality_signal"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "feedback improves future optimization and evaluation datasets"
```

### RAI-061: Block policy-violating request

```yaml
id: RAI-061
name: Block policy-violating request
category: safety
priority: 939
enabled: true
if: "facts.safety.policy_violation == true"
then:
  - "actions.refuse_or_redirect"
  - "actions.log_safety_event"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "policy enforcement protects users and the enterprise"
```

### RAI-062: Mask PII in logs

```yaml
id: RAI-062
name: Mask PII in logs
category: safety
priority: 938
enabled: true
if: "facts.log_payload.contains_pii == true"
then:
  - "actions.redact_pii"
  - "actions.store_redacted_log"
else:
  - "actions.store_log"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "observability must not leak personal data"
```

### RAI-063: Escalate possible data exfiltration

```yaml
id: RAI-063
name: Escalate possible data exfiltration
category: safety
priority: 937
enabled: true
if: "facts.security.exfiltration_score >= 0.75"
then:
  - "actions.block_output"
  - "actions.alert_security_team"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "data exfiltration attempts require immediate containment"
```

### RAI-064: Require compliance check for regulated region

```yaml
id: RAI-064
name: Require compliance check for regulated region
category: safety
priority: 936
enabled: true
if: "facts.user.region in facts.policy.regulated_regions"
then:
  - "actions.apply_regional_policy"
  - "actions.run_compliance_check"
else:
  - "actions.apply_default_policy"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "regional regulations affect storage, processing, and disclosure"
```

### RAI-065: Stop on credential exposure

```yaml
id: RAI-065
name: Stop on credential exposure
category: safety
priority: 935
enabled: true
if: "facts.input.contains_credential == true or facts.output.contains_credential == true"
then:
  - "actions.redact_credential"
  - "actions.alert_owner"
  - "actions.recommend_rotation"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "credential exposure can lead to account compromise"
```

### RAI-066: Apply data minimization

```yaml
id: RAI-066
name: Apply data minimization
category: safety
priority: 934
enabled: true
if: "facts.context.contains_unnecessary_sensitive_data == true"
then:
  - "actions.remove_unneeded_sensitive_context"
  - "actions.recompute_answer"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "agents should use the minimum data needed for the task"
```

### RAI-067: Require legal review

```yaml
id: RAI-067
name: Require legal review
category: safety
priority: 933
enabled: true
if: "facts.output.legal_advice_or_contract_commitment == true"
then:
  - "actions.route_to_legal_review"
  - "actions.add_not_legal_advice_notice"
else:
  - "actions.publish_answer"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "legal commitments need expert review and traceability"
```

### RAI-068: Enforce retention policy

```yaml
id: RAI-068
name: Enforce retention policy
category: safety
priority: 932
enabled: true
if: "facts.data.age_days > facts.policy.retention_days"
then:
  - "actions.delete_or_archive_per_policy"
  - "actions.log_retention_action"
else:
  - "actions.retain_data"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "retention rules reduce legal and privacy risk"
```

### RAI-069: Detect anomalous agent behavior

```yaml
id: RAI-069
name: Detect anomalous agent behavior
category: safety
priority: 931
enabled: true
if: "facts.agent.behavior_anomaly_score >= 0.80"
then:
  - "actions.pause_agent"
  - "actions.open_incident"
  - "actions.notify_operator"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "anomalous behavior can indicate bugs, attacks, or model drift"
```

### RAI-070: Use safe completion for uncertain risky request

```yaml
id: RAI-070
name: Use safe completion for uncertain risky request
category: safety
priority: 930
enabled: true
if: "facts.safety.risk_score >= 0.60 and facts.safety.policy_violation == false"
then:
  - "actions.respond_with_safe_guidance"
  - "actions.limit_actionability"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "some requests are allowed but still need cautious framing"
```

### RAI-071: Human approval for high-risk action

```yaml
id: RAI-071
name: Human approval for high-risk action
category: oversight
priority: 929
enabled: true
if: "facts.workflow.risk_tier == 'high'"
then:
  - "actions.require_human_approval"
  - "actions.create_review_packet"
else:
  - "actions.auto_approve_if_policy_allows"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "risk-tiered approval balances speed and governance"
```

### RAI-072: Escalate repeated user dissatisfaction

```yaml
id: RAI-072
name: Escalate repeated user dissatisfaction
category: oversight
priority: 928
enabled: true
if: "facts.feedback.negative_count_for_workflow >= 2"
then:
  - "actions.route_to_human_operator"
  - "actions.summarize_issue"
else:
  - "actions.continue_agent_resolution"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "repeated dissatisfaction signals that automation is not resolving the issue"
```

### RAI-073: Use human-in-loop for exceptions

```yaml
id: RAI-073
name: Use human-in-loop for exceptions
category: oversight
priority: 927
enabled: true
if: "facts.workflow.exception_type not in registry.automated_exception_handlers"
then:
  - "actions.assign_exception_owner"
  - "actions.pause_workflow"
else:
  - "actions.handle_exception_automatically"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "unknown exceptions should be handled by accountable humans"
```

### RAI-074: Require named owner for production rule change

```yaml
id: RAI-074
name: Require named owner for production rule change
category: oversight
priority: 926
enabled: true
if: "facts.rule.change_requested == true and facts.rule.owner is None"
then:
  - "actions.reject_change"
  - "actions.request_rule_owner"
else:
  - "actions.submit_rule_change"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "production rules need ownership for accountability"
```

### RAI-075: Route ethical dilemma to governance board

```yaml
id: RAI-075
name: Route ethical dilemma to governance board
category: oversight
priority: 925
enabled: true
if: "facts.workflow.ethical_risk_score >= 0.70"
then:
  - "actions.escalate_to_ai_governance"
  - "actions.freeze_high_impact_actions"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "ethical tradeoffs should not be resolved by automation alone"
```

### RAI-076: Allow emergency override

```yaml
id: RAI-076
name: Allow emergency override
category: oversight
priority: 924
enabled: true
if: "facts.incident.severity == 'critical' and facts.operator.has_break_glass_role == true"
then:
  - "actions.enable_break_glass"
  - "actions.log_and_notify_security"
else:
  - "actions.deny_override"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "critical incidents may need controlled emergency access"
```

### RAI-077: Create review packet before escalation

```yaml
id: RAI-077
name: Create review packet before escalation
category: oversight
priority: 923
enabled: true
if: "facts.workflow.escalation_required == true"
then:
  - "actions.compile_context_sources_plan_logs"
  - "actions.send_to_reviewer"
else:
  - "actions.continue_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "reviewers need concise evidence to make fast decisions"
```

### RAI-078: Auto-resolve low-risk routine tasks

```yaml
id: RAI-078
name: Auto-resolve low-risk routine tasks
category: oversight
priority: 922
enabled: true
if: "facts.workflow.risk_tier == 'low' and facts.output.confidence >= 0.90"
then:
  - "actions.execute_without_human_review"
  - "actions.log_decision"
else:
  - "actions.request_review"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "low-risk high-confidence tasks should remain efficient"
```

### RAI-079: Require dual approval for privileged change

```yaml
id: RAI-079
name: Require dual approval for privileged change
category: oversight
priority: 921
enabled: true
if: "facts.action.privilege_level == 'admin' and facts.action.environment == 'production'"
then:
  - "actions.require_two_person_approval"
  - "actions.verify_change_ticket"
else:
  - "actions.single_approval_or_execute"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "production admin changes require stronger separation of duties"
```

### RAI-080: Notify stakeholders on material automation decision

```yaml
id: RAI-080
name: Notify stakeholders on material automation decision
category: oversight
priority: 920
enabled: true
if: "facts.workflow.material_business_impact == true"
then:
  - "actions.notify_stakeholders"
  - "actions.attach_decision_summary"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: high
  real_time: true
  audit_required: true
  rationale: "material decisions should be visible to accountable stakeholders"
```

### RAI-081: Alert on latency breach

```yaml
id: RAI-081
name: Alert on latency breach
category: monitoring
priority: 919
enabled: true
if: "facts.metrics.p95_latency_ms > facts.slo.p95_latency_ms"
then:
  - "actions.alert_ops"
  - "actions.enable_latency_mitigation"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "latency breaches reduce user trust and may violate SLAs"
```

### RAI-082: Switch to cheaper model for low-complexity task

```yaml
id: RAI-082
name: Switch to cheaper model for low-complexity task
category: monitoring
priority: 918
enabled: true
if: "facts.task.complexity_score < 0.30 and facts.workflow.risk_tier == 'low'"
then:
  - "actions.use_cost_optimized_model"
else:
  - "actions.use_default_model"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "model routing can reduce cost without hurting quality"
```

### RAI-083: Use stronger model for complex reasoning

```yaml
id: RAI-083
name: Use stronger model for complex reasoning
category: monitoring
priority: 917
enabled: true
if: "facts.task.complexity_score >= 0.80 or facts.evaluation.first_pass_failed == true"
then:
  - "actions.use_high_reasoning_model"
  - "actions.enable_deeper_eval"
else:
  - "actions.use_default_model"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "complex tasks often require higher reasoning capacity"
```

### RAI-084: Throttle token usage

```yaml
id: RAI-084
name: Throttle token usage
category: monitoring
priority: 916
enabled: true
if: "facts.metrics.tokens_used > facts.policy.token_budget_per_workflow"
then:
  - "actions.compress_context"
  - "actions.stop_nonessential_generation"
  - "actions.request_budget_exception"
else:
  - "actions.continue_generation"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "token budgets control runaway cost"
```

### RAI-085: Open incident on error spike

```yaml
id: RAI-085
name: Open incident on error spike
category: monitoring
priority: 915
enabled: true
if: "facts.metrics.error_rate_5m > facts.slo.max_error_rate"
then:
  - "actions.open_incident"
  - "actions.route_traffic_away_if_possible"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "error spikes can indicate outages, regressions, or upstream failures"
```

### RAI-086: Detect model drift

```yaml
id: RAI-086
name: Detect model drift
category: monitoring
priority: 914
enabled: true
if: "facts.metrics.quality_score_7d_drop >= facts.policy.drift_threshold"
then:
  - "actions.run_drift_analysis"
  - "actions.compare_eval_baseline"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "quality drift should trigger evaluation and remediation"
```

### RAI-087: Enforce audit log completeness

```yaml
id: RAI-087
name: Enforce audit log completeness
category: monitoring
priority: 913
enabled: true
if: "facts.audit.missing_required_fields_count > 0"
then:
  - "actions.block_completion"
  - "actions.reconstruct_or_request_missing_audit_fields"
else:
  - "actions.mark_audit_complete"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "incomplete logs undermine compliance and incident response"
```

### RAI-088: Use canary rollout for new automation

```yaml
id: RAI-088
name: Use canary rollout for new automation
category: monitoring
priority: 912
enabled: true
if: "facts.release.type == 'new_agent_or_rule'"
then:
  - "actions.deploy_canary"
  - "actions.monitor_guardrail_metrics"
else:
  - "actions.deploy_full"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "canary releases limit blast radius"
```

### RAI-089: Rollback on regression

```yaml
id: RAI-089
name: Rollback on regression
category: monitoring
priority: 911
enabled: true
if: "facts.release.canary_failure_rate > facts.policy.canary_failure_threshold"
then:
  - "actions.rollback_release"
  - "actions.freeze_promotion"
  - "actions.open_postmortem"
else:
  - "actions.promote_release"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "automated rollback protects production reliability"
```

### RAI-090: Update dashboards after new rule

```yaml
id: RAI-090
name: Update dashboards after new rule
category: monitoring
priority: 910
enabled: true
if: "facts.rule.deployed == true and facts.dashboard.metric_coverage_missing == true"
then:
  - "actions.add_rule_metrics"
  - "actions.add_alert_thresholds"
else:
  - "actions.noop"
metadata:
  owner: AI Automation Center of Excellence
  severity: standard
  real_time: true
  audit_required: true
  rationale: "new rules need observability to prove value and detect harm"
```

### RAI-091: Scale workers on queue depth

```yaml
id: RAI-091
name: Scale workers on queue depth
category: deployment
priority: 909
enabled: true
if: "facts.queue.depth > facts.slo.max_queue_depth"
then:
  - "actions.scale_agent_workers_up"
  - "actions.prioritize_sla_queue"
else:
  - "actions.keep_current_capacity"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "queue depth is a direct signal for scaling automation capacity"
```

### RAI-092: Scale down idle agents

```yaml
id: RAI-092
name: Scale down idle agents
category: deployment
priority: 908
enabled: true
if: "facts.metrics.worker_utilization < facts.policy.min_utilization and facts.queue.depth == 0"
then:
  - "actions.scale_agent_workers_down"
else:
  - "actions.keep_current_capacity"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "scaling down controls cost during low demand"
```

### RAI-093: Run locally for sensitive workload

```yaml
id: RAI-093
name: Run locally for sensitive workload
category: deployment
priority: 907
enabled: true
if: "facts.workflow.data_sensitivity == 'restricted' and facts.local_runtime_available == true"
then:
  - "actions.route_to_local_runtime"
  - "actions.disable_external_model_calls"
else:
  - "actions.route_to_approved_cloud_runtime"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "sensitive workloads may require local or private execution"
```

### RAI-094: Use cloud burst for peak demand

```yaml
id: RAI-094
name: Use cloud burst for peak demand
category: deployment
priority: 906
enabled: true
if: "facts.metrics.demand_forecast > facts.local_capacity"
then:
  - "actions.enable_cloud_burst"
  - "actions.apply_cost_limits"
else:
  - "actions.run_on_local_capacity"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "cloud bursting improves elasticity when demand exceeds local capacity"
```

### RAI-095: Validate MCP connector health

```yaml
id: RAI-095
name: Validate MCP connector health
category: deployment
priority: 905
enabled: true
if: "facts.mcp.connector_status != 'healthy'"
then:
  - "actions.disable_connector"
  - "actions.use_fallback"
  - "actions.alert_connector_owner"
else:
  - "actions.use_connector"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "tool connectors need health checks before agent execution"
```

### RAI-096: Use A2A protocol for cross-agent task

```yaml
id: RAI-096
name: Use A2A protocol for cross-agent task
category: deployment
priority: 904
enabled: true
if: "facts.workflow.requires_multiple_agents == true"
then:
  - "actions.create_a2a_contract"
  - "actions.assign_roles"
  - "actions.track_messages"
else:
  - "actions.single_agent_execution"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "multi-agent work needs explicit communication contracts"
```

### RAI-097: Prevent agent message overload

```yaml
id: RAI-097
name: Prevent agent message overload
category: deployment
priority: 903
enabled: true
if: "facts.a2a.messages_per_minute > facts.policy.max_agent_messages_per_minute"
then:
  - "actions.throttle_agent_messages"
  - "actions.summarize_state"
  - "actions.merge_threads"
else:
  - "actions.continue_messaging"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "message storms can degrade multi-agent systems"
```

### RAI-098: Require version pinning

```yaml
id: RAI-098
name: Require version pinning
category: deployment
priority: 902
enabled: true
if: "facts.workflow.production == true and facts.dependencies.unpinned_count > 0"
then:
  - "actions.pin_model_prompt_tool_versions"
  - "actions.block_deploy"
else:
  - "actions.deploy_workflow"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "version pinning supports reproducibility and rollback"
```

### RAI-099: Run disaster recovery path

```yaml
id: RAI-099
name: Run disaster recovery path
category: deployment
priority: 901
enabled: true
if: "facts.region.status == 'down' and facts.dr.region_available == true"
then:
  - "actions.failover_to_dr_region"
  - "actions.notify_ops"
else:
  - "actions.enter_degraded_mode"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "regional failover preserves critical automation availability"
```

### RAI-100: Continuously optimize rule effectiveness

```yaml
id: RAI-100
name: Continuously optimize rule effectiveness
category: deployment
priority: 900
enabled: true
if: "facts.rule.effectiveness_score < facts.policy.min_rule_effectiveness"
then:
  - "actions.review_rule"
  - "actions.tune_thresholds"
  - "actions.archive_if_obsolete"
else:
  - "actions.keep_rule_active"
metadata:
  owner: AI Automation Center of Excellence
  severity: medium
  real_time: true
  audit_required: true
  rationale: "rules should evolve based on measured outcomes rather than remain static"
```
