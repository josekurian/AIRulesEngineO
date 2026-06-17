# Enterprise AI Governance, Workforce, and Agent Automation RuleEngine Catalog

**Version:** 3.0  
**Total Rules:** 559  

This catalog consolidates token optimization, agent automation, enterprise automation, and AI workforce skills rules into one executable Universal RuleEngine format.

## Universal Rule Schema

```json
{
  "rule_id": "string",
  "source": "object",
  "metadata": "object",
  "business_impact": "object",
  "description": "string",
  "facts": "array",
  "conditions": "object",
  "actions": "object",
  "remediation": "object",
  "telemetry": "object",
  "governance": "object",
  "agent_scope": "array",
  "tags": "array",
  "runtime": "object"
}
```

## Runtime Execution Pattern

1. Load the JSON catalog into the RuleEngine runtime.
2. Filter rules by `enabled`, provider, rule type, severity, category, and agent scope.
3. Bind live facts from telemetry, traces, request metadata, model configuration, tool calls, budgets, and workforce systems.
4. Evaluate `conditions` using the selected RuleEngine operators.
5. Execute `actions.then` when conditions match, otherwise execute `actions.else`.
6. Persist telemetry, audit logs, findings, and remediation state.

## Combined Rule Catalog

### URF-0001 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0001
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0002 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0002
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0003 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0003
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0004 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0004
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0005 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0005
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0006 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0006
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0007 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0007
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0008 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0008
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0009 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** google
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0009
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0010 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0010
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0011 - Long-context surcharge threshold breached (Google)

- **Source:** Token+Agent RuleEngine Catalog / GGL-001
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Input exceeds 200,000 tokens on Google. Gemini Pro above 200K: $2->$4/MTok input, $12->$24/MTok output.

```yaml
rule_id: URF-0011
name: "Long-context surcharge threshold breached (Google)"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "input_tokens",
      "operator": "greater_than",
      "value": 200000
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Input exceeds 200,000 tokens on Google. Gemini Pro above 200K: $2->$4/MTok input, $12->$24/MTok output."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "long-context",
        "cost",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0012 - Prompt caching not enabled (Google Gemini)

- **Source:** Token+Agent RuleEngine Catalog / GGL-002
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Google Gemini but not active.

```yaml
rule_id: URF-0012
name: "Prompt caching not enabled (Google Gemini)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Caching available on Google Gemini but not active."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "google gemini"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0013 - Context cache minimum 32K not met

- **Source:** Token+Agent RuleEngine Catalog / GGL-003
- **Type:** token
- **Provider:** google
- **Severity:** info
- **Category:** caching
- **Priority:** 30
- **Description:** Google context caching requires ≥32K tokens; current prefix is smaller.

```yaml
rule_id: URF-0013
name: "Context cache minimum 32K not met"
severity: info
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Google context caching requires \u226532K tokens; current prefix is smaller."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "google",
        "threshold"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0014 - Gemini Pro for tasks suited to Flash

- **Source:** Token+Agent RuleEngine Catalog / GGL-004
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Pro-tier model used where Flash achieves comparable quality at 15–20x lower cost.

```yaml
rule_id: URF-0014
name: "Gemini Pro for tasks suited to Flash"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Pro-tier model used where Flash achieves comparable quality at 15\u201320x lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0015 - Two-pass strategy for long summarization

- **Source:** Token+Agent RuleEngine Catalog / GGL-005
- **Type:** token
- **Provider:** google
- **Severity:** optimization
- **Category:** context-management
- **Priority:** 50
- **Description:** Long docs sent directly to Pro; Flash pre-summarization avoids 200K cliff.

```yaml
rule_id: URF-0015
name: "Two-pass strategy for long summarization"
severity: optimization
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Long docs sent directly to Pro; Flash pre-summarization avoids 200K cliff."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "context-management",
        "two-pass",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0016 - Gemini thinking mode on for simple task

- **Source:** Token+Agent RuleEngine Catalog / GGL-006
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Thinking tokens billed at output rates; no benefit for classification/extraction.

```yaml
rule_id: URF-0016
name: "Gemini thinking mode on for simple task"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Thinking tokens billed at output rates; no benefit for classification/extraction."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0017 - Free tier available for low-volume use

- **Source:** Token+Agent RuleEngine Catalog / GGL-007
- **Type:** token
- **Provider:** google
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Daily requests <500 but budget is set; AI Studio free tier may cover this.

```yaml
rule_id: URF-0017
name: "Free tier available for low-volume use"
severity: info
category: cost-awareness
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Daily requests <500 but budget is set; AI Studio free tier may cover this."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "free-tier",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0018 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0018
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0019 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0019
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0020 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0020
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0021 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0021
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0022 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0022
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0023 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0023
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0024 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0024
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0025 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0025
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0026 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0026
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0027 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0027
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0028 - High traffic — PTUs not evaluated

- **Source:** Token+Agent RuleEngine Catalog / MSFT-001
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** deployment
- **Priority:** 70
- **Description:** 10K+ daily requests but Provisioned Throughput Units not in use.

```yaml
rule_id: URF-0028
name: "High traffic \u2014 PTUs not evaluated"
severity: warning
category: deployment
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "provisioned_capacity_evaluated",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "10K+ daily requests but Provisioned Throughput Units not in use."
    },
    {
      "type": "recommend_remediation",
      "action": "evaluate_provisioned_throughput_or_reserved_capacity"
    },
    {
      "type": "tag_run",
      "tags": [
        "ptu",
        "deployment",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0029 - Azure infra overhead not budgeted

- **Source:** Token+Agent RuleEngine Catalog / MSFT-002
- **Type:** token
- **Provider:** microsoft
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Azure bills run 15–40% higher than per-token rates due to support/networking.

```yaml
rule_id: URF-0029
name: "Azure infra overhead not budgeted"
severity: info
category: cost-awareness
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Azure bills run 15\u201340% higher than per-token rates due to support/networking."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost-awareness",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0030 - GPT-4o for tasks suited to GPT-5-nano

- **Source:** Token+Agent RuleEngine Catalog / MSFT-003
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** GPT-4o ($2.50/$10) used for tasks GPT-5-nano ($0.05/$0.40) handles well.

```yaml
rule_id: URF-0030
name: "GPT-4o for tasks suited to GPT-5-nano"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "GPT-4o ($2.50/$10) used for tasks GPT-5-nano ($0.05/$0.40) handles well."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0031 - High error rate — rate limit handling missing

- **Source:** Token+Agent RuleEngine Catalog / MSFT-004
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Error rate >5% suggests rate-limit errors with inadequate retry logic.

```yaml
rule_id: URF-0031
name: "High error rate \u2014 rate limit handling missing"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "retry_rate",
      "operator": "greater_than",
      "value": 5.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Error rate >5% suggests rate-limit errors with inadequate retry logic."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "rate-limit",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0032 - Private endpoint egress costs not tracked

- **Source:** Token+Agent RuleEngine Catalog / MSFT-005
- **Type:** token
- **Provider:** microsoft
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** High-volume app with private endpoints - egress fees not in per-token pricing.

```yaml
rule_id: URF-0032
name: "Private endpoint egress costs not tracked"
severity: info
category: cost-awareness
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "High-volume app with private endpoints - egress fees not in per-token pricing."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost-awareness",
        "networking",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0033 - Prompt caching not enabled (Azure OpenAI)

- **Source:** Token+Agent RuleEngine Catalog / MSFT-006
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Azure OpenAI but not active.

```yaml
rule_id: URF-0033
name: "Prompt caching not enabled (Azure OpenAI)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Caching available on Azure OpenAI but not active."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "azure openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0034 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0034
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0035 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0035
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0036 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0036
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0037 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0037
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0038 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0038
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0039 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0039
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0040 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0040
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0041 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0041
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0042 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0042
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0043 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0043
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0044 - Long-context surcharge threshold breached (OpenAI)

- **Source:** Token+Agent RuleEngine Catalog / OAI-001
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Input exceeds 272,000 tokens on OpenAI. GPT-5.4 above 272K: $5.00/MTok instead of $2.50 - 2x surcharge.

```yaml
rule_id: URF-0044
name: "Long-context surcharge threshold breached (OpenAI)"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "input_tokens",
      "operator": "greater_than",
      "value": 272000
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Input exceeds 272,000 tokens on OpenAI. GPT-5.4 above 272K: $5.00/MTok instead of $2.50 - 2x surcharge."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "long-context",
        "cost",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0045 - Prompt below 1,024 tokens — no auto-caching

- **Source:** Token+Agent RuleEngine Catalog / OAI-002
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** caching
- **Priority:** 50
- **Description:** OpenAI auto-caches ≥1,024 token prompts; current prompts are shorter.

```yaml
rule_id: URF-0045
name: "Prompt below 1,024 tokens \u2014 no auto-caching"
severity: optimization
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "OpenAI auto-caches \u22651,024 token prompts; current prompts are shorter."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0046 - Output token ratio unusually high

- **Source:** Token+Agent RuleEngine Catalog / OAI-003
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** Output >80% of input tokens. GPT output costs 6–12x more than input.

```yaml
rule_id: URF-0046
name: "Output token ratio unusually high"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "greater_than",
      "value": 80.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Output >80% of input tokens. GPT output costs 6\u201312x more than input."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0047 - GPT-5.5/Pro used for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / OAI-004
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** GPT-5.5 ($5/$30) or Pro ($15/$120) used where GPT-5 Mini suffices.

```yaml
rule_id: URF-0047
name: "GPT-5.5/Pro used for simple tasks"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "model_selection",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "GPT-5.5 ($5/$30) or Pro ($15/$120) used where GPT-5 Mini suffices."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0048 - Flex processing tier not used for batch workloads

- **Source:** Token+Agent RuleEngine Catalog / OAI-005
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** batch-processing
- **Priority:** 50
- **Description:** Flex combines batch rates + prompt caching for maximum savings.

```yaml
rule_id: URF-0048
name: "Flex processing tier not used for batch workloads"
severity: optimization
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Flex combines batch rates + prompt caching for maximum savings."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "flex",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0049 - Fine-tuning not evaluated for high-volume repetitive task

- **Source:** Token+Agent RuleEngine Catalog / OAI-006
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** High volume + fine-tuning available, but no fine-tuned model in use.

```yaml
rule_id: URF-0049
name: "Fine-tuning not evaluated for high-volume repetitive task"
severity: optimization
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "High volume + fine-tuning available, but no fine-tuned model in use."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "fine-tuning",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0050 - o-series reasoning model for non-reasoning task

- **Source:** Token+Agent RuleEngine Catalog / OAI-007
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** o1/o3/o4 model used for task that doesn't need chain-of-thought reasoning.

```yaml
rule_id: URF-0050
name: "o-series reasoning model for non-reasoning task"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "o1/o3/o4 model used for task that doesn't need chain-of-thought reasoning."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "reasoning",
        "o-series",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0051 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0051
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0052 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0052
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0053 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0053
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0054 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0054
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0055 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0055
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0056 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0056
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0057 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0057
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0058 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0058
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0059 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0059
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0060 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0060
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0061 - Rerank API not used in RAG pipeline

- **Source:** Token+Agent RuleEngine Catalog / COH-001
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** rag
- **Priority:** 70
- **Description:** RAG active but Rerank not applied - too many documents sent to generation model.

```yaml
rule_id: URF-0061
name: "Rerank API not used in RAG pipeline"
severity: warning
category: rag
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "RAG active but Rerank not applied - too many documents sent to generation model."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "rerank",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0062 - Command R+ for standard RAG — Command R may suffice

- **Source:** Token+Agent RuleEngine Catalog / COH-002
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** Command R+ in use; Command R is optimized for RAG at lower cost.

```yaml
rule_id: URF-0062
name: "Command R+ for standard RAG \u2014 Command R may suffice"
severity: optimization
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Command R+ in use; Command R is optimized for RAG at lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0063 - Manual doc injection instead of Cohere Connectors

- **Source:** Token+Agent RuleEngine Catalog / COH-003
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** rag
- **Priority:** 50
- **Description:** Documents manually pasted into context; native connector API is more efficient.

```yaml
rule_id: URF-0063
name: "Manual doc injection instead of Cohere Connectors"
severity: optimization
category: rag
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Documents manually pasted into context; native connector API is more efficient."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "connectors",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0064 - Embeddings regenerated on every request

- **Source:** Token+Agent RuleEngine Catalog / COH-004
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** embedding
- **Priority:** 70
- **Description:** Cohere Embed called repeatedly for same static documents - should be pre-computed.

```yaml
rule_id: URF-0064
name: "Embeddings regenerated on every request"
severity: warning
category: embedding
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "embedding_cache_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Cohere Embed called repeatedly for same static documents - should be pre-computed."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "embedding",
        "caching",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0065 - Embeddings generated one document at a time

- **Source:** Token+Agent RuleEngine Catalog / COH-005
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Cohere Embed called per-document; batch embedding is far more efficient.

```yaml
rule_id: URF-0065
name: "Embeddings generated one document at a time"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Cohere Embed called per-document; batch embedding is far more efficient."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "embedding",
        "batch",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0066 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0066
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0067 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0067
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0068 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0068
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0069 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0069
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0070 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0070
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0071 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0071
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0072 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0072
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0073 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0073
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0074 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** xai
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0074
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0075 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0075
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0076 - Live web search enabled — adding token overhead

- **Source:** Token+Agent RuleEngine Catalog / XAI-001
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Each search result injects tokens; wasteful for static knowledge tasks.

```yaml
rule_id: URF-0076
name: "Live web search enabled \u2014 adding token overhead"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Each search result injects tokens; wasteful for static knowledge tasks."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "search",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0077 - Grok-3 for tasks suited to Grok-3-mini

- **Source:** Token+Agent RuleEngine Catalog / XAI-002
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Full Grok-3 used where Grok-3-mini provides comparable quality at lower cost.

```yaml
rule_id: URF-0077
name: "Grok-3 for tasks suited to Grok-3-mini"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Full Grok-3 used where Grok-3-mini provides comparable quality at lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0078 - Grok-3-mini reasoning mode for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / XAI-003
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning mode active; thinking tokens billed at output rates for simple tasks.

```yaml
rule_id: URF-0078
name: "Grok-3-mini reasoning mode for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning mode active; thinking tokens billed at output rates for simple tasks."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "reasoning",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0079 - Not using OpenAI SDK compatibility layer

- **Source:** Token+Agent RuleEngine Catalog / XAI-004
- **Type:** token
- **Provider:** xai
- **Severity:** info
- **Category:** implementation
- **Priority:** 30
- **Description:** xAI API is fully OpenAI-compatible; raw HTTP client misses SDK optimizations.

```yaml
rule_id: URF-0079
name: "Not using OpenAI SDK compatibility layer"
severity: info
category: implementation
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "implementation_condition",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "xAI API is fully OpenAI-compatible; raw HTTP client misses SDK optimizations."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "sdk",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0080 - Context window utilization above 80%

- **Source:** Token+Agent RuleEngine Catalog / XAI-005
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Input consuming >80% of Grok context window; risks truncation.

```yaml
rule_id: URF-0080
name: "Context window utilization above 80%"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "input_tokens",
      "operator": "greater_than",
      "value": 80.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Input consuming >80% of Grok context window; risks truncation."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "context-limit",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0081 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0081
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0082 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0082
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0083 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0083
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0084 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0084
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0085 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0085
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0086 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0086
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0087 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0087
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0088 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0088
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0089 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0089
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0090 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0090
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0091 - Prompt caching not enabled (Anthropic)

- **Source:** Token+Agent RuleEngine Catalog / ANTH-001
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Anthropic but not active.

```yaml
rule_id: URF-0091
name: "Prompt caching not enabled (Anthropic)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Caching available on Anthropic but not active."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0092 - Cache hit rate below 60%

- **Source:** Token+Agent RuleEngine Catalog / ANTH-002
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** caching
- **Priority:** 70
- **Description:** Caching enabled but <60% hit rate - stable prefix changes too frequently.

```yaml
rule_id: URF-0092
name: "Cache hit rate below 60%"
severity: warning
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "less_than",
      "value": 60.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Caching enabled but <60% hit rate - stable prefix changes too frequently."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0093 - MessageBatches API not used

- **Source:** Token+Agent RuleEngine Catalog / ANTH-003
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** 50% batch discount available but not in use for async workloads.

```yaml
rule_id: URF-0093
name: "MessageBatches API not used"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "50% batch discount available but not in use for async workloads."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0094 - Extended thinking — verify task warrants it

- **Source:** Token+Agent RuleEngine Catalog / ANTH-004
- **Type:** token
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** Extended thinking active; reasoning tokens billed at full output rates.

```yaml
rule_id: URF-0094
name: "Extended thinking \u2014 verify task warrants it"
severity: optimization
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Extended thinking active; reasoning tokens billed at full output rates."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0095 - Opus used for tasks suited to Haiku

- **Source:** Token+Agent RuleEngine Catalog / ANTH-005
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Opus ($5/$25) used for classification/extraction where Haiku ($1/$5) suffices.

```yaml
rule_id: URF-0095
name: "Opus used for tasks suited to Haiku"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "model_selection",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Opus ($5/$25) used for classification/extraction where Haiku ($1/$5) suffices."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0096 - Opus 4.7 new tokenizer inflates token counts

- **Source:** Token+Agent RuleEngine Catalog / ANTH-006
- **Type:** token
- **Provider:** anthropic
- **Severity:** info
- **Category:** model-config
- **Priority:** 30
- **Description:** Opus 4.7 tokenizer generates up to 35% more tokens for same input.

```yaml
rule_id: URF-0096
name: "Opus 4.7 new tokenizer inflates token counts"
severity: info
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Opus 4.7 tokenizer generates up to 35% more tokens for same input."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "tokenizer",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0097 - Haiku context limit approaching

- **Source:** Token+Agent RuleEngine Catalog / ANTH-007
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Input >160K approaching Haiku's 200K limit; requests may be truncated.

```yaml
rule_id: URF-0097
name: "Haiku context limit approaching"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "input_tokens",
      "operator": "greater_than",
      "value": 160.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Input >160K approaching Haiku's 200K limit; requests may be truncated."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "context-limit",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0098 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0098
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0099 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0099
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0100 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0100
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0101 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0101
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0102 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0102
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0103 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0103
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0104 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0104
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0105 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0105
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0106 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0106
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0107 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0107
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0108 - 70B+ model for tasks suited to 8B

- **Source:** Token+Agent RuleEngine Catalog / META-001
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Large Llama (70B/405B) used for tasks 8B handles at 60–80% lower cost.

```yaml
rule_id: URF-0108
name: "70B+ model for tasks suited to 8B"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Large Llama (70B/405B) used for tasks 8B handles at 60\u201380% lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0109 - Full-precision model — quantization not applied

- **Source:** Token+Agent RuleEngine Catalog / META-002
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** infrastructure
- **Priority:** 70
- **Description:** FP16/BF16 in use; 4-bit quantization reduces GPU memory 75% with minimal quality loss.

```yaml
rule_id: URF-0109
name: "Full-precision model \u2014 quantization not applied"
severity: warning
category: infrastructure
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "memory_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "FP16/BF16 in use; 4-bit quantization reduces GPU memory 75% with minimal quality loss."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "quantization",
        "infrastructure",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0110 - Single-request inference — batching not used

- **Source:** Token+Agent RuleEngine Catalog / META-003
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** GPU compute most efficient when batched; one-at-a-time wastes capacity.

```yaml
rule_id: URF-0110
name: "Single-request inference \u2014 batching not used"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "GPU compute most efficient when batched; one-at-a-time wastes capacity."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "infrastructure",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0111 - Speculative decoding not enabled

- **Source:** Token+Agent RuleEngine Catalog / META-004
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** infrastructure
- **Priority:** 50
- **Description:** Speculative decoding with a small draft model reduces latency 2–3x at no quality cost.

```yaml
rule_id: URF-0111
name: "Speculative decoding not enabled"
severity: optimization
category: infrastructure
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Speculative decoding with a small draft model reduces latency 2\u20133x at no quality cost."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "speculative-decoding",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0112 - Self-hosted Llama at low volume — managed API may be cheaper

- **Source:** Token+Agent RuleEngine Catalog / META-005
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** deployment
- **Priority:** 50
- **Description:** Low request volume; fixed GPU instance cost likely exceeds managed API pricing.

```yaml
rule_id: URF-0112
name: "Self-hosted Llama at low volume \u2014 managed API may be cheaper"
severity: optimization
category: deployment
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Low request volume; fixed GPU instance cost likely exceeds managed API pricing."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "deployment",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0113 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0113
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0114 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0114
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0115 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0115
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0116 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0116
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0117 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0117
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0118 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0118
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0119 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0119
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0120 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0120
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0121 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0121
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0122 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0122
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0123 - Bedrock Batch Inference not used

- **Source:** Token+Agent RuleEngine Catalog / AWS-001
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** 50% batch discount available but real-time API used for async workloads.

```yaml
rule_id: URF-0123
name: "Bedrock Batch Inference not used"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "50% batch discount available but real-time API used for async workloads."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0124 - Bedrock Provisioned Throughput not evaluated

- **Source:** Token+Agent RuleEngine Catalog / AWS-002
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** deployment
- **Priority:** 50
- **Description:** 5K+ daily requests but provisioned throughput not in use.

```yaml
rule_id: URF-0124
name: "Bedrock Provisioned Throughput not evaluated"
severity: optimization
category: deployment
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "provisioned_capacity_evaluated",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "5K+ daily requests but provisioned throughput not in use."
    },
    {
      "type": "recommend_remediation",
      "action": "evaluate_provisioned_throughput_or_reserved_capacity"
    },
    {
      "type": "tag_run",
      "tags": [
        "provisioned",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0125 - Model invocation logging not enabled

- **Source:** Token+Agent RuleEngine Catalog / AWS-003
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** governance
- **Priority:** 70
- **Description:** Without CloudWatch logging, token usage is invisible and anomalies undetected.

```yaml
rule_id: URF-0125
name: "Model invocation logging not enabled"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "logging_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Without CloudWatch logging, token usage is invisible and anomalies undetected."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_structured_tracing_metrics_and_audit_logs"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "logging",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0126 - Cross-region inference not configured

- **Source:** Token+Agent RuleEngine Catalog / AWS-004
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** reliability
- **Priority:** 50
- **Description:** No cross-region inference - risks higher latency and capacity throttling.

```yaml
rule_id: URF-0126
name: "Cross-region inference not configured"
severity: optimization
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "reliability_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No cross-region inference - risks higher latency and capacity throttling."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cross-region",
        "reliability",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0127 - Bedrock Guardrails adding overhead

- **Source:** Token+Agent RuleEngine Catalog / AWS-005
- **Type:** token
- **Provider:** aws
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Guardrails active at high volume - each check adds latency and token cost.

```yaml
rule_id: URF-0127
name: "Bedrock Guardrails adding overhead"
severity: info
category: cost-awareness
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Guardrails active at high volume - each check adds latency and token cost."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "guardrails",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0128 - Claude Opus on Bedrock for classification

- **Source:** Token+Agent RuleEngine Catalog / AWS-006
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Claude Opus via Bedrock for classification; Haiku is 80% cheaper.

```yaml
rule_id: URF-0128
name: "Claude Opus on Bedrock for classification"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Claude Opus via Bedrock for classification; Haiku is 80% cheaper."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0129 - max_tokens not set

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-001
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```yaml
rule_id: URF-0129
name: "max_tokens not set"
severity: critical
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "max_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No explicit max_tokens; model generates to default maximum."
    },
    {
      "type": "recommend_remediation",
      "action": "set_explicit_max_tokens_and_output_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0130 - Unstructured output for structured task

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-002
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```yaml
rule_id: URF-0130
name: "Unstructured output for structured task"
severity: warning
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "No JSON/YAML format enforced for extraction/classification."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "output",
        "structured",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0131 - Full document loaded without RAG

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-003
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```yaml
rule_id: URF-0131
name: "Full document loaded without RAG"
severity: critical
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Entire documents pasted inline; only a few passages are relevant."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0132 - Long conversation without summarization

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-004
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```yaml
rule_id: URF-0132
name: "Long conversation without summarization"
severity: warning
category: context-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Many turns without history compression; every call re-sends full history."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "chat",
        "context",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0133 - High retry rate

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-005
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```yaml
rule_id: URF-0133
name: "High retry rate"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "retry_rate",
      "operator": "exceeds_policy_threshold",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Over 10% of requests are retries - missing or weak error handling."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0134 - No model routing for high-volume app

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-006
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```yaml
rule_id: URF-0134
name: "No model routing for high-volume app"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All requests use the same model regardless of task complexity."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "routing",
        "model-selection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0135 - Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-007
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```yaml
rule_id: URF-0135
name: "Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API used for workloads that don't need immediate responses."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0136 - Extended thinking on for simple tasks

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-008
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```yaml
rule_id: URF-0136
name: "Extended thinking on for simple tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Reasoning tokens billed at output rates but not needed for this task."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0137 - No monthly budget configured

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-009
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```yaml
rule_id: URF-0137
name: "No monthly budget configured"
severity: optimization
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "No spend budget set; runaway usage undetected until invoice."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "budget",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0138 - Oversized system prompt without caching

- **Source:** Token+Agent RuleEngine Catalog / TOK-U-010
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```yaml
rule_id: URF-0138
name: "Oversized system prompt without caching"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "greater_than",
      "value": 1.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "System prompt >1,000 tokens re-billed on every request."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "system-prompt",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0139 - Mistral Large for tasks suited to Mistral Small

- **Source:** Token+Agent RuleEngine Catalog / MST-001
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Mistral Large used where Small achieves comparable results at 5–8x lower cost.

```yaml
rule_id: URF-0139
name: "Mistral Large for tasks suited to Mistral Small"
severity: warning
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Mistral Large used where Small achieves comparable results at 5\u20138x lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0140 - General model for code — Codestral available

- **Source:** Token+Agent RuleEngine Catalog / MST-002
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** General Mistral model used for code; Codestral is faster, cheaper, and purpose-built.

```yaml
rule_id: URF-0140
name: "General model for code \u2014 Codestral available"
severity: optimization
category: model-selection
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "General Mistral model used for code; Codestral is faster, cheaper, and purpose-built."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-selection",
        "code",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0141 - Mixtral context size suboptimal

- **Source:** Token+Agent RuleEngine Catalog / MST-003
- **Type:** token
- **Provider:** mistral
- **Severity:** info
- **Category:** model-config
- **Priority:** 30
- **Description:** Mixtral most efficient at 4K–16K tokens; very short or very long prompts are suboptimal.

```yaml
rule_id: URF-0141
name: "Mixtral context size suboptimal"
severity: info
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "info",
      "message": "Mixtral most efficient at 4K\u201316K tokens; very short or very long prompts are suboptimal."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-config",
        "mixtral",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0142 - Mistral Batch API not used for async workloads

- **Source:** Token+Agent RuleEngine Catalog / MST-004
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API in use; Mistral Batch API offers 50% off for async workloads.

```yaml
rule_id: URF-0142
name: "Mistral Batch API not used for async workloads"
severity: warning
category: batch-processing
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Real-time API in use; Mistral Batch API offers 50% off for async workloads."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "batch",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0143 - JSON mode not used for structured output tasks

- **Source:** Token+Agent RuleEngine Catalog / MST-005
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** output-control
- **Priority:** 50
- **Description:** Without JSON mode, model generates preamble before JSON payload.

```yaml
rule_id: URF-0143
name: "JSON mode not used for structured output tasks"
severity: optimization
category: output-control
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Without JSON mode, model generates preamble before JSON payload."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "structured-output",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0144 - Large tool definitions not cached

- **Source:** Token+Agent RuleEngine Catalog / MST-006
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** caching
- **Priority:** 70
- **Description:** Static tool/function definitions re-sent on every call - adds 500–2,000+ tokens.

```yaml
rule_id: URF-0144
name: "Large tool definitions not cached"
severity: warning
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Static tool/function definitions re-sent on every call - adds 500\u20132,000+ tokens."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "function-calling",
        "tools",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0145 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0145
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0146 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0146
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0147 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0147
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0148 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0148
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0149 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0149
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0150 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0150
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0151 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0151
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0152 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0152
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0153 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0153
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0154 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0154
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0155 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0155
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0156 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0156
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0157 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0157
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0158 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0158
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0159 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0159
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0160 - Agent system prompt not cached (AWS Bedrock)

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-001
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on AWS Bedrock but not enabled.

```yaml
rule_id: URF-0160
name: "Agent system prompt not cached (AWS Bedrock)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on AWS Bedrock but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "aws bedrock"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0161 - Bedrock Agents not used for managed orchestration

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-002
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent orchestration built on custom Lambda functions; Bedrock Agents provides managed action groups, session state, and execution trace natively.

```yaml
rule_id: URF-0161
name: "Bedrock Agents not used for managed orchestration"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "lambda_cold_start_mitigated",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent orchestration built on custom Lambda functions; Bedrock Agents provides managed action groups, session state, and execution trace natively."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "bedrock-agents",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0162 - Bedrock Knowledge Bases not used for RAG

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-003
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent retrieves documents via custom vector store; Bedrock Knowledge Bases provides managed RAG with OpenSearch, Kendra, or S3 as data sources.

```yaml
rule_id: URF-0162
name: "Bedrock Knowledge Bases not used for RAG"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent retrieves documents via custom vector store; Bedrock Knowledge Bases provides managed RAG with OpenSearch, Kendra, or S3 as data sources."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "rag",
        "knowledge-base",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0163 - Bedrock Guardrails not configured

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-004
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent I/O bypasses content filtering; Bedrock Guardrails provides topic blocking, PII redaction, grounding, and word filters managed in console.

```yaml
rule_id: URF-0163
name: "Bedrock Guardrails not configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent I/O bypasses content filtering; Bedrock Guardrails provides topic blocking, PII redaction, grounding, and word filters managed in console."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "guardrails",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0164 - Bedrock Agent Memory not enabled for stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-005
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory provides managed cross-session memory with configurable retention.

```yaml
rule_id: URF-0164
name: "Bedrock Agent Memory not enabled for stateful agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "memory_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory provides managed cross-session memory with configurable retention."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "bedrock-memory",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0165 - Lambda cold starts not mitigated for tool execution

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-006
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Agent tools implemented as Lambda functions without provisioned concurrency - cold starts add 500ms–3s latency to the first tool call per run.

```yaml
rule_id: URF-0165
name: "Lambda cold starts not mitigated for tool execution"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent tools implemented as Lambda functions without provisioned concurrency - cold starts add 500ms\u20133s latency to the first tool call per run."
    },
    {
      "type": "recommend_remediation",
      "action": "evaluate_provisioned_throughput_or_reserved_capacity"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "lambda",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0166 - Multi-agent collaboration not used for complex pipelines

- **Source:** Token+Agent RuleEngine Catalog / AWS-AGT-007
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Complex workflows run as a single Bedrock Agent; Bedrock now supports native multi-agent collaboration (supervisor + subagents) without custom routing.

```yaml
rule_id: URF-0166
name: "Multi-agent collaboration not used for complex pipelines"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "aws"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Complex workflows run as a single Bedrock Agent; Bedrock now supports native multi-agent collaboration (supervisor + subagents) without custom routing."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "multi-agent",
        "collaboration",
        "aws"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0167 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0167
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0168 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0168
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0169 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0169
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0170 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0170
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0171 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0171
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0172 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0172
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0173 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0173
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0174 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0174
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0175 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0175
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0176 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0176
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0177 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0177
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0178 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0178
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0179 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0179
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0180 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0180
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0181 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0181
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0182 - Agent system prompt not cached (Google)

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-001
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Google but not enabled.

```yaml
rule_id: URF-0182
name: "Agent system prompt not cached (Google)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Google but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0183 - Native Google Search grounding not enabled

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-002
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** tools
- **Priority:** 70
- **Description:** Research or Q&A agent retrieves web facts via custom tools when Gemini's native grounding delivers real-time Google Search results with citations.

```yaml
rule_id: URF-0183
name: "Native Google Search grounding not enabled"
severity: warning
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Research or Q&A agent retrieves web facts via custom tools when Gemini's native grounding delivers real-time Google Search results with citations."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "grounding",
        "search",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0184 - Agent Development Kit (ADK) not evaluated

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-003
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Multi-agent pipeline built with custom orchestration; Google's ADK provides native multi-agent coordination, evaluation, and deployment.

```yaml
rule_id: URF-0184
name: "Agent Development Kit (ADK) not evaluated"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "orchestration_condition",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Multi-agent pipeline built with custom orchestration; Google's ADK provides native multi-agent coordination, evaluation, and deployment."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "adk",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0185 - 1M-token context window under-utilised for memory

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-004
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token window could hold entire session history or knowledge base inline.

```yaml
rule_id: URF-0185
name: "1M-token context window under-utilised for memory"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token window could hold entire session history or knowledge base inline."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-window",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0186 - Multimodal capability not used for document agents

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-005
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Document processing agent extracts text via OCR/parsers when Gemini can process PDFs, images, audio, and video natively in one call.

```yaml
rule_id: URF-0186
name: "Multimodal capability not used for document agents"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Document processing agent extracts text via OCR/parsers when Gemini can process PDFs, images, audio, and video natively in one call."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "multimodal",
        "documents",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0187 - Vertex AI Agent Builder not evaluated for enterprise

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-006
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Enterprise agent deployment built on custom infra; Vertex AI Agent Builder offers managed scaling, IAM, data residency, and compliance controls.

```yaml
rule_id: URF-0187
name: "Vertex AI Agent Builder not evaluated for enterprise"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "orchestration_condition",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise agent deployment built on custom infra; Vertex AI Agent Builder offers managed scaling, IAM, data residency, and compliance controls."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "vertex",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0188 - Gemini Flash not used for cheap subagent steps

- **Source:** Token+Agent RuleEngine Catalog / GOOG-AGT-007
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps.

```yaml
rule_id: URF-0188
name: "Gemini Flash not used for cheap subagent steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "google"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "google"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0189 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0189
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0190 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0190
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0191 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0191
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0192 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0192
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0193 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0193
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0194 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0194
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0195 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0195
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0196 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0196
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0197 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0197
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0198 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0198
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0199 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0199
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0200 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0200
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0201 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0201
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0202 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0202
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0203 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0203
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0204 - Agent system prompt not cached (Anthropic)

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-001
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Anthropic but not enabled.

```yaml
rule_id: URF-0204
name: "Agent system prompt not cached (Anthropic)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Anthropic but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0205 - Extended thinking not used for planning-heavy agent

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-002
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Claude's extended thinking dramatically improves plan quality for research, coding, and decision-support agents - but it's disabled.

```yaml
rule_id: URF-0205
name: "Extended thinking not used for planning-heavy agent"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "reasoning_mode_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Claude's extended thinking dramatically improves plan quality for research, coding, and decision-support agents - but it's disabled."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "thinking",
        "planning",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0206 - Computer Use API not leveraged for desktop automation

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-003
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent performs desktop/browser automation via fragile shell scripts or Selenium, when Claude's Computer Use API provides a native solution.

```yaml
rule_id: URF-0206
name: "Computer Use API not leveraged for desktop automation"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent performs desktop/browser automation via fragile shell scripts or Selenium, when Claude's Computer Use API provides a native solution."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "computer-use",
        "automation",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0207 - Opus used for all subagent steps

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-004
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agent steps use Claude Opus ($5/$25 per MTok) - subagent tasks like tool parsing and summarisation can run on Haiku ($0.80/$4).

```yaml
rule_id: URF-0207
name: "Opus used for all subagent steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "conversation_summary_enabled",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agent steps use Claude Opus ($5/$25 per MTok) - subagent tasks like tool parsing and summarisation can run on Haiku ($0.80/$4)."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_history_summarization_and_context_compression"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-routing",
        "cost",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0208 - Tool schemas not cached between agent steps

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-005
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Tool JSON schemas are re-sent on every agent step - at 20 tools × ~300 tokens each, that's 6,000 tokens of repeated overhead per step.

```yaml
rule_id: URF-0208
name: "Tool schemas not cached between agent steps"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Tool JSON schemas are re-sent on every agent step - at 20 tools \u00d7 ~300 tokens each, that's 6,000 tokens of repeated overhead per step."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "tools",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0209 - Streaming not enabled for interactive agent

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-006
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** performance
- **Priority:** 50
- **Description:** Interactive agent returns final output only - users wait the full multi-step execution time with no progress feedback.

```yaml
rule_id: URF-0209
name: "Streaming not enabled for interactive agent"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "streaming_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Interactive agent returns final output only - users wait the full multi-step execution time with no progress feedback."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_streaming_progress_updates_for_interactive_runs"
    },
    {
      "type": "tag_run",
      "tags": [
        "streaming",
        "ux",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0210 - No audit logging for autonomous agent actions

- **Source:** Token+Agent RuleEngine Catalog / ANTH-AGT-007
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** governance
- **Priority:** 70
- **Description:** Agent performs real-world actions (API calls, DB writes, emails) without an immutable audit log - no accountability trail.

```yaml
rule_id: URF-0210
name: "No audit logging for autonomous agent actions"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "anthropic"
    },
    {
      "fact": "audit_log_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent performs real-world actions (API calls, DB writes, emails) without an immutable audit log - no accountability trail."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_structured_tracing_metrics_and_audit_logs"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "audit",
        "anthropic"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0211 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0211
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0212 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0212
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0213 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0213
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0214 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0214
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0215 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0215
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0216 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0216
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0217 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0217
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0218 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0218
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0219 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0219
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0220 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0220
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0221 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0221
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0222 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0222
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0223 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0223
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0224 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0224
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0225 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0225
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0226 - Agent system prompt not cached (Microsoft Azure)

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-001
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Microsoft Azure but not enabled.

```yaml
rule_id: URF-0226
name: "Agent system prompt not cached (Microsoft Azure)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Microsoft Azure but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "microsoft azure"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0227 - Azure AI Agent Service not used

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-002
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service provides fully managed execution with built-in thread/file/tool management.

```yaml
rule_id: URF-0227
name: "Azure AI Agent Service not used"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service provides fully managed execution with built-in thread/file/tool management."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "azure",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0228 - Semantic Kernel not evaluated for .NET/enterprise agents

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-003
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers when Semantic Kernel provides native plugin architecture and planners.

```yaml
rule_id: URF-0228
name: "Semantic Kernel not evaluated for .NET/enterprise agents"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "orchestration_condition",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers when Semantic Kernel provides native plugin architecture and planners."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "semantic-kernel",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0229 - AutoGen not evaluated for multi-agent research tasks

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-004
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Complex multi-agent coordination implemented from scratch; AutoGen provides battle-tested conversation patterns, group chats, and agent topologies.

```yaml
rule_id: URF-0229
name: "AutoGen not evaluated for multi-agent research tasks"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "live_search_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Complex multi-agent coordination implemented from scratch; AutoGen provides battle-tested conversation patterns, group chats, and agent topologies."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "multi-agent",
        "autogen",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0230 - PTU not used for high-volume agent workloads

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-005
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** High-volume agent deployment billed on pay-per-token; Provisioned Throughput Units offer 2–3× better cost at sustained high QPS.

```yaml
rule_id: URF-0230
name: "PTU not used for high-volume agent workloads"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "provisioned_capacity_evaluated",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "High-volume agent deployment billed on pay-per-token; Provisioned Throughput Units offer 2\u20133\u00d7 better cost at sustained high QPS."
    },
    {
      "type": "recommend_remediation",
      "action": "evaluate_provisioned_throughput_or_reserved_capacity"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "ptu",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0231 - Azure Monitor / Application Insights not integrated

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-006
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** observability
- **Priority:** 70
- **Description:** Agent runs produce no Azure-native telemetry - no dashboards, no alerts, no cost attribution by agent run type.

```yaml
rule_id: URF-0231
name: "Azure Monitor / Application Insights not integrated"
severity: warning
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "tracing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent runs produce no Azure-native telemetry - no dashboards, no alerts, no cost attribution by agent run type."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_structured_tracing_metrics_and_audit_logs"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "azure-monitor",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0232 - Content Safety not applied to agent I/O

- **Source:** Token+Agent RuleEngine Catalog / MSFT-AGT-007
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent inputs and outputs bypass Azure AI Content Safety - no jailbreak detection, no harmful content filtering.

```yaml
rule_id: URF-0232
name: "Content Safety not applied to agent I/O"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "microsoft"
    },
    {
      "fact": "safety_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent inputs and outputs bypass Azure AI Content Safety - no jailbreak detection, no harmful content filtering."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "content-safety",
        "microsoft"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0233 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0233
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0234 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0234
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0235 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0235
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0236 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0236
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0237 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0237
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0238 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0238
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0239 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0239
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0240 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0240
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0241 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0241
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0242 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0242
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0243 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0243
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0244 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0244
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0245 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0245
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0246 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0246
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0247 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0247
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0248 - Llama Stack not used for standardised agent tooling

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-001
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent uses custom tool calling implementation; Llama Stack provides a standardised interface for tool calling, safety, memory, and eval.

```yaml
rule_id: URF-0248
name: "Llama Stack not used for standardised agent tooling"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent uses custom tool calling implementation; Llama Stack provides a standardised interface for tool calling, safety, memory, and eval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "llama-stack",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0249 - Agent not fine-tuned on task-specific data

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-002
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** Generic Llama used for a specialised repetitive task - fine-tuning on domain data dramatically improves accuracy and reduces prompt length.

```yaml
rule_id: URF-0249
name: "Agent not fine-tuned on task-specific data"
severity: optimization
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Generic Llama used for a specialised repetitive task - fine-tuning on domain data dramatically improves accuracy and reduces prompt length."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "fine-tuning",
        "efficiency",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0250 - Large Llama model not quantised for self-hosted deployment

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-003
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Running Llama 70B/405B in full FP16/BF16 requires 8–16 A100 GPUs; 4-bit quantisation (GGUF/GPTQ) cuts memory 4× with <5% quality loss.

```yaml
rule_id: URF-0250
name: "Large Llama model not quantised for self-hosted deployment"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "memory_enabled",
      "operator": "less_than",
      "value": 5.0
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Running Llama 70B/405B in full FP16/BF16 requires 8\u201316 A100 GPUs; 4-bit quantisation (GGUF/GPTQ) cuts memory 4\u00d7 with <5% quality loss."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "quantisation",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0251 - Llama Guard not applied for safety filtering

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-004
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent I/O not filtered through Llama Guard - open-source safety model available at no cost that catches harmful content and jailbreaks.

```yaml
rule_id: URF-0251
name: "Llama Guard not applied for safety filtering"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent I/O not filtered through Llama Guard - open-source safety model available at no cost that catches harmful content and jailbreaks."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "llama-guard",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0252 - Small Llama used as orchestrator for complex tasks

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-005
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning - these models lack the reasoning needed for reliable plan generation.

```yaml
rule_id: URF-0252
name: "Small Llama used as orchestrator for complex tasks"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "model_selection",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning - these models lack the reasoning needed for reliable plan generation."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-config",
        "planning",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0253 - vLLM not used for high-throughput self-hosted serving

- **Source:** Token+Agent RuleEngine Catalog / META-AGT-006
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Self-hosted Llama served with naive Hugging Face inference - missing continuous batching, PagedAttention, and tensor parallelism of vLLM.

```yaml
rule_id: URF-0253
name: "vLLM not used for high-throughput self-hosted serving"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "meta"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Self-hosted Llama served with naive Hugging Face inference - missing continuous batching, PagedAttention, and tensor parallelism of vLLM."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "vllm",
        "meta"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0254 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0254
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0255 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0255
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0256 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0256
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0257 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0257
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0258 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0258
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0259 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0259
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0260 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0260
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0261 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0261
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0262 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0262
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0263 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0263
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0264 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0264
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0265 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0265
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0266 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0266
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0267 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0267
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0268 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0268
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0269 - Agent system prompt not cached (OpenAI)

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-001
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on OpenAI but not enabled.

```yaml
rule_id: URF-0269
name: "Agent system prompt not cached (OpenAI)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on OpenAI but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0270 - Responses API built-in tools not evaluated

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-002
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent implements custom search/code/file tools when OpenAI's Responses API provides managed web_search, code_interpreter, and file_search natively.

```yaml
rule_id: URF-0270
name: "Responses API built-in tools not evaluated"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent implements custom search/code/file tools when OpenAI's Responses API provides managed web_search, code_interpreter, and file_search natively."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "responses-api",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0271 - parallel_tool_calls disabled

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-003
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Agent calls tools sequentially even when they are independent - GPT-4o supports parallel_tool_calls for concurrent execution.

```yaml
rule_id: URF-0271
name: "parallel_tool_calls disabled"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent calls tools sequentially even when they are independent - GPT-4o supports parallel_tool_calls for concurrent execution."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "tools",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0272 - o-series reasoning model not used for planning

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-004
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** planning
- **Priority:** 50
- **Description:** Agent uses a standard GPT model for planning - o1/o3/o4 reasoning models produce significantly better structured plans for complex agents.

```yaml
rule_id: URF-0272
name: "o-series reasoning model not used for planning"
severity: optimization
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent uses a standard GPT model for planning - o1/o3/o4 reasoning models produce significantly better structured plans for complex agents."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "reasoning",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0273 - Assistants API not used for stateful agent

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-005
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Stateful agent managing threads, files, or run history with custom code when OpenAI's Assistants API handles all of this natively.

```yaml
rule_id: URF-0273
name: "Assistants API not used for stateful agent"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "orchestration_condition",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Stateful agent managing threads, files, or run history with custom code when OpenAI's Assistants API handles all of this natively."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "memory",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0274 - GPT-4o used for all subagent steps

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-006
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality.

```yaml
rule_id: URF-0274
name: "GPT-4o used for all subagent steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0275 - OpenAI Swarm / Agents SDK not evaluated

- **Source:** Token+Agent RuleEngine Catalog / OAI-AGT-007
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Multi-agent system built with custom orchestration code; OpenAI's Agents SDK provides handoffs, guardrails, and tracing out of the box.

```yaml
rule_id: URF-0275
name: "OpenAI Swarm / Agents SDK not evaluated"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "openai"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Multi-agent system built with custom orchestration code; OpenAI's Agents SDK provides handoffs, guardrails, and tracing out of the box."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_structured_tracing_metrics_and_audit_logs"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "multi-agent",
        "openai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0276 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0276
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0277 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0277
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0278 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0278
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0279 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0279
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0280 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0280
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0281 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0281
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0282 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0282
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0283 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0283
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0284 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0284
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0285 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0285
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0286 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0286
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0287 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0287
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0288 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0288
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0289 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0289
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0290 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0290
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0291 - Agent system prompt not cached (Mistral)

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-001
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Mistral but not enabled.

```yaml
rule_id: URF-0291
name: "Agent system prompt not cached (Mistral)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Mistral but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0292 - Parallel function calling not enabled

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-002
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Mistral models support parallel function calling but the agent calls tools sequentially, multiplying latency needlessly.

```yaml
rule_id: URF-0292
name: "Parallel function calling not enabled"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Mistral models support parallel function calling but the agent calls tools sequentially, multiplying latency needlessly."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "tools",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0293 - Mistral Large used for all steps

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-003
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Mistral Large ($2/$6 per MTok) used for simple subagent tasks where Ministral 3B ($0.04/$0.04) or Mistral Small suffices.

```yaml
rule_id: URF-0293
name: "Mistral Large used for all steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "mismatched_for_task_complexity",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Mistral Large ($2/$6 per MTok) used for simple subagent tasks where Ministral 3B ($0.04/$0.04) or Mistral Small suffices."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0294 - Mistral Agents API not evaluated

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-004
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent state management built with custom code; Mistral Agents API (beta) provides managed conversations, tool calling, and handoffs.

```yaml
rule_id: URF-0294
name: "Mistral Agents API not evaluated"
severity: optimization
category: orchestration
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent state management built with custom code; Mistral Agents API (beta) provides managed conversations, tool calling, and handoffs."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "orchestration",
        "agents-api",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0295 - Mixtral 8x22B not considered for high-throughput agents

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-005
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** High-throughput agent workload on dense models; Mixtral MoE architecture provides better token throughput at lower cost for latency-sensitive agents.

```yaml
rule_id: URF-0295
name: "Mixtral 8x22B not considered for high-throughput agents"
severity: optimization
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "High-throughput agent workload on dense models; Mixtral MoE architecture provides better token throughput at lower cost for latency-sensitive agents."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "moe",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0296 - No structured output enforced for tool responses

- **Source:** Token+Agent RuleEngine Catalog / MIST-AGT-006
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool response parsing is done with fragile string matching; Mistral supports JSON mode and structured output for reliable tool integration.

```yaml
rule_id: URF-0296
name: "No structured output enforced for tool responses"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "mistral"
    },
    {
      "fact": "structured_output_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool response parsing is done with fragile string matching; Mistral supports JSON mode and structured output for reliable tool integration."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "structured-output",
        "mistral"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0297 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0297
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0298 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0298
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0299 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0299
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0300 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0300
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0301 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0301
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0302 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0302
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0303 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0303
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0304 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0304
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0305 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0305
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0306 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0306
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0307 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0307
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0308 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0308
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0309 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0309
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0310 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0310
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0311 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0311
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0312 - Agent system prompt not cached (Cohere)

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-001
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Cohere but not enabled.

```yaml
rule_id: URF-0312
name: "Agent system prompt not cached (Cohere)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Cohere but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0313 - Rerank API not used for tool selection

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-002
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent selects tools via LLM reasoning alone; Cohere's Rerank API can re-score tool candidates semantically for higher selection accuracy.

```yaml
rule_id: URF-0313
name: "Rerank API not used for tool selection"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent selects tools via LLM reasoning alone; Cohere's Rerank API can re-score tool candidates semantically for higher selection accuracy."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "rerank",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0314 - Grounded generation not enabled for factual tasks

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-003
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** quality
- **Priority:** 70
- **Description:** Command R+ supports grounded generation with document citations - disabling it means factual claims lack attribution and are harder to verify.

```yaml
rule_id: URF-0314
name: "Grounded generation not enabled for factual tasks"
severity: warning
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "grounding_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Command R+ supports grounded generation with document citations - disabling it means factual claims lack attribution and are harder to verify."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "grounding",
        "citations",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0315 - Connectors API not used for live data integration

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-004
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent fetches live data via custom tool wrappers; Cohere's Connectors API integrates data sources directly into the generation pipeline.

```yaml
rule_id: URF-0315
name: "Connectors API not used for live data integration"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent fetches live data via custom tool wrappers; Cohere's Connectors API integrates data sources directly into the generation pipeline."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "connectors",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0316 - Command R used when Command R+ needed for complex tool use

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-005
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Complex multi-tool agent using Command R - Command R+ has significantly stronger multi-step tool calling and reasoning capabilities.

```yaml
rule_id: URF-0316
name: "Command R used when Command R+ needed for complex tool use"
severity: warning
category: model-config
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Complex multi-tool agent using Command R - Command R+ has significantly stronger multi-step tool calling and reasoning capabilities."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "model-config",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0317 - Cohere Embed not used for semantic memory retrieval

- **Source:** Token+Agent RuleEngine Catalog / COH-AGT-006
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent memory retrieval uses keyword search or basic similarity; Cohere's Embed v3 models deliver state-of-the-art semantic recall.

```yaml
rule_id: URF-0317
name: "Cohere Embed not used for semantic memory retrieval"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "cohere"
    },
    {
      "fact": "memory_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent memory retrieval uses keyword search or basic similarity; Cohere's Embed v3 models deliver state-of-the-art semantic recall."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "embeddings",
        "cohere"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0318 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0318
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0319 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0319
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0320 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0320
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0321 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0321
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0322 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0322
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0323 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0323
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0324 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0324
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0325 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0325
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0326 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0326
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0327 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0327
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0328 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0328
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0329 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0329
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0330 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0330
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0331 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0331
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0332 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0332
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0333 - Agent system prompt not cached (xAI)

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-001
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on xAI but not enabled.

```yaml
rule_id: URF-0333
name: "Agent system prompt not cached (xAI)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on xAI but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0334 - Real-time X data not leveraged for social/market agents

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-002
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** tools
- **Priority:** 70
- **Description:** Agent uses third-party social media APIs when Grok natively accesses real-time X posts, trends, and sentiment with no additional API setup.

```yaml
rule_id: URF-0334
name: "Real-time X data not leveraged for social/market agents"
severity: warning
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "rag_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent uses third-party social media APIs when Grok natively accesses real-time X posts, trends, and sentiment with no additional API setup."
    },
    {
      "type": "recommend_remediation",
      "action": "route_to_rag_retrieval_and_chunking"
    },
    {
      "type": "tag_run",
      "tags": [
        "real-time-data",
        "x-platform",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0335 - Live web search not enabled for research agent

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-003
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Research agent uses a custom search tool; Grok's built-in live search provides real-time web results without additional API calls.

```yaml
rule_id: URF-0335
name: "Live web search not enabled for research agent"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Research agent uses a custom search tool; Grok's built-in live search provides real-time web results without additional API calls."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "search",
        "real-time",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0336 - Grok 3 Mini not used for cheap intermediate steps

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-004
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning capability at a fraction of the cost for simple subagent tasks.

```yaml
rule_id: URF-0336
name: "Grok 3 Mini not used for cheap intermediate steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning capability at a fraction of the cost for simple subagent tasks."
    },
    {
      "type": "recommend_remediation",
      "action": "toggle_reasoning_mode_based_on_task_complexity"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0337 - DeepSearch not used for comprehensive research tasks

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-005
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Research agent builds custom web crawl + synthesis pipelines; Grok's DeepSearch provides deep multi-source research synthesis natively.

```yaml
rule_id: URF-0337
name: "DeepSearch not used for comprehensive research tasks"
severity: optimization
category: tools
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Research agent builds custom web crawl + synthesis pipelines; Grok's DeepSearch provides deep multi-source research synthesis natively."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "research",
        "deepsearch",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0338 - Structured output not enforced for tool responses

- **Source:** Token+Agent RuleEngine Catalog / XAI-AGT-006
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool results parsed with fragile regex from Grok free-form text; Grok supports JSON mode for reliable structured tool output.

```yaml
rule_id: URF-0338
name: "Structured output not enforced for tool responses"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "xai"
    },
    {
      "fact": "structured_output_required",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool results parsed with fragile regex from Grok free-form text; Grok supports JSON mode for reliable structured tool output."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "structured-output",
        "xai"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0339 - No maximum iteration limit

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-001
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```yaml
rule_id: URF-0339
name: "No maximum iteration limit"
severity: critical
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "reliability",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0340 - No per-run token budget

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-002
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```yaml
rule_id: URF-0340
name: "No per-run token budget"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "monthly_budget_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs."
    },
    {
      "type": "recommend_remediation",
      "action": "configure_budget_limits_alerts_and_runaway_usage_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "governance",
        "cost",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0341 - No observability / tracing

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-003
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```yaml
rule_id: URF-0341
name: "No observability / tracing"
severity: critical
category: observability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "tracing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions."
    },
    {
      "type": "recommend_remediation",
      "action": "enforce_structured_output_schema"
    },
    {
      "type": "tag_run",
      "tags": [
        "observability",
        "debugging",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0342 - No guardrails configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-004
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```yaml
rule_id: URF-0342
name: "No guardrails configured"
severity: critical
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "guardrails_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "security",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0343 - Tool list too large for reliable selection

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-005
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```yaml
rule_id: URF-0343
name: "Tool list too large for reliable selection"
severity: warning
category: tool-management
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "tool_management",
      "operator": "greater_than",
      "value": 20
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries."
    },
    {
      "type": "recommend_remediation",
      "action": "reduce_tool_surface_area_and_add_tool_router"
    },
    {
      "type": "tag_run",
      "tags": [
        "tools",
        "accuracy",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0344 - No tool call timeout

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-006
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```yaml
rule_id: URF-0344
name: "No tool call timeout"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context."
    },
    {
      "type": "recommend_remediation",
      "action": "set_tool_call_timeout_and_fallback_handler"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0345 - No memory for multi-turn or stateful agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-007
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```yaml
rule_id: URF-0345
name: "No memory for multi-turn or stateful agent"
severity: warning
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "input_tokens",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0346 - No planning for complex multi-step tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-008
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```yaml
rule_id: URF-0346
name: "No planning for complex multi-step tasks"
severity: warning
category: planning
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls."
    },
    {
      "type": "recommend_remediation",
      "action": "require_planning_step_for_complex_multi_step_tasks"
    },
    {
      "type": "tag_run",
      "tags": [
        "planning",
        "efficiency",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0347 - No reflection / self-critique loop

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-009
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```yaml
rule_id: URF-0347
name: "No reflection / self-critique loop"
severity: optimization
category: quality
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "quality_condition",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked."
    },
    {
      "type": "recommend_remediation",
      "action": "add_reflection_quality_check_before_final_response"
    },
    {
      "type": "tag_run",
      "tags": [
        "quality",
        "reflection",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0348 - Sequential tool execution for parallelisable tasks

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-010
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```yaml
rule_id: URF-0348
name: "Sequential tool execution for parallelisable tasks"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "tool_management",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_parallel_tool_execution_for_independent_tools"
    },
    {
      "type": "tag_run",
      "tags": [
        "performance",
        "latency",
        "tools",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0349 - No checkpoint / resume capability

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-011
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```yaml
rule_id: URF-0349
name: "No checkpoint / resume capability"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "tool_management",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_checkpoint_resume_and_idempotent_steps"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "checkpointing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0350 - No fallback model configured

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-012
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```yaml
rule_id: URF-0350
name: "No fallback model configured"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "fallback_model_configured",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_backoff_retries_circuit_breaker_and_error_budget"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "fallback",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0351 - No model routing for hierarchical agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-013
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```yaml
rule_id: URF-0351
name: "No model routing for hierarchical agent"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0352 - No human-in-the-loop for high-stakes decisions

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-014
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```yaml
rule_id: URF-0352
name: "No human-in-the-loop for high-stakes decisions"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "human_approval_required",
      "operator": "is_false_or_missing",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_input_output_guardrails_policy_checks_and_pii_controls"
    },
    {
      "type": "tag_run",
      "tags": [
        "safety",
        "human-oversight",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0353 - Memory not compressed for long-running agent

- **Source:** Token+Agent RuleEngine Catalog / AGT-U-015
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```yaml
rule_id: URF-0353
name: "Memory not compressed for long-running agent"
severity: optimization
category: memory
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "input_tokens",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_memory_with_retention_compression_and_relevance_filters"
    },
    {
      "type": "tag_run",
      "tags": [
        "memory",
        "context-management",
        "universal"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0354 - Agent system prompt not cached (Groq)

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-001
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Groq but not enabled.

```yaml
rule_id: URF-0354
name: "Agent system prompt not cached (Groq)"
severity: critical
category: caching
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "prompt_caching_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent tool definitions and system prompt repeat on every step - caching available on Groq but not enabled."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_prompt_tool_schema_or_context_caching"
    },
    {
      "type": "tag_run",
      "tags": [
        "caching",
        "cost",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0355 - Large model used for latency-insensitive batch steps

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-002
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Groq's value proposition is ultra-low latency - using it for async batch steps wastes the premium pricing vs. standard cloud inference.

```yaml
rule_id: URF-0355
name: "Large model used for latency-insensitive batch steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "batch_processing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Groq's value proposition is ultra-low latency - using it for async batch steps wastes the premium pricing vs. standard cloud inference."
    },
    {
      "type": "recommend_remediation",
      "action": "move_async_workload_to_batch_processing"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "latency",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0356 - Groq rate limits not accounted for in agent design

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-003
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** High-throughput agent may hit Groq's requests-per-minute limits causing agent failures - Groq has stricter rate limits than cloud providers.

```yaml
rule_id: URF-0356
name: "Groq rate limits not accounted for in agent design"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "rate_limit_handling_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "High-throughput agent may hit Groq's requests-per-minute limits causing agent failures - Groq has stricter rate limits than cloud providers."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "reliability",
        "rate-limits",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0357 - Llama 3.1 8B not used for cheap fast subagent steps

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-004
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10× lower cost.

```yaml
rule_id: URF-0357
name: "Llama 3.1 8B not used for cheap fast subagent steps"
severity: warning
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "cost_optimization_needed",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10\u00d7 lower cost."
    },
    {
      "type": "recommend_remediation",
      "action": "create_optimization_ticket_and_apply_category_specific_remediation"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "model-routing",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0358 - Groq not positioned as latency-critical path only

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-005
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** cost
- **Priority:** 50
- **Description:** Groq's LPU advantage is latency, not throughput pricing - routing all traffic through Groq including non-latency-critical steps overspends.

```yaml
rule_id: URF-0358
name: "Groq not positioned as latency-critical path only"
severity: optimization
category: cost
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "model_routing_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Groq's LPU advantage is latency, not throughput pricing - routing all traffic through Groq including non-latency-critical steps overspends."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_model_routing_by_complexity_cost_and_latency"
    },
    {
      "type": "tag_run",
      "tags": [
        "cost",
        "routing",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0359 - Streaming not used for real-time agent output

- **Source:** Token+Agent RuleEngine Catalog / GROQ-AGT-006
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Groq's main advantage is time-to-first-token - not streaming negates this benefit, making users wait for full response before seeing output.

```yaml
rule_id: URF-0359
name: "Streaming not used for real-time agent output"
severity: warning
category: performance
conditions:
{
  "all": [
    {
      "fact": "request.provider",
      "operator": "equals",
      "value": "groq"
    },
    {
      "fact": "streaming_enabled",
      "operator": "matches_risk_pattern",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Groq's main advantage is time-to-first-token - not streaming negates this benefit, making users wait for full response before seeing output."
    },
    {
      "type": "recommend_remediation",
      "action": "enable_streaming_progress_updates_for_interactive_runs"
    },
    {
      "type": "tag_run",
      "tags": [
        "streaming",
        "performance",
        "groq"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "No rule violation detected; continue monitoring this metric."
    }
  ]
}
```

### URF-0360 - Enterprise Agentic Automation Optimization Rule 001

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-001
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** Universal enterprise automation governance rule 001 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0360
name: "Enterprise Agentic Automation Optimization Rule 001"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_001.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 001 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_001"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 001 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0361 - Enterprise Agentic Automation Optimization Rule 002

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-002
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 99
- **Description:** Universal enterprise automation governance rule 002 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0361
name: "Enterprise Agentic Automation Optimization Rule 002"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_002.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 002 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_002"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 002 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0362 - Enterprise Agentic Automation Optimization Rule 003

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-003
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 99
- **Description:** Universal enterprise automation governance rule 003 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0362
name: "Enterprise Agentic Automation Optimization Rule 003"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_003.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 003 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_003"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 003 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0363 - Enterprise Agentic Automation Optimization Rule 004

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-004
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 98
- **Description:** Universal enterprise automation governance rule 004 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0363
name: "Enterprise Agentic Automation Optimization Rule 004"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_004.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 004 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_004"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 004 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0364 - Enterprise Agentic Automation Optimization Rule 005

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-005
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 98
- **Description:** Universal enterprise automation governance rule 005 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0364
name: "Enterprise Agentic Automation Optimization Rule 005"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_005.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 005 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_005"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 005 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0365 - Enterprise Agentic Automation Optimization Rule 006

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-006
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 97
- **Description:** Universal enterprise automation governance rule 006 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0365
name: "Enterprise Agentic Automation Optimization Rule 006"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_006.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 006 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_006"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 006 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0366 - Enterprise Agentic Automation Optimization Rule 007

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-007
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 97
- **Description:** Universal enterprise automation governance rule 007 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0366
name: "Enterprise Agentic Automation Optimization Rule 007"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_007.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 007 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_007"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 007 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0367 - Enterprise Agentic Automation Optimization Rule 008

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-008
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 96
- **Description:** Universal enterprise automation governance rule 008 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0367
name: "Enterprise Agentic Automation Optimization Rule 008"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_008.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 008 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_008"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 008 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0368 - Enterprise Agentic Automation Optimization Rule 009

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-009
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 96
- **Description:** Universal enterprise automation governance rule 009 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0368
name: "Enterprise Agentic Automation Optimization Rule 009"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_009.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 009 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_009"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 009 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0369 - Enterprise Agentic Automation Optimization Rule 010

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-010
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Universal enterprise automation governance rule 010 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0369
name: "Enterprise Agentic Automation Optimization Rule 010"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_010.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 010 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_010"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 010 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0370 - Enterprise Agentic Automation Optimization Rule 011

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-011
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Universal enterprise automation governance rule 011 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0370
name: "Enterprise Agentic Automation Optimization Rule 011"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_011.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 011 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_011"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 011 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0371 - Enterprise Agentic Automation Optimization Rule 012

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-012
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 94
- **Description:** Universal enterprise automation governance rule 012 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0371
name: "Enterprise Agentic Automation Optimization Rule 012"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_012.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 012 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_012"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 012 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0372 - Enterprise Agentic Automation Optimization Rule 013

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-013
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 94
- **Description:** Universal enterprise automation governance rule 013 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0372
name: "Enterprise Agentic Automation Optimization Rule 013"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_013.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 013 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_013"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 013 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0373 - Enterprise Agentic Automation Optimization Rule 014

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-014
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 93
- **Description:** Universal enterprise automation governance rule 014 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0373
name: "Enterprise Agentic Automation Optimization Rule 014"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_014.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 014 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_014"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 014 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0374 - Enterprise Agentic Automation Optimization Rule 015

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-015
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 93
- **Description:** Universal enterprise automation governance rule 015 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0374
name: "Enterprise Agentic Automation Optimization Rule 015"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_015.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 015 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_015"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "governance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 015 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0375 - Enterprise Agentic Automation Optimization Rule 016

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-016
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 92
- **Description:** Universal enterprise automation governance rule 016 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0375
name: "Enterprise Agentic Automation Optimization Rule 016"
severity: critical
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_016.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 016 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_016"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 016 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0376 - Enterprise Agentic Automation Optimization Rule 017

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-017
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 92
- **Description:** Universal enterprise automation governance rule 017 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0376
name: "Enterprise Agentic Automation Optimization Rule 017"
severity: critical
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_017.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 017 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_017"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 017 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0377 - Enterprise Agentic Automation Optimization Rule 018

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-018
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 91
- **Description:** Universal enterprise automation governance rule 018 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0377
name: "Enterprise Agentic Automation Optimization Rule 018"
severity: critical
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_018.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 018 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_018"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 018 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0378 - Enterprise Agentic Automation Optimization Rule 019

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-019
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 91
- **Description:** Universal enterprise automation governance rule 019 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0378
name: "Enterprise Agentic Automation Optimization Rule 019"
severity: critical
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_019.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 019 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_019"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 019 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0379 - Enterprise Agentic Automation Optimization Rule 020

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-020
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 90
- **Description:** Universal enterprise automation governance rule 020 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0379
name: "Enterprise Agentic Automation Optimization Rule 020"
severity: critical
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_020.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Enterprise automation optimization rule 020 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_020"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 020 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0380 - Enterprise Agentic Automation Optimization Rule 021

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-021
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 90
- **Description:** Universal enterprise automation governance rule 021 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0380
name: "Enterprise Agentic Automation Optimization Rule 021"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_021.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 021 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_021"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 021 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0381 - Enterprise Agentic Automation Optimization Rule 022

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-022
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 89
- **Description:** Universal enterprise automation governance rule 022 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0381
name: "Enterprise Agentic Automation Optimization Rule 022"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_022.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 022 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_022"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 022 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0382 - Enterprise Agentic Automation Optimization Rule 023

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-023
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 89
- **Description:** Universal enterprise automation governance rule 023 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0382
name: "Enterprise Agentic Automation Optimization Rule 023"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_023.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 023 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_023"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 023 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0383 - Enterprise Agentic Automation Optimization Rule 024

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-024
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 88
- **Description:** Universal enterprise automation governance rule 024 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0383
name: "Enterprise Agentic Automation Optimization Rule 024"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_024.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 024 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_024"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 024 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0384 - Enterprise Agentic Automation Optimization Rule 025

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-025
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 88
- **Description:** Universal enterprise automation governance rule 025 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0384
name: "Enterprise Agentic Automation Optimization Rule 025"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_025.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 025 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_025"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 025 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0385 - Enterprise Agentic Automation Optimization Rule 026

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-026
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 87
- **Description:** Universal enterprise automation governance rule 026 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0385
name: "Enterprise Agentic Automation Optimization Rule 026"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_026.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 026 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_026"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 026 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0386 - Enterprise Agentic Automation Optimization Rule 027

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-027
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 87
- **Description:** Universal enterprise automation governance rule 027 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0386
name: "Enterprise Agentic Automation Optimization Rule 027"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_027.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 027 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_027"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 027 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0387 - Enterprise Agentic Automation Optimization Rule 028

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-028
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 86
- **Description:** Universal enterprise automation governance rule 028 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0387
name: "Enterprise Agentic Automation Optimization Rule 028"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_028.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 028 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_028"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 028 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0388 - Enterprise Agentic Automation Optimization Rule 029

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-029
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 86
- **Description:** Universal enterprise automation governance rule 029 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0388
name: "Enterprise Agentic Automation Optimization Rule 029"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_029.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 029 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_029"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 029 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0389 - Enterprise Agentic Automation Optimization Rule 030

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-030
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 85
- **Description:** Universal enterprise automation governance rule 030 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0389
name: "Enterprise Agentic Automation Optimization Rule 030"
severity: warning
category: cost-control
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_030.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 030 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_030"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "cost-control"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 030 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0390 - Enterprise Agentic Automation Optimization Rule 031

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-031
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 85
- **Description:** Universal enterprise automation governance rule 031 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0390
name: "Enterprise Agentic Automation Optimization Rule 031"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_031.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 031 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_031"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 031 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0391 - Enterprise Agentic Automation Optimization Rule 032

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-032
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 84
- **Description:** Universal enterprise automation governance rule 032 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0391
name: "Enterprise Agentic Automation Optimization Rule 032"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_032.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 032 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_032"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 032 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0392 - Enterprise Agentic Automation Optimization Rule 033

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-033
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 84
- **Description:** Universal enterprise automation governance rule 033 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0392
name: "Enterprise Agentic Automation Optimization Rule 033"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_033.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 033 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_033"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 033 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0393 - Enterprise Agentic Automation Optimization Rule 034

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-034
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 83
- **Description:** Universal enterprise automation governance rule 034 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0393
name: "Enterprise Agentic Automation Optimization Rule 034"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_034.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 034 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_034"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 034 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0394 - Enterprise Agentic Automation Optimization Rule 035

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-035
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 83
- **Description:** Universal enterprise automation governance rule 035 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0394
name: "Enterprise Agentic Automation Optimization Rule 035"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_035.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 035 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_035"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 035 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0395 - Enterprise Agentic Automation Optimization Rule 036

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-036
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 82
- **Description:** Universal enterprise automation governance rule 036 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0395
name: "Enterprise Agentic Automation Optimization Rule 036"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_036.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 036 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_036"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 036 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0396 - Enterprise Agentic Automation Optimization Rule 037

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-037
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 82
- **Description:** Universal enterprise automation governance rule 037 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0396
name: "Enterprise Agentic Automation Optimization Rule 037"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_037.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 037 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_037"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 037 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0397 - Enterprise Agentic Automation Optimization Rule 038

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-038
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 81
- **Description:** Universal enterprise automation governance rule 038 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0397
name: "Enterprise Agentic Automation Optimization Rule 038"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_038.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 038 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_038"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 038 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0398 - Enterprise Agentic Automation Optimization Rule 039

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-039
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 81
- **Description:** Universal enterprise automation governance rule 039 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0398
name: "Enterprise Agentic Automation Optimization Rule 039"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_039.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 039 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_039"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 039 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0399 - Enterprise Agentic Automation Optimization Rule 040

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-040
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 80
- **Description:** Universal enterprise automation governance rule 040 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0399
name: "Enterprise Agentic Automation Optimization Rule 040"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_040.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 040 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_040"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 040 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0400 - Enterprise Agentic Automation Optimization Rule 041

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-041
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 80
- **Description:** Universal enterprise automation governance rule 041 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0400
name: "Enterprise Agentic Automation Optimization Rule 041"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_041.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 041 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_041"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 041 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0401 - Enterprise Agentic Automation Optimization Rule 042

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-042
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 79
- **Description:** Universal enterprise automation governance rule 042 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0401
name: "Enterprise Agentic Automation Optimization Rule 042"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_042.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 042 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_042"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 042 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0402 - Enterprise Agentic Automation Optimization Rule 043

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-043
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 79
- **Description:** Universal enterprise automation governance rule 043 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0402
name: "Enterprise Agentic Automation Optimization Rule 043"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_043.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 043 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_043"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 043 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0403 - Enterprise Agentic Automation Optimization Rule 044

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-044
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 78
- **Description:** Universal enterprise automation governance rule 044 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0403
name: "Enterprise Agentic Automation Optimization Rule 044"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_044.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 044 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_044"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 044 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0404 - Enterprise Agentic Automation Optimization Rule 045

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-045
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 78
- **Description:** Universal enterprise automation governance rule 045 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0404
name: "Enterprise Agentic Automation Optimization Rule 045"
severity: warning
category: reliability
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_045.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 045 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_045"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "reliability"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 045 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0405 - Enterprise Agentic Automation Optimization Rule 046

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-046
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 77
- **Description:** Universal enterprise automation governance rule 046 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0405
name: "Enterprise Agentic Automation Optimization Rule 046"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_046.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 046 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_046"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 046 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0406 - Enterprise Agentic Automation Optimization Rule 047

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-047
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 77
- **Description:** Universal enterprise automation governance rule 047 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0406
name: "Enterprise Agentic Automation Optimization Rule 047"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_047.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 047 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_047"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 047 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0407 - Enterprise Agentic Automation Optimization Rule 048

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-048
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 76
- **Description:** Universal enterprise automation governance rule 048 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0407
name: "Enterprise Agentic Automation Optimization Rule 048"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_048.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 048 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_048"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 048 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0408 - Enterprise Agentic Automation Optimization Rule 049

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-049
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 76
- **Description:** Universal enterprise automation governance rule 049 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0408
name: "Enterprise Agentic Automation Optimization Rule 049"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_049.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 049 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_049"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 049 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0409 - Enterprise Agentic Automation Optimization Rule 050

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-050
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 75
- **Description:** Universal enterprise automation governance rule 050 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0409
name: "Enterprise Agentic Automation Optimization Rule 050"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_050.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 050 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_050"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 050 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0410 - Enterprise Agentic Automation Optimization Rule 051

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-051
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 75
- **Description:** Universal enterprise automation governance rule 051 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0410
name: "Enterprise Agentic Automation Optimization Rule 051"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_051.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 051 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_051"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 051 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0411 - Enterprise Agentic Automation Optimization Rule 052

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-052
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 74
- **Description:** Universal enterprise automation governance rule 052 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0411
name: "Enterprise Agentic Automation Optimization Rule 052"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_052.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 052 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_052"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 052 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0412 - Enterprise Agentic Automation Optimization Rule 053

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-053
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 74
- **Description:** Universal enterprise automation governance rule 053 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0412
name: "Enterprise Agentic Automation Optimization Rule 053"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_053.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 053 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_053"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 053 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0413 - Enterprise Agentic Automation Optimization Rule 054

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-054
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 73
- **Description:** Universal enterprise automation governance rule 054 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0413
name: "Enterprise Agentic Automation Optimization Rule 054"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_054.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 054 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_054"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 054 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0414 - Enterprise Agentic Automation Optimization Rule 055

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-055
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 73
- **Description:** Universal enterprise automation governance rule 055 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0414
name: "Enterprise Agentic Automation Optimization Rule 055"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_055.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 055 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_055"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 055 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0415 - Enterprise Agentic Automation Optimization Rule 056

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-056
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 72
- **Description:** Universal enterprise automation governance rule 056 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0415
name: "Enterprise Agentic Automation Optimization Rule 056"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_056.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 056 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_056"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 056 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0416 - Enterprise Agentic Automation Optimization Rule 057

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-057
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 72
- **Description:** Universal enterprise automation governance rule 057 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0416
name: "Enterprise Agentic Automation Optimization Rule 057"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_057.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 057 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_057"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 057 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0417 - Enterprise Agentic Automation Optimization Rule 058

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-058
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 71
- **Description:** Universal enterprise automation governance rule 058 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0417
name: "Enterprise Agentic Automation Optimization Rule 058"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_058.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 058 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_058"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 058 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0418 - Enterprise Agentic Automation Optimization Rule 059

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-059
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 71
- **Description:** Universal enterprise automation governance rule 059 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0418
name: "Enterprise Agentic Automation Optimization Rule 059"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_059.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 059 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_059"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 059 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0419 - Enterprise Agentic Automation Optimization Rule 060

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-060
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 70
- **Description:** Universal enterprise automation governance rule 060 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0419
name: "Enterprise Agentic Automation Optimization Rule 060"
severity: warning
category: agent-orchestration
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_060.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 060 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_060"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "agent-orchestration"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 060 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0420 - Enterprise Agentic Automation Optimization Rule 061

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-061
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Universal enterprise automation governance rule 061 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0420
name: "Enterprise Agentic Automation Optimization Rule 061"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_061.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 061 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_061"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 061 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0421 - Enterprise Agentic Automation Optimization Rule 062

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-062
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 69
- **Description:** Universal enterprise automation governance rule 062 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0421
name: "Enterprise Agentic Automation Optimization Rule 062"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_062.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 062 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_062"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 062 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0422 - Enterprise Agentic Automation Optimization Rule 063

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-063
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 69
- **Description:** Universal enterprise automation governance rule 063 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0422
name: "Enterprise Agentic Automation Optimization Rule 063"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_063.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 063 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_063"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 063 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0423 - Enterprise Agentic Automation Optimization Rule 064

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-064
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 68
- **Description:** Universal enterprise automation governance rule 064 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0423
name: "Enterprise Agentic Automation Optimization Rule 064"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_064.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 064 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_064"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 064 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0424 - Enterprise Agentic Automation Optimization Rule 065

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-065
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 68
- **Description:** Universal enterprise automation governance rule 065 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0424
name: "Enterprise Agentic Automation Optimization Rule 065"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_065.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 065 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_065"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 065 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0425 - Enterprise Agentic Automation Optimization Rule 066

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-066
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 67
- **Description:** Universal enterprise automation governance rule 066 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0425
name: "Enterprise Agentic Automation Optimization Rule 066"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_066.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 066 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_066"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 066 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0426 - Enterprise Agentic Automation Optimization Rule 067

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-067
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 67
- **Description:** Universal enterprise automation governance rule 067 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0426
name: "Enterprise Agentic Automation Optimization Rule 067"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_067.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 067 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_067"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 067 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0427 - Enterprise Agentic Automation Optimization Rule 068

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-068
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 66
- **Description:** Universal enterprise automation governance rule 068 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0427
name: "Enterprise Agentic Automation Optimization Rule 068"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_068.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 068 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_068"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 068 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0428 - Enterprise Agentic Automation Optimization Rule 069

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-069
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 66
- **Description:** Universal enterprise automation governance rule 069 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0428
name: "Enterprise Agentic Automation Optimization Rule 069"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_069.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 069 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_069"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 069 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0429 - Enterprise Agentic Automation Optimization Rule 070

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-070
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 65
- **Description:** Universal enterprise automation governance rule 070 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0429
name: "Enterprise Agentic Automation Optimization Rule 070"
severity: warning
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_070.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Enterprise automation optimization rule 070 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_070"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 070 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0430 - Enterprise Agentic Automation Optimization Rule 071

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-071
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 65
- **Description:** Universal enterprise automation governance rule 071 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0430
name: "Enterprise Agentic Automation Optimization Rule 071"
severity: optimization
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_071.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 071 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_071"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 071 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0431 - Enterprise Agentic Automation Optimization Rule 072

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-072
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 64
- **Description:** Universal enterprise automation governance rule 072 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0431
name: "Enterprise Agentic Automation Optimization Rule 072"
severity: optimization
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_072.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 072 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_072"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 072 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0432 - Enterprise Agentic Automation Optimization Rule 073

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-073
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 64
- **Description:** Universal enterprise automation governance rule 073 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0432
name: "Enterprise Agentic Automation Optimization Rule 073"
severity: optimization
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_073.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 073 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_073"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 073 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0433 - Enterprise Agentic Automation Optimization Rule 074

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-074
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 63
- **Description:** Universal enterprise automation governance rule 074 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0433
name: "Enterprise Agentic Automation Optimization Rule 074"
severity: optimization
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_074.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 074 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_074"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 074 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0434 - Enterprise Agentic Automation Optimization Rule 075

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-075
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 63
- **Description:** Universal enterprise automation governance rule 075 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0434
name: "Enterprise Agentic Automation Optimization Rule 075"
severity: optimization
category: safety
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_075.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 075 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_075"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "safety"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 075 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0435 - Enterprise Agentic Automation Optimization Rule 076

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-076
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 62
- **Description:** Universal enterprise automation governance rule 076 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0435
name: "Enterprise Agentic Automation Optimization Rule 076"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_076.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 076 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_076"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 076 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0436 - Enterprise Agentic Automation Optimization Rule 077

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-077
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 62
- **Description:** Universal enterprise automation governance rule 077 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0436
name: "Enterprise Agentic Automation Optimization Rule 077"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_077.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 077 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_077"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 077 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0437 - Enterprise Agentic Automation Optimization Rule 078

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-078
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 61
- **Description:** Universal enterprise automation governance rule 078 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0437
name: "Enterprise Agentic Automation Optimization Rule 078"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_078.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 078 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_078"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 078 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0438 - Enterprise Agentic Automation Optimization Rule 079

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-079
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 61
- **Description:** Universal enterprise automation governance rule 079 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0438
name: "Enterprise Agentic Automation Optimization Rule 079"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_079.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 079 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_079"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 079 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0439 - Enterprise Agentic Automation Optimization Rule 080

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-080
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 60
- **Description:** Universal enterprise automation governance rule 080 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0439
name: "Enterprise Agentic Automation Optimization Rule 080"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_080.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 080 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_080"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 080 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0440 - Enterprise Agentic Automation Optimization Rule 081

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-081
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 60
- **Description:** Universal enterprise automation governance rule 081 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0440
name: "Enterprise Agentic Automation Optimization Rule 081"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_081.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 081 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_081"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 081 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0441 - Enterprise Agentic Automation Optimization Rule 082

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-082
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 59
- **Description:** Universal enterprise automation governance rule 082 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0441
name: "Enterprise Agentic Automation Optimization Rule 082"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_082.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 082 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_082"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 082 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0442 - Enterprise Agentic Automation Optimization Rule 083

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-083
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 59
- **Description:** Universal enterprise automation governance rule 083 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0442
name: "Enterprise Agentic Automation Optimization Rule 083"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_083.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 083 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_083"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 083 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0443 - Enterprise Agentic Automation Optimization Rule 084

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-084
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 58
- **Description:** Universal enterprise automation governance rule 084 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0443
name: "Enterprise Agentic Automation Optimization Rule 084"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_084.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 084 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_084"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 084 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0444 - Enterprise Agentic Automation Optimization Rule 085

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-085
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 58
- **Description:** Universal enterprise automation governance rule 085 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0444
name: "Enterprise Agentic Automation Optimization Rule 085"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_085.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 085 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_085"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 085 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0445 - Enterprise Agentic Automation Optimization Rule 086

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-086
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 57
- **Description:** Universal enterprise automation governance rule 086 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0445
name: "Enterprise Agentic Automation Optimization Rule 086"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_086.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 086 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_086"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 086 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0446 - Enterprise Agentic Automation Optimization Rule 087

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-087
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 57
- **Description:** Universal enterprise automation governance rule 087 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0446
name: "Enterprise Agentic Automation Optimization Rule 087"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_087.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 087 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_087"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 087 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0447 - Enterprise Agentic Automation Optimization Rule 088

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-088
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 56
- **Description:** Universal enterprise automation governance rule 088 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0447
name: "Enterprise Agentic Automation Optimization Rule 088"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_088.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 088 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_088"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 088 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0448 - Enterprise Agentic Automation Optimization Rule 089

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-089
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 56
- **Description:** Universal enterprise automation governance rule 089 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0448
name: "Enterprise Agentic Automation Optimization Rule 089"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_089.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 089 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_089"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 089 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0449 - Enterprise Agentic Automation Optimization Rule 090

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-090
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 55
- **Description:** Universal enterprise automation governance rule 090 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0449
name: "Enterprise Agentic Automation Optimization Rule 090"
severity: optimization
category: performance
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_090.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 090 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_090"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "performance"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 090 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0450 - Enterprise Agentic Automation Optimization Rule 091

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-091
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 55
- **Description:** Universal enterprise automation governance rule 091 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0450
name: "Enterprise Agentic Automation Optimization Rule 091"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_091.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 091 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_091"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 091 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0451 - Enterprise Agentic Automation Optimization Rule 092

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-092
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 54
- **Description:** Universal enterprise automation governance rule 092 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0451
name: "Enterprise Agentic Automation Optimization Rule 092"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_092.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 092 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_092"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 092 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0452 - Enterprise Agentic Automation Optimization Rule 093

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-093
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 54
- **Description:** Universal enterprise automation governance rule 093 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0452
name: "Enterprise Agentic Automation Optimization Rule 093"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_093.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 093 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_093"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 093 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0453 - Enterprise Agentic Automation Optimization Rule 094

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-094
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 53
- **Description:** Universal enterprise automation governance rule 094 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0453
name: "Enterprise Agentic Automation Optimization Rule 094"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_094.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 094 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_094"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 094 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0454 - Enterprise Agentic Automation Optimization Rule 095

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-095
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 53
- **Description:** Universal enterprise automation governance rule 095 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0454
name: "Enterprise Agentic Automation Optimization Rule 095"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_095.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 095 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_095"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 095 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0455 - Enterprise Agentic Automation Optimization Rule 096

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-096
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 52
- **Description:** Universal enterprise automation governance rule 096 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0455
name: "Enterprise Agentic Automation Optimization Rule 096"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_096.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 096 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_096"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 096 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0456 - Enterprise Agentic Automation Optimization Rule 097

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-097
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 52
- **Description:** Universal enterprise automation governance rule 097 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0456
name: "Enterprise Agentic Automation Optimization Rule 097"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_097.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 097 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_097"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 097 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0457 - Enterprise Agentic Automation Optimization Rule 098

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-098
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 51
- **Description:** Universal enterprise automation governance rule 098 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0457
name: "Enterprise Agentic Automation Optimization Rule 098"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_098.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 098 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_098"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 098 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0458 - Enterprise Agentic Automation Optimization Rule 099

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-099
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 51
- **Description:** Universal enterprise automation governance rule 099 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0458
name: "Enterprise Agentic Automation Optimization Rule 099"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_099.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 099 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_099"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 099 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0459 - Enterprise Agentic Automation Optimization Rule 100

- **Source:** 100 Enterprise Agentic Automation Rules / EAUTO-100
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 50
- **Description:** Universal enterprise automation governance rule 100 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```yaml
rule_id: URF-0459
name: "Enterprise Agentic Automation Optimization Rule 100"
severity: optimization
category: continuous-improvement
conditions:
{
  "all": [
    {
      "fact": "automation.enabled",
      "operator": "equals",
      "value": true
    },
    {
      "fact": "enterprise.rule_100.condition_detected",
      "operator": "equals",
      "value": true
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "optimization",
      "message": "Enterprise automation optimization rule 100 triggered."
    },
    {
      "type": "recommend_remediation",
      "action": "apply_enterprise_automation_optimization_100"
    },
    {
      "type": "tag_run",
      "tags": [
        "enterprise",
        "automation",
        "agentic-ai",
        "continuous-improvement"
      ]
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "Enterprise automation rule 100 did not trigger; continue monitoring."
    }
  ]
}
```

### URF-0460 - Model Manager - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-001
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** model-management
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Model Manager role has at least a 2 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0460
name: "Model Manager - Python competency threshold"
severity: warning
category: model-management
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Model Manager"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Model Manager requires Python score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Model Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "Model Manager Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Model Manager meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0461 - ML Engineer - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-002
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** modeling-algorithms
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 3 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0461
name: "ML Engineer - Python competency threshold"
severity: critical
category: modeling-algorithms
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "ML Engineer requires Python score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0462 - Data Engineer - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-003
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0462
name: "Data Engineer - Python competency threshold"
severity: critical
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Python score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0463 - Analytics Engineer - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-004
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** analytics
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 2 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0463
name: "Analytics Engineer - Python competency threshold"
severity: warning
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Analytics Engineer requires Python score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0464 - AI Architect - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-005
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0464
name: "AI Architect - Python competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires Python score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0465 - AI Risk and Governance Specialist - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-006
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** governance
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 2 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0465
name: "AI Risk and Governance Specialist - Python competency threshold"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Risk and Governance Specialist requires Python score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0466 - Head of AI - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-007
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** leadership
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Head of AI role has at least a 2 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0466
name: "Head of AI - Python competency threshold"
severity: warning
category: leadership
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Head of AI"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Head of AI requires Python score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Head of AI"
    },
    {
      "type": "require_certification_review",
      "certification": "Head of AI Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Head of AI meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0467 - AI Product Manager - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-008
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** product
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Product Manager role has at least a 2 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0467
name: "AI Product Manager - Python competency threshold"
severity: warning
category: product
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Product Manager"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Product Manager requires Python score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for AI Product Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Product Manager Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Product Manager meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0468 - Data Scientist - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-009
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-science
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 3 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0468
name: "Data Scientist - Python competency threshold"
severity: critical
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Scientist requires Python score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0469 - Agent Engineer - Python competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-010
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for Python. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0469
name: "Agent Engineer - Python competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.python",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires Python score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Python upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Python readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Python threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0470 - ML Engineer - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-011
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** modeling-algorithms
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 3 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0470
name: "ML Engineer - DL Frameworks competency threshold"
severity: critical
category: modeling-algorithms
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "ML Engineer requires DL Frameworks score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0471 - Data Engineer - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-012
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 2 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0471
name: "Data Engineer - DL Frameworks competency threshold"
severity: warning
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Engineer requires DL Frameworks score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0472 - Analytics Engineer - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-013
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** analytics
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 2 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0472
name: "Analytics Engineer - DL Frameworks competency threshold"
severity: warning
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Analytics Engineer requires DL Frameworks score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0473 - AI Architect - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-014
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** architecture
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 2 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0473
name: "AI Architect - DL Frameworks competency threshold"
severity: warning
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Architect requires DL Frameworks score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0474 - Data Scientist - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-015
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-science
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 2 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0474
name: "Data Scientist - DL Frameworks competency threshold"
severity: warning
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Scientist requires DL Frameworks score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0475 - Agent Engineer - DL Frameworks competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-016
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for DL Frameworks. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0475
name: "Agent Engineer - DL Frameworks competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.dl_frameworks",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires DL Frameworks score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "DL Frameworks upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer DL Frameworks readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the DL Frameworks threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0476 - ML Engineer - ML Algorithms and Theory competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-017
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** modeling-algorithms
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 3 competency score for ML Algorithms and Theory. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0476
name: "ML Engineer - ML Algorithms and Theory competency threshold"
severity: critical
category: modeling-algorithms
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.ml_algorithms_and_theory",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "ML Engineer requires ML Algorithms and Theory score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "ML Algorithms and Theory upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer ML Algorithms and Theory readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the ML Algorithms and Theory threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0477 - Analytics Engineer - ML Algorithms and Theory competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-018
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** analytics
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 3 competency score for ML Algorithms and Theory. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0477
name: "Analytics Engineer - ML Algorithms and Theory competency threshold"
severity: critical
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.ml_algorithms_and_theory",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Analytics Engineer requires ML Algorithms and Theory score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "ML Algorithms and Theory upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer ML Algorithms and Theory readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the ML Algorithms and Theory threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0478 - Data Scientist - ML Algorithms and Theory competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-019
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-science
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 3 competency score for ML Algorithms and Theory. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0478
name: "Data Scientist - ML Algorithms and Theory competency threshold"
severity: critical
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.ml_algorithms_and_theory",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Scientist requires ML Algorithms and Theory score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "ML Algorithms and Theory upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist ML Algorithms and Theory readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the ML Algorithms and Theory threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0479 - Agent Engineer - ML Algorithms and Theory competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-020
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for ML Algorithms and Theory. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0479
name: "Agent Engineer - ML Algorithms and Theory competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.ml_algorithms_and_theory",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires ML Algorithms and Theory score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "ML Algorithms and Theory upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer ML Algorithms and Theory readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the ML Algorithms and Theory threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0480 - AI Risk and Governance Specialist - ML Algorithms and Theory competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-021
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** governance
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 2 competency score for ML Algorithms and Theory. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0480
name: "AI Risk and Governance Specialist - ML Algorithms and Theory competency threshold"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.ml_algorithms_and_theory",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Risk and Governance Specialist requires ML Algorithms and Theory score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "ML Algorithms and Theory upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist ML Algorithms and Theory readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the ML Algorithms and Theory threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0481 - AI Architect - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-022
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0481
name: "AI Architect - GenAI, RAG and Agent Systems competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires GenAI, RAG and Agent Systems score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0482 - AI Risk and Governance Specialist - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-023
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 3 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0482
name: "AI Risk and Governance Specialist - GenAI, RAG and Agent Systems competency threshold"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Risk and Governance Specialist requires GenAI, RAG and Agent Systems score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0483 - Agent Engineer - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-024
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0483
name: "Agent Engineer - GenAI, RAG and Agent Systems competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires GenAI, RAG and Agent Systems score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0484 - Knowledge Engineer - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-025
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** knowledge-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Knowledge Engineer role has at least a 3 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0484
name: "Knowledge Engineer - GenAI, RAG and Agent Systems competency threshold"
severity: critical
category: knowledge-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Knowledge Engineer"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Knowledge Engineer requires GenAI, RAG and Agent Systems score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for Knowledge Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Knowledge Engineer GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Knowledge Engineer meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0485 - Prompt Engineer - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-026
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** prompt-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Prompt Engineer role has at least a 2 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0485
name: "Prompt Engineer - GenAI, RAG and Agent Systems competency threshold"
severity: warning
category: prompt-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Prompt Engineer"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Prompt Engineer requires GenAI, RAG and Agent Systems score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for Prompt Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Prompt Engineer GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Prompt Engineer meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0486 - Head of AI - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-027
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** leadership
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Head of AI role has at least a 2 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0486
name: "Head of AI - GenAI, RAG and Agent Systems competency threshold"
severity: warning
category: leadership
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Head of AI"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Head of AI requires GenAI, RAG and Agent Systems score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for Head of AI"
    },
    {
      "type": "require_certification_review",
      "certification": "Head of AI GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Head of AI meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0487 - AI Product Manager - GenAI, RAG and Agent Systems competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-028
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** product
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Product Manager role has at least a 2 competency score for GenAI, RAG and Agent Systems. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0487
name: "AI Product Manager - GenAI, RAG and Agent Systems competency threshold"
severity: warning
category: product
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Product Manager"
    },
    {
      "fact": "employee.skills.genai_rag_and_agent_systems",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Product Manager requires GenAI, RAG and Agent Systems score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "GenAI, RAG and Agent Systems upskilling for AI Product Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Product Manager GenAI, RAG and Agent Systems readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Product Manager meets the GenAI, RAG and Agent Systems threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0488 - AI Architect - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-029
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0488
name: "AI Architect - AI Evaluation and Testing competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0489 - AI Risk and Governance Specialist - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-030
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0489
name: "AI Risk and Governance Specialist - AI Evaluation and Testing competency threshold"
severity: critical
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Risk and Governance Specialist requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0490 - Agent Engineer - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-031
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0490
name: "Agent Engineer - AI Evaluation and Testing competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0491 - Model Validator - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-032
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** model-validation
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Model Validator role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0491
name: "Model Validator - AI Evaluation and Testing competency threshold"
severity: critical
category: model-validation
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Model Validator"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Model Validator requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for Model Validator"
    },
    {
      "type": "require_certification_review",
      "certification": "Model Validator AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Model Validator meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0492 - Prompt Engineer - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-033
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** prompt-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Prompt Engineer role has at least a 2 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0492
name: "Prompt Engineer - AI Evaluation and Testing competency threshold"
severity: warning
category: prompt-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Prompt Engineer"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Prompt Engineer requires AI Evaluation and Testing score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for Prompt Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Prompt Engineer AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Prompt Engineer meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0493 - Knowledge Engineer - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-034
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** knowledge-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Knowledge Engineer role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0493
name: "Knowledge Engineer - AI Evaluation and Testing competency threshold"
severity: critical
category: knowledge-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Knowledge Engineer"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Knowledge Engineer requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for Knowledge Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Knowledge Engineer AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Knowledge Engineer meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0494 - AI Ethicist - AI Evaluation and Testing competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-035
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** ethics
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Ethicist role has at least a 3 competency score for AI Evaluation and Testing. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0494
name: "AI Ethicist - AI Evaluation and Testing competency threshold"
severity: critical
category: ethics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Ethicist"
    },
    {
      "fact": "employee.skills.ai_evaluation_and_testing",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Ethicist requires AI Evaluation and Testing score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "AI Evaluation and Testing upskilling for AI Ethicist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Ethicist AI Evaluation and Testing readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Ethicist meets the AI Evaluation and Testing threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0495 - Data Engineer - SQL competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-036
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for SQL. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0495
name: "Data Engineer - SQL competency threshold"
severity: critical
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.sql",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires SQL score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "SQL upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer SQL readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the SQL threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0496 - Data Scientist - SQL competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-037
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-science
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 2 competency score for SQL. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0496
name: "Data Scientist - SQL competency threshold"
severity: warning
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.sql",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Scientist requires SQL score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "SQL upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist SQL readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the SQL threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0497 - Analytics Engineer - SQL competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-038
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** analytics
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 2 competency score for SQL. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0497
name: "Analytics Engineer - SQL competency threshold"
severity: warning
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.sql",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Analytics Engineer requires SQL score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "SQL upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer SQL readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the SQL threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0498 - Agent Engineer - SQL competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-039
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for SQL. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0498
name: "Agent Engineer - SQL competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.sql",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires SQL score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "SQL upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer SQL readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the SQL threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0499 - Decision Engineer - SQL competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-040
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** decision-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 2 competency score for SQL. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0499
name: "Decision Engineer - SQL competency threshold"
severity: warning
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.sql",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Decision Engineer requires SQL score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "SQL upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer SQL readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the SQL threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0500 - Knowledge Engineer - Vector Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-041
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** knowledge-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Knowledge Engineer role has at least a 3 competency score for Vector Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0500
name: "Knowledge Engineer - Vector Databases competency threshold"
severity: critical
category: knowledge-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Knowledge Engineer"
    },
    {
      "fact": "employee.skills.vector_databases",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Knowledge Engineer requires Vector Databases score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Vector Databases upskilling for Knowledge Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Knowledge Engineer Vector Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Knowledge Engineer meets the Vector Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0501 - Agent Engineer - Vector Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-042
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for Vector Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0501
name: "Agent Engineer - Vector Databases competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.vector_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires Vector Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Vector Databases upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Vector Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Vector Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0502 - AI Architect - Vector Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-043
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** architecture
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 2 competency score for Vector Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0502
name: "AI Architect - Vector Databases competency threshold"
severity: warning
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.vector_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Architect requires Vector Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Vector Databases upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Vector Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Vector Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0503 - AI Risk and Governance Specialist - Vector Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-044
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** governance
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 2 competency score for Vector Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0503
name: "AI Risk and Governance Specialist - Vector Databases competency threshold"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.vector_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Risk and Governance Specialist requires Vector Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Vector Databases upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist Vector Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the Vector Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0504 - Data Engineer - Vector Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-045
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 2 competency score for Vector Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0504
name: "Data Engineer - Vector Databases competency threshold"
severity: warning
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.vector_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Engineer requires Vector Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Vector Databases upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Vector Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Vector Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0505 - Data Engineer - NoSQL Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-046
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for NoSQL Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0505
name: "Data Engineer - NoSQL Databases competency threshold"
severity: critical
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.nosql_databases",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires NoSQL Databases score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "NoSQL Databases upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer NoSQL Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the NoSQL Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0506 - Data Scientist - NoSQL Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-047
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-science
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 2 competency score for NoSQL Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0506
name: "Data Scientist - NoSQL Databases competency threshold"
severity: warning
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.nosql_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Scientist requires NoSQL Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "NoSQL Databases upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist NoSQL Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the NoSQL Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0507 - Agent Engineer - NoSQL Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-048
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for NoSQL Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0507
name: "Agent Engineer - NoSQL Databases competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.nosql_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires NoSQL Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "NoSQL Databases upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer NoSQL Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the NoSQL Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0508 - AI Architect - NoSQL Databases competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-049
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** architecture
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 2 competency score for NoSQL Databases. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0508
name: "AI Architect - NoSQL Databases competency threshold"
severity: warning
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.nosql_databases",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Architect requires NoSQL Databases score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "NoSQL Databases upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect NoSQL Databases readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the NoSQL Databases threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0509 - Data Engineer - Data Wrangling and Feature Engineering competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-050
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Data Wrangling and Feature Engineering. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0509
name: "Data Engineer - Data Wrangling and Feature Engineering competency threshold"
severity: critical
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.data_wrangling_and_feature_engineering",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Data Wrangling and Feature Engineering score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Wrangling and Feature Engineering upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Data Wrangling and Feature Engineering readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Data Wrangling and Feature Engineering threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0510 - Data Scientist - Data Wrangling and Feature Engineering competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-051
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-science
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 3 competency score for Data Wrangling and Feature Engineering. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0510
name: "Data Scientist - Data Wrangling and Feature Engineering competency threshold"
severity: critical
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.data_wrangling_and_feature_engineering",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Scientist requires Data Wrangling and Feature Engineering score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Wrangling and Feature Engineering upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist Data Wrangling and Feature Engineering readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the Data Wrangling and Feature Engineering threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0511 - Analytics Engineer - Data Wrangling and Feature Engineering competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-052
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** analytics
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 2 competency score for Data Wrangling and Feature Engineering. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0511
name: "Analytics Engineer - Data Wrangling and Feature Engineering competency threshold"
severity: warning
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.data_wrangling_and_feature_engineering",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Analytics Engineer requires Data Wrangling and Feature Engineering score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Wrangling and Feature Engineering upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer Data Wrangling and Feature Engineering readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the Data Wrangling and Feature Engineering threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0512 - Agent Engineer - Data Wrangling and Feature Engineering competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-053
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for Data Wrangling and Feature Engineering. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0512
name: "Agent Engineer - Data Wrangling and Feature Engineering competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.data_wrangling_and_feature_engineering",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires Data Wrangling and Feature Engineering score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Wrangling and Feature Engineering upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Data Wrangling and Feature Engineering readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Data Wrangling and Feature Engineering threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0513 - Decision Engineer - Data Wrangling and Feature Engineering competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-054
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** decision-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 2 competency score for Data Wrangling and Feature Engineering. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0513
name: "Decision Engineer - Data Wrangling and Feature Engineering competency threshold"
severity: warning
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.data_wrangling_and_feature_engineering",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Decision Engineer requires Data Wrangling and Feature Engineering score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Wrangling and Feature Engineering upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer Data Wrangling and Feature Engineering readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the Data Wrangling and Feature Engineering threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0514 - Knowledge Engineer - Knowledge Base Design and Retrieval competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-055
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** knowledge-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Knowledge Engineer role has at least a 3 competency score for Knowledge Base Design and Retrieval. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0514
name: "Knowledge Engineer - Knowledge Base Design and Retrieval competency threshold"
severity: critical
category: knowledge-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Knowledge Engineer"
    },
    {
      "fact": "employee.skills.knowledge_base_design_and_retrieval",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Knowledge Engineer requires Knowledge Base Design and Retrieval score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Knowledge Base Design and Retrieval upskilling for Knowledge Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Knowledge Engineer Knowledge Base Design and Retrieval readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Knowledge Engineer meets the Knowledge Base Design and Retrieval threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0515 - AI Architect - Knowledge Base Design and Retrieval competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-056
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** architecture
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 2 competency score for Knowledge Base Design and Retrieval. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0515
name: "AI Architect - Knowledge Base Design and Retrieval competency threshold"
severity: warning
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.knowledge_base_design_and_retrieval",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Architect requires Knowledge Base Design and Retrieval score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Knowledge Base Design and Retrieval upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Knowledge Base Design and Retrieval readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Knowledge Base Design and Retrieval threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0516 - AI Risk and Governance Specialist - Knowledge Base Design and Retrieval competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-057
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** governance
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 2 competency score for Knowledge Base Design and Retrieval. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0516
name: "AI Risk and Governance Specialist - Knowledge Base Design and Retrieval competency threshold"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.knowledge_base_design_and_retrieval",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Risk and Governance Specialist requires Knowledge Base Design and Retrieval score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Knowledge Base Design and Retrieval upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist Knowledge Base Design and Retrieval readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the Knowledge Base Design and Retrieval threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0517 - Prompt Engineer - Knowledge Base Design and Retrieval competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-058
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** prompt-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Prompt Engineer role has at least a 2 competency score for Knowledge Base Design and Retrieval. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0517
name: "Prompt Engineer - Knowledge Base Design and Retrieval competency threshold"
severity: warning
category: prompt-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Prompt Engineer"
    },
    {
      "fact": "employee.skills.knowledge_base_design_and_retrieval",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Prompt Engineer requires Knowledge Base Design and Retrieval score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Knowledge Base Design and Retrieval upskilling for Prompt Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Prompt Engineer Knowledge Base Design and Retrieval readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Prompt Engineer meets the Knowledge Base Design and Retrieval threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0518 - Agent Engineer - Knowledge Base Design and Retrieval competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-059
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for Knowledge Base Design and Retrieval. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0518
name: "Agent Engineer - Knowledge Base Design and Retrieval competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.knowledge_base_design_and_retrieval",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires Knowledge Base Design and Retrieval score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Knowledge Base Design and Retrieval upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Knowledge Base Design and Retrieval readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Knowledge Base Design and Retrieval threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0519 - Data Engineer - Data Pipeline Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-060
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Data Pipeline Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0519
name: "Data Engineer - Data Pipeline Tools competency threshold"
severity: critical
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.data_pipeline_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Data Pipeline Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Pipeline Tools upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Data Pipeline Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Data Pipeline Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0520 - Agent Engineer - Data Pipeline Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-061
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for Data Pipeline Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0520
name: "Agent Engineer - Data Pipeline Tools competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.data_pipeline_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires Data Pipeline Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Pipeline Tools upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Data Pipeline Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Data Pipeline Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0521 - Decision Engineer - Data Pipeline Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-062
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** decision-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 3 competency score for Data Pipeline Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0521
name: "Decision Engineer - Data Pipeline Tools competency threshold"
severity: critical
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.data_pipeline_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Decision Engineer requires Data Pipeline Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Pipeline Tools upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer Data Pipeline Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the Data Pipeline Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0522 - Analytics Engineer - Data Pipeline Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-063
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** analytics
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 2 competency score for Data Pipeline Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0522
name: "Analytics Engineer - Data Pipeline Tools competency threshold"
severity: warning
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.data_pipeline_tools",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Analytics Engineer requires Data Pipeline Tools score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Pipeline Tools upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer Data Pipeline Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the Data Pipeline Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0523 - AI Architect - Data Pipeline Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-064
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** architecture
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 2 competency score for Data Pipeline Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0523
name: "AI Architect - Data Pipeline Tools competency threshold"
severity: warning
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.data_pipeline_tools",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Architect requires Data Pipeline Tools score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Pipeline Tools upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Data Pipeline Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Data Pipeline Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0524 - ML Engineer - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-065
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 3 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0524
name: "ML Engineer - Deployment APIs and Docker competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "ML Engineer requires Deployment APIs and Docker score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0525 - Data Engineer - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-066
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0525
name: "Data Engineer - Deployment APIs and Docker competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Deployment APIs and Docker score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0526 - AI Architect - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-067
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0526
name: "AI Architect - Deployment APIs and Docker competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires Deployment APIs and Docker score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0527 - Agent Engineer - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-068
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0527
name: "Agent Engineer - Deployment APIs and Docker competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires Deployment APIs and Docker score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0528 - Decision Engineer - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-069
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** decision-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 3 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0528
name: "Decision Engineer - Deployment APIs and Docker competency threshold"
severity: critical
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Decision Engineer requires Deployment APIs and Docker score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0529 - Model Manager - Deployment APIs and Docker competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-070
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** model-management
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Model Manager role has at least a 2 competency score for Deployment APIs and Docker. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0529
name: "Model Manager - Deployment APIs and Docker competency threshold"
severity: warning
category: model-management
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Model Manager"
    },
    {
      "fact": "employee.skills.deployment_apis_and_docker",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Model Manager requires Deployment APIs and Docker score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Deployment APIs and Docker upskilling for Model Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "Model Manager Deployment APIs and Docker readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Model Manager meets the Deployment APIs and Docker threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0530 - ML Engineer - Cloud Platforms competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-071
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 3 competency score for Cloud Platforms. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0530
name: "ML Engineer - Cloud Platforms competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.cloud_platforms",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "ML Engineer requires Cloud Platforms score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Cloud Platforms upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer Cloud Platforms readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the Cloud Platforms threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0531 - Data Engineer - Cloud Platforms competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-072
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Cloud Platforms. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0531
name: "Data Engineer - Cloud Platforms competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.cloud_platforms",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Cloud Platforms score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Cloud Platforms upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Cloud Platforms readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Cloud Platforms threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0532 - AI Architect - Cloud Platforms competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-073
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for Cloud Platforms. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0532
name: "AI Architect - Cloud Platforms competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.cloud_platforms",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires Cloud Platforms score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Cloud Platforms upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Cloud Platforms readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Cloud Platforms threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0533 - Agent Engineer - Cloud Platforms competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-074
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for Cloud Platforms. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0533
name: "Agent Engineer - Cloud Platforms competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.cloud_platforms",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires Cloud Platforms score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Cloud Platforms upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Cloud Platforms readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Cloud Platforms threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0534 - Decision Engineer - Cloud Platforms competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-075
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** decision-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 3 competency score for Cloud Platforms. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0534
name: "Decision Engineer - Cloud Platforms competency threshold"
severity: critical
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.cloud_platforms",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Decision Engineer requires Cloud Platforms score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Cloud Platforms upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer Cloud Platforms readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the Cloud Platforms threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0535 - AI Architect - CI/CD and MLOps Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-076
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for CI/CD and MLOps Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0535
name: "AI Architect - CI/CD and MLOps Tools competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.ci_cd_and_mlops_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires CI/CD and MLOps Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "CI/CD and MLOps Tools upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect CI/CD and MLOps Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the CI/CD and MLOps Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0536 - Agent Engineer - CI/CD and MLOps Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-077
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for CI/CD and MLOps Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0536
name: "Agent Engineer - CI/CD and MLOps Tools competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.ci_cd_and_mlops_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires CI/CD and MLOps Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "CI/CD and MLOps Tools upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer CI/CD and MLOps Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the CI/CD and MLOps Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0537 - Data Engineer - CI/CD and MLOps Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-078
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for CI/CD and MLOps Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0537
name: "Data Engineer - CI/CD and MLOps Tools competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.ci_cd_and_mlops_tools",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires CI/CD and MLOps Tools score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "CI/CD and MLOps Tools upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer CI/CD and MLOps Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the CI/CD and MLOps Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0538 - ML Engineer - CI/CD and MLOps Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-079
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** deployment-infra
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 2 competency score for CI/CD and MLOps Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0538
name: "ML Engineer - CI/CD and MLOps Tools competency threshold"
severity: warning
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.ci_cd_and_mlops_tools",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "ML Engineer requires CI/CD and MLOps Tools score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "CI/CD and MLOps Tools upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer CI/CD and MLOps Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the CI/CD and MLOps Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0539 - Decision Engineer - CI/CD and MLOps Tools competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-080
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** decision-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 2 competency score for CI/CD and MLOps Tools. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0539
name: "Decision Engineer - CI/CD and MLOps Tools competency threshold"
severity: warning
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.ci_cd_and_mlops_tools",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Decision Engineer requires CI/CD and MLOps Tools score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "CI/CD and MLOps Tools upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer CI/CD and MLOps Tools readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the CI/CD and MLOps Tools threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0540 - AI Architect - System Design and Architecture competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-081
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for System Design and Architecture. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0540
name: "AI Architect - System Design and Architecture competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.system_design_and_architecture",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires System Design and Architecture score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "System Design and Architecture upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect System Design and Architecture readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the System Design and Architecture threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0541 - Agent Engineer - System Design and Architecture competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-082
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for System Design and Architecture. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0541
name: "Agent Engineer - System Design and Architecture competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.system_design_and_architecture",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires System Design and Architecture score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "System Design and Architecture upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer System Design and Architecture readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the System Design and Architecture threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0542 - Decision Engineer - System Design and Architecture competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-083
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** decision-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Decision Engineer role has at least a 3 competency score for System Design and Architecture. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0542
name: "Decision Engineer - System Design and Architecture competency threshold"
severity: critical
category: decision-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Decision Engineer"
    },
    {
      "fact": "employee.skills.system_design_and_architecture",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Decision Engineer requires System Design and Architecture score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "System Design and Architecture upskilling for Decision Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Decision Engineer System Design and Architecture readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Decision Engineer meets the System Design and Architecture threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0543 - Head of AI - System Design and Architecture competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-084
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** leadership
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Head of AI role has at least a 2 competency score for System Design and Architecture. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0543
name: "Head of AI - System Design and Architecture competency threshold"
severity: warning
category: leadership
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Head of AI"
    },
    {
      "fact": "employee.skills.system_design_and_architecture",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Head of AI requires System Design and Architecture score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "System Design and Architecture upskilling for Head of AI"
    },
    {
      "type": "require_certification_review",
      "certification": "Head of AI System Design and Architecture readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Head of AI meets the System Design and Architecture threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0544 - AI Product Manager - System Design and Architecture competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-085
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** product
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Product Manager role has at least a 2 competency score for System Design and Architecture. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0544
name: "AI Product Manager - System Design and Architecture competency threshold"
severity: warning
category: product
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Product Manager"
    },
    {
      "fact": "employee.skills.system_design_and_architecture",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Product Manager requires System Design and Architecture score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "System Design and Architecture upskilling for AI Product Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Product Manager System Design and Architecture readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Product Manager meets the System Design and Architecture threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0545 - AI Architect - Observability and Monitoring competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-086
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** architecture
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Architect role has at least a 3 competency score for Observability and Monitoring. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0545
name: "AI Architect - Observability and Monitoring competency threshold"
severity: critical
category: architecture
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Architect"
    },
    {
      "fact": "employee.skills.observability_and_monitoring",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Architect requires Observability and Monitoring score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Observability and Monitoring upskilling for AI Architect"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Architect Observability and Monitoring readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Architect meets the Observability and Monitoring threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0546 - Agent Engineer - Observability and Monitoring competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-087
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** agent-engineering
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 3 competency score for Observability and Monitoring. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0546
name: "Agent Engineer - Observability and Monitoring competency threshold"
severity: critical
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.observability_and_monitoring",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Agent Engineer requires Observability and Monitoring score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Observability and Monitoring upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Observability and Monitoring readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Observability and Monitoring threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0547 - Data Engineer - Observability and Monitoring competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-088
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** deployment-infra
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 3 competency score for Observability and Monitoring. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0547
name: "Data Engineer - Observability and Monitoring competency threshold"
severity: critical
category: deployment-infra
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.observability_and_monitoring",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Engineer requires Observability and Monitoring score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Observability and Monitoring upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Observability and Monitoring readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Observability and Monitoring threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0548 - AI Risk and Governance Specialist - Observability and Monitoring competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-089
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** governance
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Risk and Governance Specialist role has at least a 2 competency score for Observability and Monitoring. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0548
name: "AI Risk and Governance Specialist - Observability and Monitoring competency threshold"
severity: warning
category: governance
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Risk and Governance Specialist"
    },
    {
      "fact": "employee.skills.observability_and_monitoring",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Risk and Governance Specialist requires Observability and Monitoring score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Observability and Monitoring upskilling for AI Risk and Governance Specialist"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Risk and Governance Specialist Observability and Monitoring readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Risk and Governance Specialist meets the Observability and Monitoring threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0549 - Model Validator - Observability and Monitoring competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-090
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** model-validation
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Model Validator role has at least a 2 competency score for Observability and Monitoring. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0549
name: "Model Validator - Observability and Monitoring competency threshold"
severity: warning
category: model-validation
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Model Validator"
    },
    {
      "fact": "employee.skills.observability_and_monitoring",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Model Validator requires Observability and Monitoring score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Observability and Monitoring upskilling for Model Validator"
    },
    {
      "type": "require_certification_review",
      "certification": "Model Validator Observability and Monitoring readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Model Validator meets the Observability and Monitoring threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0550 - Head of AI - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-091
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** leadership
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Head of AI role has at least a 3 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0550
name: "Head of AI - Business Awareness and Communication competency threshold"
severity: critical
category: leadership
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Head of AI"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Head of AI requires Business Awareness and Communication score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for Head of AI"
    },
    {
      "type": "require_certification_review",
      "certification": "Head of AI Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Head of AI meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0551 - AI Product Manager - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-092
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** product
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the AI Product Manager role has at least a 3 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0551
name: "AI Product Manager - Business Awareness and Communication competency threshold"
severity: critical
category: product
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Product Manager"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "AI Product Manager requires Business Awareness and Communication score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for AI Product Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Product Manager Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Product Manager meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0552 - DA and AI Translator - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-093
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** translation
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the DA and AI Translator role has at least a 3 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0552
name: "DA and AI Translator - Business Awareness and Communication competency threshold"
severity: critical
category: translation
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "DA and AI Translator"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "DA and AI Translator requires Business Awareness and Communication score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for DA and AI Translator"
    },
    {
      "type": "require_certification_review",
      "certification": "DA and AI Translator Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "DA and AI Translator meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0553 - Model Manager - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-094
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** model-management
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Model Manager role has at least a 2 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0553
name: "Model Manager - Business Awareness and Communication competency threshold"
severity: warning
category: model-management
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Model Manager"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Model Manager requires Business Awareness and Communication score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for Model Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "Model Manager Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Model Manager meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0554 - ML Engineer - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-095
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** modeling-algorithms
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the ML Engineer role has at least a 2 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0554
name: "ML Engineer - Business Awareness and Communication competency threshold"
severity: warning
category: modeling-algorithms
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "ML Engineer"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "ML Engineer requires Business Awareness and Communication score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for ML Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "ML Engineer Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "ML Engineer meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0555 - Data Engineer - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-096
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** data-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Data Engineer role has at least a 2 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0555
name: "Data Engineer - Business Awareness and Communication competency threshold"
severity: warning
category: data-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Engineer"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Data Engineer requires Business Awareness and Communication score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for Data Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Engineer Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Engineer meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0556 - Agent Engineer - Business Awareness and Communication competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-097
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-engineering
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the Agent Engineer role has at least a 2 competency score for Business Awareness and Communication. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0556
name: "Agent Engineer - Business Awareness and Communication competency threshold"
severity: warning
category: agent-engineering
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Agent Engineer"
    },
    {
      "fact": "employee.skills.business_awareness_and_communication",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "Agent Engineer requires Business Awareness and Communication score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Business Awareness and Communication upskilling for Agent Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Agent Engineer Business Awareness and Communication readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Agent Engineer meets the Business Awareness and Communication threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0557 - Analytics Engineer - Data Visualization and BI competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-098
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** analytics
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Analytics Engineer role has at least a 3 competency score for Data Visualization and BI. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0557
name: "Analytics Engineer - Data Visualization and BI competency threshold"
severity: critical
category: analytics
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Analytics Engineer"
    },
    {
      "fact": "employee.skills.data_visualization_and_bi",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Analytics Engineer requires Data Visualization and BI score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Visualization and BI upskilling for Analytics Engineer"
    },
    {
      "type": "require_certification_review",
      "certification": "Analytics Engineer Data Visualization and BI readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Analytics Engineer meets the Data Visualization and BI threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0558 - Data Scientist - Data Visualization and BI competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-099
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** critical
- **Category:** data-science
- **Priority:** 95
- **Description:** Validates that an employee or candidate assigned to the Data Scientist role has at least a 3 competency score for Data Visualization and BI. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0558
name: "Data Scientist - Data Visualization and BI competency threshold"
severity: critical
category: data-science
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "Data Scientist"
    },
    {
      "fact": "employee.skills.data_visualization_and_bi",
      "operator": "less_than",
      "value": 3
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "critical",
      "message": "Data Scientist requires Data Visualization and BI score >= 3."
    },
    {
      "type": "assign_training",
      "training_path": "Data Visualization and BI upskilling for Data Scientist"
    },
    {
      "type": "require_certification_review",
      "certification": "Data Scientist Data Visualization and BI readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "Data Scientist meets the Data Visualization and BI threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```

### URF-0559 - AI Product Manager - Data Visualization and BI competency threshold

- **Source:** AI Roles Skills Matrix 2026 / WRK-100
- **Type:** workforce-skill
- **Provider:** universal
- **Severity:** warning
- **Category:** product
- **Priority:** 90
- **Description:** Validates that an employee or candidate assigned to the AI Product Manager role has at least a 2 competency score for Data Visualization and BI. A score of 3 is critical, 2 is important, 1 is nice-to-have, and 0 is low priority.

```yaml
rule_id: URF-0559
name: "AI Product Manager - Data Visualization and BI competency threshold"
severity: warning
category: product
conditions:
{
  "all": [
    {
      "fact": "employee.role",
      "operator": "equals",
      "value": "AI Product Manager"
    },
    {
      "fact": "employee.skills.data_visualization_and_bi",
      "operator": "less_than",
      "value": 2
    }
  ]
}
actions:
{
  "then": [
    {
      "type": "emit_finding",
      "severity": "warning",
      "message": "AI Product Manager requires Data Visualization and BI score >= 2."
    },
    {
      "type": "assign_training",
      "training_path": "Data Visualization and BI upskilling for AI Product Manager"
    },
    {
      "type": "require_certification_review",
      "certification": "AI Product Manager Data Visualization and BI readiness"
    },
    {
      "type": "restrict_assignment",
      "scope": "production_or_high_risk_projects"
    },
    {
      "type": "notify_owner",
      "target": "manager_and_ai_governance_team"
    }
  ],
  "else": [
    {
      "type": "certify_competency",
      "message": "AI Product Manager meets the Data Visualization and BI threshold."
    },
    {
      "type": "approve_project_assignment",
      "scope": "role_appropriate_projects"
    },
    {
      "type": "continue",
      "message": "Continue monitoring skills and recertification cadence."
    }
  ]
}
```
