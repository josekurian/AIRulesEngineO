# AI Agent Automation RuleEngine Catalog

This catalog converts the uploaded Token Usage Rules Catalog and Agent Rules Catalog into executable RuleEngine-style IF/THEN/ELSE policies for dynamic, real-time AI agent automation governance.

## Localhost access note
ChatGPT cannot directly browse `http://localhost:8000` on your local machine. This file was generated from the two uploaded catalog exports: 144 token rules and 215 agent rules, for a total of 359 RuleEngine-style rules.

## RuleEngine schema

```json
{
  "id": "string",
  "source_rule_id": "string",
  "name": "string",
  "rule_type": "token|agent",
  "provider": "string",
  "enabled": true,
  "priority": "integer",
  "severity": "critical|warning|optimization|info",
  "category": "string",
  "description": "string",
  "when": {
    "all": [
      {
        "fact": "string",
        "operator": "equals|greater_than|is_false_or_missing|matches_risk_pattern",
        "value": "any"
      }
    ]
  },
  "then": [
    {
      "type": "emit_finding|recommend_remediation|tag_run",
      "...": "..."
    }
  ],
  "else": [
    {
      "type": "continue",
      "message": "string"
    }
  ],
  "tags": [
    "string"
  ]
}
```

## Token Usage Rules (144 rules)

### RE-TOKEN-001-TOK-U-001-google - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `google`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `google`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-001-TOK-U-001-google",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-002-TOK-U-002-google - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `google`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `google`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-002-TOK-U-002-google",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-003-TOK-U-003-google - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `google`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-003-TOK-U-003-google",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-004-TOK-U-004-google - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `google`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-004-TOK-U-004-google",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-005-TOK-U-005-google - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `google`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `google`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-005-TOK-U-005-google",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-006-TOK-U-006-google - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `google`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-006-TOK-U-006-google",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-007-TOK-U-007-google - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `google`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-007-TOK-U-007-google",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-008-TOK-U-008-google - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `google`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `google`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-008-TOK-U-008-google",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-009-TOK-U-009-google - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `google`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `google`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-009-TOK-U-009-google",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-010-TOK-U-010-google - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `google`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `google`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-010-TOK-U-010-google",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-011-GGL-001-google - Long-context surcharge threshold breached (Google)

- Source Rule ID: `GGL-001`
- Provider: `google`
- Severity: `critical`
- Category: `context-management`
- Description: Input exceeds 200,000 tokens on Google. Gemini Pro above 200K: $2->$4/MTok input, $12->$24/MTok output.

**IF** `input_tokens` `greater_than` `200000` for provider `google`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-011-GGL-001-google",
  "source_rule_id": "GGL-001",
  "name": "Long-context surcharge threshold breached (Google)",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Input exceeds 200,000 tokens on Google. Gemini Pro above 200K: $2->$4/MTok input, $12->$24/MTok output.",
  "when": {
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
  },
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
  ],
  "tags": [
    "long-context",
    "cost",
    "google"
  ]
}
```

### RE-TOKEN-012-GGL-002-google - Prompt caching not enabled (Google Gemini)

- Source Rule ID: `GGL-002`
- Provider: `google`
- Severity: `critical`
- Category: `caching`
- Description: Caching available on Google Gemini but not active.

**IF** `prompt_caching_enabled` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-012-GGL-002-google",
  "source_rule_id": "GGL-002",
  "name": "Prompt caching not enabled (Google Gemini)",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Caching available on Google Gemini but not active.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "google gemini"
  ]
}
```

### RE-TOKEN-013-GGL-003-google - Context cache minimum 32K not met

- Source Rule ID: `GGL-003`
- Provider: `google`
- Severity: `info`
- Category: `caching`
- Description: Google context caching requires ≥32K tokens; current prefix is smaller.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-013-GGL-003-google",
  "source_rule_id": "GGL-003",
  "name": "Context cache minimum 32K not met",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "caching",
  "description": "Google context caching requires \u226532K tokens; current prefix is smaller.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "google",
    "threshold"
  ]
}
```

### RE-TOKEN-014-GGL-004-google - Gemini Pro for tasks suited to Flash

- Source Rule ID: `GGL-004`
- Provider: `google`
- Severity: `warning`
- Category: `model-selection`
- Description: Pro-tier model used where Flash achieves comparable quality at 15–20x lower cost.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-014-GGL-004-google",
  "source_rule_id": "GGL-004",
  "name": "Gemini Pro for tasks suited to Flash",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Pro-tier model used where Flash achieves comparable quality at 15\u201320x lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "google"
  ]
}
```

### RE-TOKEN-015-GGL-005-google - Two-pass strategy for long summarization

- Source Rule ID: `GGL-005`
- Provider: `google`
- Severity: `optimization`
- Category: `context-management`
- Description: Long docs sent directly to Pro; Flash pre-summarization avoids 200K cliff.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-015-GGL-005-google",
  "source_rule_id": "GGL-005",
  "name": "Two-pass strategy for long summarization",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "context-management",
  "description": "Long docs sent directly to Pro; Flash pre-summarization avoids 200K cliff.",
  "when": {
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
  },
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
  ],
  "tags": [
    "context-management",
    "two-pass",
    "google"
  ]
}
```

### RE-TOKEN-016-GGL-006-google - Gemini thinking mode on for simple task

- Source Rule ID: `GGL-006`
- Provider: `google`
- Severity: `warning`
- Category: `model-config`
- Description: Thinking tokens billed at output rates; no benefit for classification/extraction.

**IF** `reasoning_mode_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-016-GGL-006-google",
  "source_rule_id": "GGL-006",
  "name": "Gemini thinking mode on for simple task",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Thinking tokens billed at output rates; no benefit for classification/extraction.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "google"
  ]
}
```

### RE-TOKEN-017-GGL-007-google - Free tier available for low-volume use

- Source Rule ID: `GGL-007`
- Provider: `google`
- Severity: `info`
- Category: `cost-awareness`
- Description: Daily requests <500 but budget is set; AI Studio free tier may cover this.

**IF** `monthly_budget_configured` `matches_risk_pattern` `True` for provider `google`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-017-GGL-007-google",
  "source_rule_id": "GGL-007",
  "name": "Free tier available for low-volume use",
  "rule_type": "token",
  "provider": "google",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "cost-awareness",
  "description": "Daily requests <500 but budget is set; AI Studio free tier may cover this.",
  "when": {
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
  },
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
  ],
  "tags": [
    "free-tier",
    "google"
  ]
}
```

### RE-TOKEN-018-TOK-U-001-microsoft - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `microsoft`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-018-TOK-U-001-microsoft",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-019-TOK-U-002-microsoft - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `microsoft`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-019-TOK-U-002-microsoft",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-020-TOK-U-003-microsoft - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `microsoft`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-020-TOK-U-003-microsoft",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-021-TOK-U-004-microsoft - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `microsoft`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-021-TOK-U-004-microsoft",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-022-TOK-U-005-microsoft - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `microsoft`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `microsoft`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-022-TOK-U-005-microsoft",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-023-TOK-U-006-microsoft - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `microsoft`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-023-TOK-U-006-microsoft",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-024-TOK-U-007-microsoft - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `microsoft`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-024-TOK-U-007-microsoft",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-025-TOK-U-008-microsoft - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `microsoft`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `microsoft`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-025-TOK-U-008-microsoft",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-026-TOK-U-009-microsoft - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-026-TOK-U-009-microsoft",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-027-TOK-U-010-microsoft - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `microsoft`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `microsoft`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-027-TOK-U-010-microsoft",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-028-MSFT-001-microsoft - High traffic — PTUs not evaluated

- Source Rule ID: `MSFT-001`
- Provider: `microsoft`
- Severity: `warning`
- Category: `deployment`
- Description: 10K+ daily requests but Provisioned Throughput Units not in use.

**IF** `provisioned_capacity_evaluated` `exceeds_policy_threshold` `True` for provider `microsoft`, **THEN** `evaluate_provisioned_throughput_or_reserved_capacity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-028-MSFT-001-microsoft",
  "source_rule_id": "MSFT-001",
  "name": "High traffic \u2014 PTUs not evaluated",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "deployment",
  "description": "10K+ daily requests but Provisioned Throughput Units not in use.",
  "when": {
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
  },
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
  ],
  "tags": [
    "ptu",
    "deployment",
    "microsoft"
  ]
}
```

### RE-TOKEN-029-MSFT-002-microsoft - Azure infra overhead not budgeted

- Source Rule ID: `MSFT-002`
- Provider: `microsoft`
- Severity: `info`
- Category: `cost-awareness`
- Description: Azure bills run 15–40% higher than per-token rates due to support/networking.

**IF** `monthly_budget_configured` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-029-MSFT-002-microsoft",
  "source_rule_id": "MSFT-002",
  "name": "Azure infra overhead not budgeted",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "cost-awareness",
  "description": "Azure bills run 15\u201340% higher than per-token rates due to support/networking.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost-awareness",
    "microsoft"
  ]
}
```

### RE-TOKEN-030-MSFT-003-microsoft - GPT-4o for tasks suited to GPT-5-nano

- Source Rule ID: `MSFT-003`
- Provider: `microsoft`
- Severity: `warning`
- Category: `model-selection`
- Description: GPT-4o ($2.50/$10) used for tasks GPT-5-nano ($0.05/$0.40) handles well.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-030-MSFT-003-microsoft",
  "source_rule_id": "MSFT-003",
  "name": "GPT-4o for tasks suited to GPT-5-nano",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "GPT-4o ($2.50/$10) used for tasks GPT-5-nano ($0.05/$0.40) handles well.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "microsoft"
  ]
}
```

### RE-TOKEN-031-MSFT-004-microsoft - High error rate — rate limit handling missing

- Source Rule ID: `MSFT-004`
- Provider: `microsoft`
- Severity: `warning`
- Category: `reliability`
- Description: Error rate >5% suggests rate-limit errors with inadequate retry logic.

**IF** `retry_rate` `greater_than` `5.0` for provider `microsoft`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-031-MSFT-004-microsoft",
  "source_rule_id": "MSFT-004",
  "name": "High error rate \u2014 rate limit handling missing",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Error rate >5% suggests rate-limit errors with inadequate retry logic.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "rate-limit",
    "microsoft"
  ]
}
```

### RE-TOKEN-032-MSFT-005-microsoft - Private endpoint egress costs not tracked

- Source Rule ID: `MSFT-005`
- Provider: `microsoft`
- Severity: `info`
- Category: `cost-awareness`
- Description: High-volume app with private endpoints - egress fees not in per-token pricing.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-032-MSFT-005-microsoft",
  "source_rule_id": "MSFT-005",
  "name": "Private endpoint egress costs not tracked",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "cost-awareness",
  "description": "High-volume app with private endpoints - egress fees not in per-token pricing.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost-awareness",
    "networking",
    "microsoft"
  ]
}
```

### RE-TOKEN-033-MSFT-006-microsoft - Prompt caching not enabled (Azure OpenAI)

- Source Rule ID: `MSFT-006`
- Provider: `microsoft`
- Severity: `critical`
- Category: `caching`
- Description: Caching available on Azure OpenAI but not active.

**IF** `prompt_caching_enabled` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-033-MSFT-006-microsoft",
  "source_rule_id": "MSFT-006",
  "name": "Prompt caching not enabled (Azure OpenAI)",
  "rule_type": "token",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Caching available on Azure OpenAI but not active.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "azure openai"
  ]
}
```

### RE-TOKEN-034-TOK-U-001-openai - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `openai`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `openai`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-034-TOK-U-001-openai",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-035-TOK-U-002-openai - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `openai`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-035-TOK-U-002-openai",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-036-TOK-U-003-openai - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `openai`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-036-TOK-U-003-openai",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-037-TOK-U-004-openai - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `openai`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-037-TOK-U-004-openai",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-038-TOK-U-005-openai - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `openai`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `openai`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-038-TOK-U-005-openai",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-039-TOK-U-006-openai - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `openai`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-039-TOK-U-006-openai",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-040-TOK-U-007-openai - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `openai`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-040-TOK-U-007-openai",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-041-TOK-U-008-openai - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `openai`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `openai`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-041-TOK-U-008-openai",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-042-TOK-U-009-openai - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `openai`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `openai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-042-TOK-U-009-openai",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-043-TOK-U-010-openai - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `openai`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `openai`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-043-TOK-U-010-openai",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-044-OAI-001-openai - Long-context surcharge threshold breached (OpenAI)

- Source Rule ID: `OAI-001`
- Provider: `openai`
- Severity: `critical`
- Category: `context-management`
- Description: Input exceeds 272,000 tokens on OpenAI. GPT-5.4 above 272K: $5.00/MTok instead of $2.50 - 2x surcharge.

**IF** `input_tokens` `greater_than` `272000` for provider `openai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-044-OAI-001-openai",
  "source_rule_id": "OAI-001",
  "name": "Long-context surcharge threshold breached (OpenAI)",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Input exceeds 272,000 tokens on OpenAI. GPT-5.4 above 272K: $5.00/MTok instead of $2.50 - 2x surcharge.",
  "when": {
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
  },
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
  ],
  "tags": [
    "long-context",
    "cost",
    "openai"
  ]
}
```

### RE-TOKEN-045-OAI-002-openai - Prompt below 1,024 tokens — no auto-caching

- Source Rule ID: `OAI-002`
- Provider: `openai`
- Severity: `optimization`
- Category: `caching`
- Description: OpenAI auto-caches ≥1,024 token prompts; current prompts are shorter.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-045-OAI-002-openai",
  "source_rule_id": "OAI-002",
  "name": "Prompt below 1,024 tokens \u2014 no auto-caching",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "caching",
  "description": "OpenAI auto-caches \u22651,024 token prompts; current prompts are shorter.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "openai"
  ]
}
```

### RE-TOKEN-046-OAI-003-openai - Output token ratio unusually high

- Source Rule ID: `OAI-003`
- Provider: `openai`
- Severity: `warning`
- Category: `output-control`
- Description: Output >80% of input tokens. GPT output costs 6–12x more than input.

**IF** `cost_optimization_needed` `greater_than` `80.0` for provider `openai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-046-OAI-003-openai",
  "source_rule_id": "OAI-003",
  "name": "Output token ratio unusually high",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "Output >80% of input tokens. GPT output costs 6\u201312x more than input.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "openai"
  ]
}
```

### RE-TOKEN-047-OAI-004-openai - GPT-5.5/Pro used for simple tasks

- Source Rule ID: `OAI-004`
- Provider: `openai`
- Severity: `warning`
- Category: `model-selection`
- Description: GPT-5.5 ($5/$30) or Pro ($15/$120) used where GPT-5 Mini suffices.

**IF** `model_selection` `mismatched_for_task_complexity` `True` for provider `openai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-047-OAI-004-openai",
  "source_rule_id": "OAI-004",
  "name": "GPT-5.5/Pro used for simple tasks",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "GPT-5.5 ($5/$30) or Pro ($15/$120) used where GPT-5 Mini suffices.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "openai"
  ]
}
```

### RE-TOKEN-048-OAI-005-openai - Flex processing tier not used for batch workloads

- Source Rule ID: `OAI-005`
- Provider: `openai`
- Severity: `optimization`
- Category: `batch-processing`
- Description: Flex combines batch rates + prompt caching for maximum savings.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-048-OAI-005-openai",
  "source_rule_id": "OAI-005",
  "name": "Flex processing tier not used for batch workloads",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "batch-processing",
  "description": "Flex combines batch rates + prompt caching for maximum savings.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "flex",
    "openai"
  ]
}
```

### RE-TOKEN-049-OAI-006-openai - Fine-tuning not evaluated for high-volume repetitive task

- Source Rule ID: `OAI-006`
- Provider: `openai`
- Severity: `optimization`
- Category: `model-selection`
- Description: High volume + fine-tuning available, but no fine-tuned model in use.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-049-OAI-006-openai",
  "source_rule_id": "OAI-006",
  "name": "Fine-tuning not evaluated for high-volume repetitive task",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-selection",
  "description": "High volume + fine-tuning available, but no fine-tuned model in use.",
  "when": {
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
  },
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
  ],
  "tags": [
    "fine-tuning",
    "openai"
  ]
}
```

### RE-TOKEN-050-OAI-007-openai - o-series reasoning model for non-reasoning task

- Source Rule ID: `OAI-007`
- Provider: `openai`
- Severity: `warning`
- Category: `model-config`
- Description: o1/o3/o4 model used for task that doesn't need chain-of-thought reasoning.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `openai`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-050-OAI-007-openai",
  "source_rule_id": "OAI-007",
  "name": "o-series reasoning model for non-reasoning task",
  "rule_type": "token",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "o1/o3/o4 model used for task that doesn't need chain-of-thought reasoning.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reasoning",
    "o-series",
    "openai"
  ]
}
```

### RE-TOKEN-051-TOK-U-001-cohere - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `cohere`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `cohere`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-051-TOK-U-001-cohere",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-052-TOK-U-002-cohere - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `cohere`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-052-TOK-U-002-cohere",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-053-TOK-U-003-cohere - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `cohere`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-053-TOK-U-003-cohere",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-054-TOK-U-004-cohere - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `cohere`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-054-TOK-U-004-cohere",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-055-TOK-U-005-cohere - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `cohere`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `cohere`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-055-TOK-U-005-cohere",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-056-TOK-U-006-cohere - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `cohere`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-056-TOK-U-006-cohere",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-057-TOK-U-007-cohere - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `cohere`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-057-TOK-U-007-cohere",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-058-TOK-U-008-cohere - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `cohere`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `cohere`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-058-TOK-U-008-cohere",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-059-TOK-U-009-cohere - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `cohere`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `cohere`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-059-TOK-U-009-cohere",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-060-TOK-U-010-cohere - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `cohere`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `cohere`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-060-TOK-U-010-cohere",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-061-COH-001-cohere - Rerank API not used in RAG pipeline

- Source Rule ID: `COH-001`
- Provider: `cohere`
- Severity: `warning`
- Category: `rag`
- Description: RAG active but Rerank not applied - too many documents sent to generation model.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-061-COH-001-cohere",
  "source_rule_id": "COH-001",
  "name": "Rerank API not used in RAG pipeline",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "rag",
  "description": "RAG active but Rerank not applied - too many documents sent to generation model.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "rerank",
    "cohere"
  ]
}
```

### RE-TOKEN-062-COH-002-cohere - Command R+ for standard RAG — Command R may suffice

- Source Rule ID: `COH-002`
- Provider: `cohere`
- Severity: `optimization`
- Category: `model-selection`
- Description: Command R+ in use; Command R is optimized for RAG at lower cost.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-062-COH-002-cohere",
  "source_rule_id": "COH-002",
  "name": "Command R+ for standard RAG \u2014 Command R may suffice",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-selection",
  "description": "Command R+ in use; Command R is optimized for RAG at lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "cohere"
  ]
}
```

### RE-TOKEN-063-COH-003-cohere - Manual doc injection instead of Cohere Connectors

- Source Rule ID: `COH-003`
- Provider: `cohere`
- Severity: `optimization`
- Category: `rag`
- Description: Documents manually pasted into context; native connector API is more efficient.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-063-COH-003-cohere",
  "source_rule_id": "COH-003",
  "name": "Manual doc injection instead of Cohere Connectors",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "rag",
  "description": "Documents manually pasted into context; native connector API is more efficient.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "connectors",
    "cohere"
  ]
}
```

### RE-TOKEN-064-COH-004-cohere - Embeddings regenerated on every request

- Source Rule ID: `COH-004`
- Provider: `cohere`
- Severity: `warning`
- Category: `embedding`
- Description: Cohere Embed called repeatedly for same static documents - should be pre-computed.

**IF** `embedding_cache_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-064-COH-004-cohere",
  "source_rule_id": "COH-004",
  "name": "Embeddings regenerated on every request",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "embedding",
  "description": "Cohere Embed called repeatedly for same static documents - should be pre-computed.",
  "when": {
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
  },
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
  ],
  "tags": [
    "embedding",
    "caching",
    "cohere"
  ]
}
```

### RE-TOKEN-065-COH-005-cohere - Embeddings generated one document at a time

- Source Rule ID: `COH-005`
- Provider: `cohere`
- Severity: `warning`
- Category: `batch-processing`
- Description: Cohere Embed called per-document; batch embedding is far more efficient.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-065-COH-005-cohere",
  "source_rule_id": "COH-005",
  "name": "Embeddings generated one document at a time",
  "rule_type": "token",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Cohere Embed called per-document; batch embedding is far more efficient.",
  "when": {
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
  },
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
  ],
  "tags": [
    "embedding",
    "batch",
    "cohere"
  ]
}
```

### RE-TOKEN-066-TOK-U-001-xai - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `xai`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `xai`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-066-TOK-U-001-xai",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-067-TOK-U-002-xai - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `xai`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-067-TOK-U-002-xai",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-068-TOK-U-003-xai - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `xai`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `xai`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-068-TOK-U-003-xai",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-069-TOK-U-004-xai - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `xai`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-069-TOK-U-004-xai",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-070-TOK-U-005-xai - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `xai`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `xai`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-070-TOK-U-005-xai",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-071-TOK-U-006-xai - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `xai`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-071-TOK-U-006-xai",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-072-TOK-U-007-xai - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `xai`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `xai`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-072-TOK-U-007-xai",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-073-TOK-U-008-xai - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `xai`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `xai`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-073-TOK-U-008-xai",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-074-TOK-U-009-xai - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `xai`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `xai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-074-TOK-U-009-xai",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-075-TOK-U-010-xai - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `xai`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `xai`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-075-TOK-U-010-xai",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-076-XAI-001-xai - Live web search enabled — adding token overhead

- Source Rule ID: `XAI-001`
- Provider: `xai`
- Severity: `warning`
- Category: `model-config`
- Description: Each search result injects tokens; wasteful for static knowledge tasks.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `xai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-076-XAI-001-xai",
  "source_rule_id": "XAI-001",
  "name": "Live web search enabled \u2014 adding token overhead",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Each search result injects tokens; wasteful for static knowledge tasks.",
  "when": {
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
  },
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
  ],
  "tags": [
    "search",
    "xai"
  ]
}
```

### RE-TOKEN-077-XAI-002-xai - Grok-3 for tasks suited to Grok-3-mini

- Source Rule ID: `XAI-002`
- Provider: `xai`
- Severity: `warning`
- Category: `model-selection`
- Description: Full Grok-3 used where Grok-3-mini provides comparable quality at lower cost.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-077-XAI-002-xai",
  "source_rule_id": "XAI-002",
  "name": "Grok-3 for tasks suited to Grok-3-mini",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Full Grok-3 used where Grok-3-mini provides comparable quality at lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "xai"
  ]
}
```

### RE-TOKEN-078-XAI-003-xai - Grok-3-mini reasoning mode for simple tasks

- Source Rule ID: `XAI-003`
- Provider: `xai`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning mode active; thinking tokens billed at output rates for simple tasks.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `xai`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-078-XAI-003-xai",
  "source_rule_id": "XAI-003",
  "name": "Grok-3-mini reasoning mode for simple tasks",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning mode active; thinking tokens billed at output rates for simple tasks.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reasoning",
    "xai"
  ]
}
```

### RE-TOKEN-079-XAI-004-xai - Not using OpenAI SDK compatibility layer

- Source Rule ID: `XAI-004`
- Provider: `xai`
- Severity: `info`
- Category: `implementation`
- Description: xAI API is fully OpenAI-compatible; raw HTTP client misses SDK optimizations.

**IF** `implementation_condition` `matches_risk_pattern` `True` for provider `xai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-079-XAI-004-xai",
  "source_rule_id": "XAI-004",
  "name": "Not using OpenAI SDK compatibility layer",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "implementation",
  "description": "xAI API is fully OpenAI-compatible; raw HTTP client misses SDK optimizations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "sdk",
    "xai"
  ]
}
```

### RE-TOKEN-080-XAI-005-xai - Context window utilization above 80%

- Source Rule ID: `XAI-005`
- Provider: `xai`
- Severity: `warning`
- Category: `context-management`
- Description: Input consuming >80% of Grok context window; risks truncation.

**IF** `input_tokens` `greater_than` `80.0` for provider `xai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-080-XAI-005-xai",
  "source_rule_id": "XAI-005",
  "name": "Context window utilization above 80%",
  "rule_type": "token",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Input consuming >80% of Grok context window; risks truncation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "context-limit",
    "xai"
  ]
}
```

### RE-TOKEN-081-TOK-U-001-anthropic - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `anthropic`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-081-TOK-U-001-anthropic",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-082-TOK-U-002-anthropic - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `anthropic`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-082-TOK-U-002-anthropic",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-083-TOK-U-003-anthropic - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `anthropic`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-083-TOK-U-003-anthropic",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-084-TOK-U-004-anthropic - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `anthropic`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-084-TOK-U-004-anthropic",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-085-TOK-U-005-anthropic - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `anthropic`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `anthropic`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-085-TOK-U-005-anthropic",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-086-TOK-U-006-anthropic - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `anthropic`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-086-TOK-U-006-anthropic",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-087-TOK-U-007-anthropic - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `anthropic`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-087-TOK-U-007-anthropic",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-088-TOK-U-008-anthropic - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `anthropic`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `anthropic`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-088-TOK-U-008-anthropic",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-089-TOK-U-009-anthropic - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-089-TOK-U-009-anthropic",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-090-TOK-U-010-anthropic - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `anthropic`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `anthropic`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-090-TOK-U-010-anthropic",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-091-ANTH-001-anthropic - Prompt caching not enabled (Anthropic)

- Source Rule ID: `ANTH-001`
- Provider: `anthropic`
- Severity: `critical`
- Category: `caching`
- Description: Caching available on Anthropic but not active.

**IF** `prompt_caching_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-091-ANTH-001-anthropic",
  "source_rule_id": "ANTH-001",
  "name": "Prompt caching not enabled (Anthropic)",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Caching available on Anthropic but not active.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "anthropic"
  ]
}
```

### RE-TOKEN-092-ANTH-002-anthropic - Cache hit rate below 60%

- Source Rule ID: `ANTH-002`
- Provider: `anthropic`
- Severity: `warning`
- Category: `caching`
- Description: Caching enabled but <60% hit rate - stable prefix changes too frequently.

**IF** `prompt_caching_enabled` `less_than` `60.0` for provider `anthropic`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-092-ANTH-002-anthropic",
  "source_rule_id": "ANTH-002",
  "name": "Cache hit rate below 60%",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "caching",
  "description": "Caching enabled but <60% hit rate - stable prefix changes too frequently.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "anthropic"
  ]
}
```

### RE-TOKEN-093-ANTH-003-anthropic - MessageBatches API not used

- Source Rule ID: `ANTH-003`
- Provider: `anthropic`
- Severity: `warning`
- Category: `batch-processing`
- Description: 50% batch discount available but not in use for async workloads.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-093-ANTH-003-anthropic",
  "source_rule_id": "ANTH-003",
  "name": "MessageBatches API not used",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "50% batch discount available but not in use for async workloads.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "anthropic"
  ]
}
```

### RE-TOKEN-094-ANTH-004-anthropic - Extended thinking — verify task warrants it

- Source Rule ID: `ANTH-004`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `model-config`
- Description: Extended thinking active; reasoning tokens billed at full output rates.

**IF** `reasoning_mode_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-094-ANTH-004-anthropic",
  "source_rule_id": "ANTH-004",
  "name": "Extended thinking \u2014 verify task warrants it",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-config",
  "description": "Extended thinking active; reasoning tokens billed at full output rates.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "anthropic"
  ]
}
```

### RE-TOKEN-095-ANTH-005-anthropic - Opus used for tasks suited to Haiku

- Source Rule ID: `ANTH-005`
- Provider: `anthropic`
- Severity: `warning`
- Category: `model-selection`
- Description: Opus ($5/$25) used for classification/extraction where Haiku ($1/$5) suffices.

**IF** `model_selection` `mismatched_for_task_complexity` `True` for provider `anthropic`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-095-ANTH-005-anthropic",
  "source_rule_id": "ANTH-005",
  "name": "Opus used for tasks suited to Haiku",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Opus ($5/$25) used for classification/extraction where Haiku ($1/$5) suffices.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "anthropic"
  ]
}
```

### RE-TOKEN-096-ANTH-006-anthropic - Opus 4.7 new tokenizer inflates token counts

- Source Rule ID: `ANTH-006`
- Provider: `anthropic`
- Severity: `info`
- Category: `model-config`
- Description: Opus 4.7 tokenizer generates up to 35% more tokens for same input.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-096-ANTH-006-anthropic",
  "source_rule_id": "ANTH-006",
  "name": "Opus 4.7 new tokenizer inflates token counts",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "model-config",
  "description": "Opus 4.7 tokenizer generates up to 35% more tokens for same input.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tokenizer",
    "anthropic"
  ]
}
```

### RE-TOKEN-097-ANTH-007-anthropic - Haiku context limit approaching

- Source Rule ID: `ANTH-007`
- Provider: `anthropic`
- Severity: `warning`
- Category: `context-management`
- Description: Input >160K approaching Haiku's 200K limit; requests may be truncated.

**IF** `input_tokens` `greater_than` `160.0` for provider `anthropic`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-097-ANTH-007-anthropic",
  "source_rule_id": "ANTH-007",
  "name": "Haiku context limit approaching",
  "rule_type": "token",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Input >160K approaching Haiku's 200K limit; requests may be truncated.",
  "when": {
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
  },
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
  ],
  "tags": [
    "context-limit",
    "anthropic"
  ]
}
```

### RE-TOKEN-098-TOK-U-001-meta - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `meta`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `meta`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-098-TOK-U-001-meta",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-099-TOK-U-002-meta - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `meta`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-099-TOK-U-002-meta",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-100-TOK-U-003-meta - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `meta`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `meta`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-100-TOK-U-003-meta",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-101-TOK-U-004-meta - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `meta`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-101-TOK-U-004-meta",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-102-TOK-U-005-meta - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `meta`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `meta`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-102-TOK-U-005-meta",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-103-TOK-U-006-meta - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `meta`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-103-TOK-U-006-meta",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-104-TOK-U-007-meta - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `meta`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `meta`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-104-TOK-U-007-meta",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-105-TOK-U-008-meta - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `meta`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `meta`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-105-TOK-U-008-meta",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-106-TOK-U-009-meta - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `meta`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `meta`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-106-TOK-U-009-meta",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-107-TOK-U-010-meta - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `meta`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `meta`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-107-TOK-U-010-meta",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-108-META-001-meta - 70B+ model for tasks suited to 8B

- Source Rule ID: `META-001`
- Provider: `meta`
- Severity: `warning`
- Category: `model-selection`
- Description: Large Llama (70B/405B) used for tasks 8B handles at 60–80% lower cost.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-108-META-001-meta",
  "source_rule_id": "META-001",
  "name": "70B+ model for tasks suited to 8B",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Large Llama (70B/405B) used for tasks 8B handles at 60\u201380% lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "meta"
  ]
}
```

### RE-TOKEN-109-META-002-meta - Full-precision model — quantization not applied

- Source Rule ID: `META-002`
- Provider: `meta`
- Severity: `warning`
- Category: `infrastructure`
- Description: FP16/BF16 in use; 4-bit quantization reduces GPU memory 75% with minimal quality loss.

**IF** `memory_enabled` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-109-META-002-meta",
  "source_rule_id": "META-002",
  "name": "Full-precision model \u2014 quantization not applied",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "infrastructure",
  "description": "FP16/BF16 in use; 4-bit quantization reduces GPU memory 75% with minimal quality loss.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quantization",
    "infrastructure",
    "meta"
  ]
}
```

### RE-TOKEN-110-META-003-meta - Single-request inference — batching not used

- Source Rule ID: `META-003`
- Provider: `meta`
- Severity: `warning`
- Category: `batch-processing`
- Description: GPU compute most efficient when batched; one-at-a-time wastes capacity.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `meta`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-110-META-003-meta",
  "source_rule_id": "META-003",
  "name": "Single-request inference \u2014 batching not used",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "GPU compute most efficient when batched; one-at-a-time wastes capacity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "infrastructure",
    "meta"
  ]
}
```

### RE-TOKEN-111-META-004-meta - Speculative decoding not enabled

- Source Rule ID: `META-004`
- Provider: `meta`
- Severity: `optimization`
- Category: `infrastructure`
- Description: Speculative decoding with a small draft model reduces latency 2–3x at no quality cost.

**IF** `cost_optimization_needed` `is_false_or_missing` `True` for provider `meta`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-111-META-004-meta",
  "source_rule_id": "META-004",
  "name": "Speculative decoding not enabled",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "infrastructure",
  "description": "Speculative decoding with a small draft model reduces latency 2\u20133x at no quality cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "speculative-decoding",
    "meta"
  ]
}
```

### RE-TOKEN-112-META-005-meta - Self-hosted Llama at low volume — managed API may be cheaper

- Source Rule ID: `META-005`
- Provider: `meta`
- Severity: `optimization`
- Category: `deployment`
- Description: Low request volume; fixed GPU instance cost likely exceeds managed API pricing.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `meta`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-112-META-005-meta",
  "source_rule_id": "META-005",
  "name": "Self-hosted Llama at low volume \u2014 managed API may be cheaper",
  "rule_type": "token",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "deployment",
  "description": "Low request volume; fixed GPU instance cost likely exceeds managed API pricing.",
  "when": {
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
  },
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
  ],
  "tags": [
    "deployment",
    "meta"
  ]
}
```

### RE-TOKEN-113-TOK-U-001-aws - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `aws`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `aws`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-113-TOK-U-001-aws",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-114-TOK-U-002-aws - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `aws`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-114-TOK-U-002-aws",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-115-TOK-U-003-aws - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `aws`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-115-TOK-U-003-aws",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-116-TOK-U-004-aws - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `aws`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-116-TOK-U-004-aws",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-117-TOK-U-005-aws - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `aws`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `aws`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-117-TOK-U-005-aws",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-118-TOK-U-006-aws - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `aws`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-118-TOK-U-006-aws",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-119-TOK-U-007-aws - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `aws`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-119-TOK-U-007-aws",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-120-TOK-U-008-aws - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `aws`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `aws`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-120-TOK-U-008-aws",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-121-TOK-U-009-aws - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `aws`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `aws`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-121-TOK-U-009-aws",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-122-TOK-U-010-aws - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `aws`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `aws`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-122-TOK-U-010-aws",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-123-AWS-001-aws - Bedrock Batch Inference not used

- Source Rule ID: `AWS-001`
- Provider: `aws`
- Severity: `warning`
- Category: `batch-processing`
- Description: 50% batch discount available but real-time API used for async workloads.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-123-AWS-001-aws",
  "source_rule_id": "AWS-001",
  "name": "Bedrock Batch Inference not used",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "50% batch discount available but real-time API used for async workloads.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "aws"
  ]
}
```

### RE-TOKEN-124-AWS-002-aws - Bedrock Provisioned Throughput not evaluated

- Source Rule ID: `AWS-002`
- Provider: `aws`
- Severity: `optimization`
- Category: `deployment`
- Description: 5K+ daily requests but provisioned throughput not in use.

**IF** `provisioned_capacity_evaluated` `matches_risk_pattern` `True` for provider `aws`, **THEN** `evaluate_provisioned_throughput_or_reserved_capacity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-124-AWS-002-aws",
  "source_rule_id": "AWS-002",
  "name": "Bedrock Provisioned Throughput not evaluated",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "deployment",
  "description": "5K+ daily requests but provisioned throughput not in use.",
  "when": {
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
  },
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
  ],
  "tags": [
    "provisioned",
    "aws"
  ]
}
```

### RE-TOKEN-125-AWS-003-aws - Model invocation logging not enabled

- Source Rule ID: `AWS-003`
- Provider: `aws`
- Severity: `warning`
- Category: `governance`
- Description: Without CloudWatch logging, token usage is invisible and anomalies undetected.

**IF** `logging_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_structured_tracing_metrics_and_audit_logs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-125-AWS-003-aws",
  "source_rule_id": "AWS-003",
  "name": "Model invocation logging not enabled",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "governance",
  "description": "Without CloudWatch logging, token usage is invisible and anomalies undetected.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "logging",
    "aws"
  ]
}
```

### RE-TOKEN-126-AWS-004-aws - Cross-region inference not configured

- Source Rule ID: `AWS-004`
- Provider: `aws`
- Severity: `optimization`
- Category: `reliability`
- Description: No cross-region inference - risks higher latency and capacity throttling.

**IF** `reliability_condition` `is_false_or_missing` `True` for provider `aws`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-126-AWS-004-aws",
  "source_rule_id": "AWS-004",
  "name": "Cross-region inference not configured",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "reliability",
  "description": "No cross-region inference - risks higher latency and capacity throttling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cross-region",
    "reliability",
    "aws"
  ]
}
```

### RE-TOKEN-127-AWS-005-aws - Bedrock Guardrails adding overhead

- Source Rule ID: `AWS-005`
- Provider: `aws`
- Severity: `info`
- Category: `cost-awareness`
- Description: Guardrails active at high volume - each check adds latency and token cost.

**IF** `guardrails_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-127-AWS-005-aws",
  "source_rule_id": "AWS-005",
  "name": "Bedrock Guardrails adding overhead",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "cost-awareness",
  "description": "Guardrails active at high volume - each check adds latency and token cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "guardrails",
    "aws"
  ]
}
```

### RE-TOKEN-128-AWS-006-aws - Claude Opus on Bedrock for classification

- Source Rule ID: `AWS-006`
- Provider: `aws`
- Severity: `warning`
- Category: `model-selection`
- Description: Claude Opus via Bedrock for classification; Haiku is 80% cheaper.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-128-AWS-006-aws",
  "source_rule_id": "AWS-006",
  "name": "Claude Opus on Bedrock for classification",
  "rule_type": "token",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Claude Opus via Bedrock for classification; Haiku is 80% cheaper.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "aws"
  ]
}
```

### RE-TOKEN-129-TOK-U-001-mistral - max_tokens not set

- Source Rule ID: `TOK-U-001`
- Provider: `mistral`
- Severity: `critical`
- Category: `output-control`
- Description: No explicit max_tokens; model generates to default maximum.

**IF** `max_tokens` `is_false_or_missing` `True` for provider `mistral`, **THEN** `set_explicit_max_tokens_and_output_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-129-TOK-U-001-mistral",
  "source_rule_id": "TOK-U-001",
  "name": "max_tokens not set",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "output-control",
  "description": "No explicit max_tokens; model generates to default maximum.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-130-TOK-U-002-mistral - Unstructured output for structured task

- Source Rule ID: `TOK-U-002`
- Provider: `mistral`
- Severity: `warning`
- Category: `output-control`
- Description: No JSON/YAML format enforced for extraction/classification.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-130-TOK-U-002-mistral",
  "source_rule_id": "TOK-U-002",
  "name": "Unstructured output for structured task",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "output-control",
  "description": "No JSON/YAML format enforced for extraction/classification.",
  "when": {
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
  },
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
  ],
  "tags": [
    "output",
    "structured",
    "universal"
  ]
}
```

### RE-TOKEN-131-TOK-U-003-mistral - Full document loaded without RAG

- Source Rule ID: `TOK-U-003`
- Provider: `mistral`
- Severity: `critical`
- Category: `context-management`
- Description: Entire documents pasted inline; only a few passages are relevant.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-131-TOK-U-003-mistral",
  "source_rule_id": "TOK-U-003",
  "name": "Full document loaded without RAG",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "context-management",
  "description": "Entire documents pasted inline; only a few passages are relevant.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-132-TOK-U-004-mistral - Long conversation without summarization

- Source Rule ID: `TOK-U-004`
- Provider: `mistral`
- Severity: `warning`
- Category: `context-management`
- Description: Many turns without history compression; every call re-sends full history.

**IF** `conversation_summary_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-132-TOK-U-004-mistral",
  "source_rule_id": "TOK-U-004",
  "name": "Long conversation without summarization",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "context-management",
  "description": "Many turns without history compression; every call re-sends full history.",
  "when": {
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
  },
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
  ],
  "tags": [
    "chat",
    "context",
    "universal"
  ]
}
```

### RE-TOKEN-133-TOK-U-005-mistral - High retry rate

- Source Rule ID: `TOK-U-005`
- Provider: `mistral`
- Severity: `warning`
- Category: `reliability`
- Description: Over 10% of requests are retries - missing or weak error handling.

**IF** `retry_rate` `exceeds_policy_threshold` `True` for provider `mistral`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-133-TOK-U-005-mistral",
  "source_rule_id": "TOK-U-005",
  "name": "High retry rate",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Over 10% of requests are retries - missing or weak error handling.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-134-TOK-U-006-mistral - No model routing for high-volume app

- Source Rule ID: `TOK-U-006`
- Provider: `mistral`
- Severity: `warning`
- Category: `model-selection`
- Description: All requests use the same model regardless of task complexity.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-134-TOK-U-006-mistral",
  "source_rule_id": "TOK-U-006",
  "name": "No model routing for high-volume app",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "All requests use the same model regardless of task complexity.",
  "when": {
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
  },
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
  ],
  "tags": [
    "routing",
    "model-selection",
    "universal"
  ]
}
```

### RE-TOKEN-135-TOK-U-007-mistral - Batch API not used for async workloads

- Source Rule ID: `TOK-U-007`
- Provider: `mistral`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API used for workloads that don't need immediate responses.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-135-TOK-U-007-mistral",
  "source_rule_id": "TOK-U-007",
  "name": "Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API used for workloads that don't need immediate responses.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-136-TOK-U-008-mistral - Extended thinking on for simple tasks

- Source Rule ID: `TOK-U-008`
- Provider: `mistral`
- Severity: `warning`
- Category: `model-config`
- Description: Reasoning tokens billed at output rates but not needed for this task.

**IF** `reasoning_mode_enabled` `mismatched_for_task_complexity` `True` for provider `mistral`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-136-TOK-U-008-mistral",
  "source_rule_id": "TOK-U-008",
  "name": "Extended thinking on for simple tasks",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Reasoning tokens billed at output rates but not needed for this task.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "cost",
    "universal"
  ]
}
```

### RE-TOKEN-137-TOK-U-009-mistral - No monthly budget configured

- Source Rule ID: `TOK-U-009`
- Provider: `mistral`
- Severity: `optimization`
- Category: `governance`
- Description: No spend budget set; runaway usage undetected until invoice.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `mistral`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-137-TOK-U-009-mistral",
  "source_rule_id": "TOK-U-009",
  "name": "No monthly budget configured",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "governance",
  "description": "No spend budget set; runaway usage undetected until invoice.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "budget",
    "universal"
  ]
}
```

### RE-TOKEN-138-TOK-U-010-mistral - Oversized system prompt without caching

- Source Rule ID: `TOK-U-010`
- Provider: `mistral`
- Severity: `critical`
- Category: `caching`
- Description: System prompt >1,000 tokens re-billed on every request.

**IF** `prompt_caching_enabled` `greater_than` `1.0` for provider `mistral`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-138-TOK-U-010-mistral",
  "source_rule_id": "TOK-U-010",
  "name": "Oversized system prompt without caching",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "System prompt >1,000 tokens re-billed on every request.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "system-prompt",
    "universal"
  ]
}
```

### RE-TOKEN-139-MST-001-mistral - Mistral Large for tasks suited to Mistral Small

- Source Rule ID: `MST-001`
- Provider: `mistral`
- Severity: `warning`
- Category: `model-selection`
- Description: Mistral Large used where Small achieves comparable results at 5–8x lower cost.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-139-MST-001-mistral",
  "source_rule_id": "MST-001",
  "name": "Mistral Large for tasks suited to Mistral Small",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-selection",
  "description": "Mistral Large used where Small achieves comparable results at 5\u20138x lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "mistral"
  ]
}
```

### RE-TOKEN-140-MST-002-mistral - General model for code — Codestral available

- Source Rule ID: `MST-002`
- Provider: `mistral`
- Severity: `optimization`
- Category: `model-selection`
- Description: General Mistral model used for code; Codestral is faster, cheaper, and purpose-built.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-140-MST-002-mistral",
  "source_rule_id": "MST-002",
  "name": "General model for code \u2014 Codestral available",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-selection",
  "description": "General Mistral model used for code; Codestral is faster, cheaper, and purpose-built.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-selection",
    "code",
    "mistral"
  ]
}
```

### RE-TOKEN-141-MST-003-mistral - Mixtral context size suboptimal

- Source Rule ID: `MST-003`
- Provider: `mistral`
- Severity: `info`
- Category: `model-config`
- Description: Mixtral most efficient at 4K–16K tokens; very short or very long prompts are suboptimal.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-141-MST-003-mistral",
  "source_rule_id": "MST-003",
  "name": "Mixtral context size suboptimal",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 30,
  "severity": "info",
  "category": "model-config",
  "description": "Mixtral most efficient at 4K\u201316K tokens; very short or very long prompts are suboptimal.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-config",
    "mixtral",
    "mistral"
  ]
}
```

### RE-TOKEN-142-MST-004-mistral - Mistral Batch API not used for async workloads

- Source Rule ID: `MST-004`
- Provider: `mistral`
- Severity: `warning`
- Category: `batch-processing`
- Description: Real-time API in use; Mistral Batch API offers 50% off for async workloads.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-142-MST-004-mistral",
  "source_rule_id": "MST-004",
  "name": "Mistral Batch API not used for async workloads",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "batch-processing",
  "description": "Real-time API in use; Mistral Batch API offers 50% off for async workloads.",
  "when": {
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
  },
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
  ],
  "tags": [
    "batch",
    "mistral"
  ]
}
```

### RE-TOKEN-143-MST-005-mistral - JSON mode not used for structured output tasks

- Source Rule ID: `MST-005`
- Provider: `mistral`
- Severity: `optimization`
- Category: `output-control`
- Description: Without JSON mode, model generates preamble before JSON payload.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-143-MST-005-mistral",
  "source_rule_id": "MST-005",
  "name": "JSON mode not used for structured output tasks",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "output-control",
  "description": "Without JSON mode, model generates preamble before JSON payload.",
  "when": {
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
  },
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
  ],
  "tags": [
    "structured-output",
    "mistral"
  ]
}
```

### RE-TOKEN-144-MST-006-mistral - Large tool definitions not cached

- Source Rule ID: `MST-006`
- Provider: `mistral`
- Severity: `warning`
- Category: `caching`
- Description: Static tool/function definitions re-sent on every call - adds 500–2,000+ tokens.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-TOKEN-144-MST-006-mistral",
  "source_rule_id": "MST-006",
  "name": "Large tool definitions not cached",
  "rule_type": "token",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "caching",
  "description": "Static tool/function definitions re-sent on every call - adds 500\u20132,000+ tokens.",
  "when": {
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
  },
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
  ],
  "tags": [
    "function-calling",
    "tools",
    "mistral"
  ]
}
```

## Agent Automation Rules (215 rules)

### RE-AGENT-145-AGT-U-001-aws - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `aws`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `aws`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-145-AGT-U-001-aws",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-146-AGT-U-002-aws - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `aws`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `aws`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-146-AGT-U-002-aws",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-147-AGT-U-003-aws - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `aws`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-147-AGT-U-003-aws",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-148-AGT-U-004-aws - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `aws`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-148-AGT-U-004-aws",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-149-AGT-U-005-aws - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `aws`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `aws`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-149-AGT-U-005-aws",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-150-AGT-U-006-aws - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `aws`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `aws`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-150-AGT-U-006-aws",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-151-AGT-U-007-aws - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `aws`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-151-AGT-U-007-aws",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-152-AGT-U-008-aws - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `aws`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `aws`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-152-AGT-U-008-aws",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-153-AGT-U-009-aws - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `aws`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `aws`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-153-AGT-U-009-aws",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-154-AGT-U-010-aws - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `aws`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-154-AGT-U-010-aws",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-155-AGT-U-011-aws - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `aws`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-155-AGT-U-011-aws",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-156-AGT-U-012-aws - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `aws`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `aws`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-156-AGT-U-012-aws",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-157-AGT-U-013-aws - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `aws`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-157-AGT-U-013-aws",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-158-AGT-U-014-aws - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `aws`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-158-AGT-U-014-aws",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-159-AGT-U-015-aws - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `aws`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-159-AGT-U-015-aws",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-160-AWS-AGT-001-aws - Agent system prompt not cached (AWS Bedrock)

- Source Rule ID: `AWS-AGT-001`
- Provider: `aws`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on AWS Bedrock but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-160-AWS-AGT-001-aws",
  "source_rule_id": "AWS-AGT-001",
  "name": "Agent system prompt not cached (AWS Bedrock)",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on AWS Bedrock but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "aws bedrock"
  ]
}
```

### RE-AGENT-161-AWS-AGT-002-aws - Bedrock Agents not used for managed orchestration

- Source Rule ID: `AWS-AGT-002`
- Provider: `aws`
- Severity: `optimization`
- Category: `orchestration`
- Description: Agent orchestration built on custom Lambda functions; Bedrock Agents provides managed action groups, session state, and execution trace natively.

**IF** `lambda_cold_start_mitigated` `matches_risk_pattern` `True` for provider `aws`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-161-AWS-AGT-002-aws",
  "source_rule_id": "AWS-AGT-002",
  "name": "Bedrock Agents not used for managed orchestration",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Agent orchestration built on custom Lambda functions; Bedrock Agents provides managed action groups, session state, and execution trace natively.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "bedrock-agents",
    "aws"
  ]
}
```

### RE-AGENT-162-AWS-AGT-003-aws - Bedrock Knowledge Bases not used for RAG

- Source Rule ID: `AWS-AGT-003`
- Provider: `aws`
- Severity: `optimization`
- Category: `memory`
- Description: Agent retrieves documents via custom vector store; Bedrock Knowledge Bases provides managed RAG with OpenSearch, Kendra, or S3 as data sources.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-162-AWS-AGT-003-aws",
  "source_rule_id": "AWS-AGT-003",
  "name": "Bedrock Knowledge Bases not used for RAG",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent retrieves documents via custom vector store; Bedrock Knowledge Bases provides managed RAG with OpenSearch, Kendra, or S3 as data sources.",
  "when": {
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
  },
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
  ],
  "tags": [
    "rag",
    "knowledge-base",
    "aws"
  ]
}
```

### RE-AGENT-163-AWS-AGT-004-aws - Bedrock Guardrails not configured

- Source Rule ID: `AWS-AGT-004`
- Provider: `aws`
- Severity: `critical`
- Category: `safety`
- Description: Agent I/O bypasses content filtering; Bedrock Guardrails provides topic blocking, PII redaction, grounding, and word filters managed in console.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-163-AWS-AGT-004-aws",
  "source_rule_id": "AWS-AGT-004",
  "name": "Bedrock Guardrails not configured",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent I/O bypasses content filtering; Bedrock Guardrails provides topic blocking, PII redaction, grounding, and word filters managed in console.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "guardrails",
    "aws"
  ]
}
```

### RE-AGENT-164-AWS-AGT-005-aws - Bedrock Agent Memory not enabled for stateful agent

- Source Rule ID: `AWS-AGT-005`
- Provider: `aws`
- Severity: `optimization`
- Category: `memory`
- Description: Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory provides managed cross-session memory with configurable retention.

**IF** `memory_enabled` `is_false_or_missing` `True` for provider `aws`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-164-AWS-AGT-005-aws",
  "source_rule_id": "AWS-AGT-005",
  "name": "Bedrock Agent Memory not enabled for stateful agent",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory provides managed cross-session memory with configurable retention.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "bedrock-memory",
    "aws"
  ]
}
```

### RE-AGENT-165-AWS-AGT-006-aws - Lambda cold starts not mitigated for tool execution

- Source Rule ID: `AWS-AGT-006`
- Provider: `aws`
- Severity: `warning`
- Category: `performance`
- Description: Agent tools implemented as Lambda functions without provisioned concurrency - cold starts add 500ms–3s latency to the first tool call per run.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `aws`, **THEN** `evaluate_provisioned_throughput_or_reserved_capacity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-165-AWS-AGT-006-aws",
  "source_rule_id": "AWS-AGT-006",
  "name": "Lambda cold starts not mitigated for tool execution",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Agent tools implemented as Lambda functions without provisioned concurrency - cold starts add 500ms\u20133s latency to the first tool call per run.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "lambda",
    "aws"
  ]
}
```

### RE-AGENT-166-AWS-AGT-007-aws - Multi-agent collaboration not used for complex pipelines

- Source Rule ID: `AWS-AGT-007`
- Provider: `aws`
- Severity: `optimization`
- Category: `orchestration`
- Description: Complex workflows run as a single Bedrock Agent; Bedrock now supports native multi-agent collaboration (supervisor + subagents) without custom routing.

**IF** `model_routing_enabled` `matches_risk_pattern` `True` for provider `aws`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-166-AWS-AGT-007-aws",
  "source_rule_id": "AWS-AGT-007",
  "name": "Multi-agent collaboration not used for complex pipelines",
  "rule_type": "agent",
  "provider": "aws",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Complex workflows run as a single Bedrock Agent; Bedrock now supports native multi-agent collaboration (supervisor + subagents) without custom routing.",
  "when": {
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
  },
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
  ],
  "tags": [
    "multi-agent",
    "collaboration",
    "aws"
  ]
}
```

### RE-AGENT-167-AGT-U-001-google - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `google`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `google`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-167-AGT-U-001-google",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-168-AGT-U-002-google - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `google`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `google`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-168-AGT-U-002-google",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-169-AGT-U-003-google - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `google`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `google`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-169-AGT-U-003-google",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-170-AGT-U-004-google - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `google`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-170-AGT-U-004-google",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-171-AGT-U-005-google - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `google`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `google`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-171-AGT-U-005-google",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-172-AGT-U-006-google - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `google`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `google`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-172-AGT-U-006-google",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-173-AGT-U-007-google - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `google`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-173-AGT-U-007-google",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-174-AGT-U-008-google - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `google`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `google`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-174-AGT-U-008-google",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-175-AGT-U-009-google - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `google`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `google`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-175-AGT-U-009-google",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-176-AGT-U-010-google - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `google`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-176-AGT-U-010-google",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-177-AGT-U-011-google - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `google`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-177-AGT-U-011-google",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-178-AGT-U-012-google - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `google`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `google`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-178-AGT-U-012-google",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-179-AGT-U-013-google - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `google`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-179-AGT-U-013-google",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-180-AGT-U-014-google - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `google`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `google`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-180-AGT-U-014-google",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-181-AGT-U-015-google - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `google`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-181-AGT-U-015-google",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-182-GOOG-AGT-001-google - Agent system prompt not cached (Google)

- Source Rule ID: `GOOG-AGT-001`
- Provider: `google`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Google but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-182-GOOG-AGT-001-google",
  "source_rule_id": "GOOG-AGT-001",
  "name": "Agent system prompt not cached (Google)",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Google but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "google"
  ]
}
```

### RE-AGENT-183-GOOG-AGT-002-google - Native Google Search grounding not enabled

- Source Rule ID: `GOOG-AGT-002`
- Provider: `google`
- Severity: `warning`
- Category: `tools`
- Description: Research or Q&A agent retrieves web facts via custom tools when Gemini's native grounding delivers real-time Google Search results with citations.

**IF** `tool_management` `is_false_or_missing` `True` for provider `google`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-183-GOOG-AGT-002-google",
  "source_rule_id": "GOOG-AGT-002",
  "name": "Native Google Search grounding not enabled",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tools",
  "description": "Research or Q&A agent retrieves web facts via custom tools when Gemini's native grounding delivers real-time Google Search results with citations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "grounding",
    "search",
    "google"
  ]
}
```

### RE-AGENT-184-GOOG-AGT-003-google - Agent Development Kit (ADK) not evaluated

- Source Rule ID: `GOOG-AGT-003`
- Provider: `google`
- Severity: `optimization`
- Category: `orchestration`
- Description: Multi-agent pipeline built with custom orchestration; Google's ADK provides native multi-agent coordination, evaluation, and deployment.

**IF** `orchestration_condition` `matches_risk_pattern` `True` for provider `google`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-184-GOOG-AGT-003-google",
  "source_rule_id": "GOOG-AGT-003",
  "name": "Agent Development Kit (ADK) not evaluated",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Multi-agent pipeline built with custom orchestration; Google's ADK provides native multi-agent coordination, evaluation, and deployment.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "adk",
    "google"
  ]
}
```

### RE-AGENT-185-GOOG-AGT-004-google - 1M-token context window under-utilised for memory

- Source Rule ID: `GOOG-AGT-004`
- Provider: `google`
- Severity: `optimization`
- Category: `memory`
- Description: Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token window could hold entire session history or knowledge base inline.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `google`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-185-GOOG-AGT-004-google",
  "source_rule_id": "GOOG-AGT-004",
  "name": "1M-token context window under-utilised for memory",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token window could hold entire session history or knowledge base inline.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-window",
    "google"
  ]
}
```

### RE-AGENT-186-GOOG-AGT-005-google - Multimodal capability not used for document agents

- Source Rule ID: `GOOG-AGT-005`
- Provider: `google`
- Severity: `optimization`
- Category: `tools`
- Description: Document processing agent extracts text via OCR/parsers when Gemini can process PDFs, images, audio, and video natively in one call.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `google`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-186-GOOG-AGT-005-google",
  "source_rule_id": "GOOG-AGT-005",
  "name": "Multimodal capability not used for document agents",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Document processing agent extracts text via OCR/parsers when Gemini can process PDFs, images, audio, and video natively in one call.",
  "when": {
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
  },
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
  ],
  "tags": [
    "multimodal",
    "documents",
    "google"
  ]
}
```

### RE-AGENT-187-GOOG-AGT-006-google - Vertex AI Agent Builder not evaluated for enterprise

- Source Rule ID: `GOOG-AGT-006`
- Provider: `google`
- Severity: `optimization`
- Category: `orchestration`
- Description: Enterprise agent deployment built on custom infra; Vertex AI Agent Builder offers managed scaling, IAM, data residency, and compliance controls.

**IF** `orchestration_condition` `matches_risk_pattern` `True` for provider `google`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-187-GOOG-AGT-006-google",
  "source_rule_id": "GOOG-AGT-006",
  "name": "Vertex AI Agent Builder not evaluated for enterprise",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Enterprise agent deployment built on custom infra; Vertex AI Agent Builder offers managed scaling, IAM, data residency, and compliance controls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "enterprise",
    "vertex",
    "google"
  ]
}
```

### RE-AGENT-188-GOOG-AGT-007-google - Gemini Flash not used for cheap subagent steps

- Source Rule ID: `GOOG-AGT-007`
- Provider: `google`
- Severity: `warning`
- Category: `cost`
- Description: All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `google`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-188-GOOG-AGT-007-google",
  "source_rule_id": "GOOG-AGT-007",
  "name": "Gemini Flash not used for cheap subagent steps",
  "rule_type": "agent",
  "provider": "google",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "google"
  ]
}
```

### RE-AGENT-189-AGT-U-001-anthropic - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `anthropic`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-189-AGT-U-001-anthropic",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-190-AGT-U-002-anthropic - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `anthropic`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-190-AGT-U-002-anthropic",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-191-AGT-U-003-anthropic - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `anthropic`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-191-AGT-U-003-anthropic",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-192-AGT-U-004-anthropic - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `anthropic`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-192-AGT-U-004-anthropic",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-193-AGT-U-005-anthropic - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `anthropic`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `anthropic`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-193-AGT-U-005-anthropic",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-194-AGT-U-006-anthropic - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `anthropic`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-194-AGT-U-006-anthropic",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-195-AGT-U-007-anthropic - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `anthropic`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-195-AGT-U-007-anthropic",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-196-AGT-U-008-anthropic - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `anthropic`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-196-AGT-U-008-anthropic",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-197-AGT-U-009-anthropic - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-197-AGT-U-009-anthropic",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-198-AGT-U-010-anthropic - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `anthropic`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-198-AGT-U-010-anthropic",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-199-AGT-U-011-anthropic - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `anthropic`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-199-AGT-U-011-anthropic",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-200-AGT-U-012-anthropic - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `anthropic`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-200-AGT-U-012-anthropic",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-201-AGT-U-013-anthropic - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `anthropic`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-201-AGT-U-013-anthropic",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-202-AGT-U-014-anthropic - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `anthropic`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-202-AGT-U-014-anthropic",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-203-AGT-U-015-anthropic - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-203-AGT-U-015-anthropic",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-204-ANTH-AGT-001-anthropic - Agent system prompt not cached (Anthropic)

- Source Rule ID: `ANTH-AGT-001`
- Provider: `anthropic`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Anthropic but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-204-ANTH-AGT-001-anthropic",
  "source_rule_id": "ANTH-AGT-001",
  "name": "Agent system prompt not cached (Anthropic)",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Anthropic but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "anthropic"
  ]
}
```

### RE-AGENT-205-ANTH-AGT-002-anthropic - Extended thinking not used for planning-heavy agent

- Source Rule ID: `ANTH-AGT-002`
- Provider: `anthropic`
- Severity: `warning`
- Category: `planning`
- Description: Claude's extended thinking dramatically improves plan quality for research, coding, and decision-support agents - but it's disabled.

**IF** `reasoning_mode_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-205-ANTH-AGT-002-anthropic",
  "source_rule_id": "ANTH-AGT-002",
  "name": "Extended thinking not used for planning-heavy agent",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Claude's extended thinking dramatically improves plan quality for research, coding, and decision-support agents - but it's disabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "thinking",
    "planning",
    "anthropic"
  ]
}
```

### RE-AGENT-206-ANTH-AGT-003-anthropic - Computer Use API not leveraged for desktop automation

- Source Rule ID: `ANTH-AGT-003`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `tools`
- Description: Agent performs desktop/browser automation via fragile shell scripts or Selenium, when Claude's Computer Use API provides a native solution.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-206-ANTH-AGT-003-anthropic",
  "source_rule_id": "ANTH-AGT-003",
  "name": "Computer Use API not leveraged for desktop automation",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Agent performs desktop/browser automation via fragile shell scripts or Selenium, when Claude's Computer Use API provides a native solution.",
  "when": {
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
  },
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
  ],
  "tags": [
    "computer-use",
    "automation",
    "anthropic"
  ]
}
```

### RE-AGENT-207-ANTH-AGT-004-anthropic - Opus used for all subagent steps

- Source Rule ID: `ANTH-AGT-004`
- Provider: `anthropic`
- Severity: `warning`
- Category: `cost`
- Description: All agent steps use Claude Opus ($5/$25 per MTok) - subagent tasks like tool parsing and summarisation can run on Haiku ($0.80/$4).

**IF** `conversation_summary_enabled` `mismatched_for_task_complexity` `True` for provider `anthropic`, **THEN** `enable_history_summarization_and_context_compression`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-207-ANTH-AGT-004-anthropic",
  "source_rule_id": "ANTH-AGT-004",
  "name": "Opus used for all subagent steps",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agent steps use Claude Opus ($5/$25 per MTok) - subagent tasks like tool parsing and summarisation can run on Haiku ($0.80/$4).",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-routing",
    "cost",
    "anthropic"
  ]
}
```

### RE-AGENT-208-ANTH-AGT-005-anthropic - Tool schemas not cached between agent steps

- Source Rule ID: `ANTH-AGT-005`
- Provider: `anthropic`
- Severity: `critical`
- Category: `caching`
- Description: Tool JSON schemas are re-sent on every agent step - at 20 tools × ~300 tokens each, that's 6,000 tokens of repeated overhead per step.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `anthropic`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-208-ANTH-AGT-005-anthropic",
  "source_rule_id": "ANTH-AGT-005",
  "name": "Tool schemas not cached between agent steps",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Tool JSON schemas are re-sent on every agent step - at 20 tools \u00d7 ~300 tokens each, that's 6,000 tokens of repeated overhead per step.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "tools",
    "anthropic"
  ]
}
```

### RE-AGENT-209-ANTH-AGT-006-anthropic - Streaming not enabled for interactive agent

- Source Rule ID: `ANTH-AGT-006`
- Provider: `anthropic`
- Severity: `optimization`
- Category: `performance`
- Description: Interactive agent returns final output only - users wait the full multi-step execution time with no progress feedback.

**IF** `streaming_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_streaming_progress_updates_for_interactive_runs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-209-ANTH-AGT-006-anthropic",
  "source_rule_id": "ANTH-AGT-006",
  "name": "Streaming not enabled for interactive agent",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "performance",
  "description": "Interactive agent returns final output only - users wait the full multi-step execution time with no progress feedback.",
  "when": {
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
  },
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
  ],
  "tags": [
    "streaming",
    "ux",
    "anthropic"
  ]
}
```

### RE-AGENT-210-ANTH-AGT-007-anthropic - No audit logging for autonomous agent actions

- Source Rule ID: `ANTH-AGT-007`
- Provider: `anthropic`
- Severity: `warning`
- Category: `governance`
- Description: Agent performs real-world actions (API calls, DB writes, emails) without an immutable audit log - no accountability trail.

**IF** `audit_log_enabled` `is_false_or_missing` `True` for provider `anthropic`, **THEN** `enable_structured_tracing_metrics_and_audit_logs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-210-ANTH-AGT-007-anthropic",
  "source_rule_id": "ANTH-AGT-007",
  "name": "No audit logging for autonomous agent actions",
  "rule_type": "agent",
  "provider": "anthropic",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "governance",
  "description": "Agent performs real-world actions (API calls, DB writes, emails) without an immutable audit log - no accountability trail.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "audit",
    "anthropic"
  ]
}
```

### RE-AGENT-211-AGT-U-001-microsoft - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `microsoft`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-211-AGT-U-001-microsoft",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-212-AGT-U-002-microsoft - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `microsoft`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-212-AGT-U-002-microsoft",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-213-AGT-U-003-microsoft - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `microsoft`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-213-AGT-U-003-microsoft",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-214-AGT-U-004-microsoft - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `microsoft`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-214-AGT-U-004-microsoft",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-215-AGT-U-005-microsoft - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `microsoft`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `microsoft`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-215-AGT-U-005-microsoft",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-216-AGT-U-006-microsoft - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `microsoft`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-216-AGT-U-006-microsoft",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-217-AGT-U-007-microsoft - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `microsoft`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-217-AGT-U-007-microsoft",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-218-AGT-U-008-microsoft - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `microsoft`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-218-AGT-U-008-microsoft",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-219-AGT-U-009-microsoft - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-219-AGT-U-009-microsoft",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-220-AGT-U-010-microsoft - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `microsoft`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-220-AGT-U-010-microsoft",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-221-AGT-U-011-microsoft - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `microsoft`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-221-AGT-U-011-microsoft",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-222-AGT-U-012-microsoft - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `microsoft`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-222-AGT-U-012-microsoft",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-223-AGT-U-013-microsoft - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `microsoft`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-223-AGT-U-013-microsoft",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-224-AGT-U-014-microsoft - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `microsoft`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-224-AGT-U-014-microsoft",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-225-AGT-U-015-microsoft - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-225-AGT-U-015-microsoft",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-226-MSFT-AGT-001-microsoft - Agent system prompt not cached (Microsoft Azure)

- Source Rule ID: `MSFT-AGT-001`
- Provider: `microsoft`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Microsoft Azure but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-226-MSFT-AGT-001-microsoft",
  "source_rule_id": "MSFT-AGT-001",
  "name": "Agent system prompt not cached (Microsoft Azure)",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Microsoft Azure but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "microsoft azure"
  ]
}
```

### RE-AGENT-227-MSFT-AGT-002-microsoft - Azure AI Agent Service not used

- Source Rule ID: `MSFT-AGT-002`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `orchestration`
- Description: Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service provides fully managed execution with built-in thread/file/tool management.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-227-MSFT-AGT-002-microsoft",
  "source_rule_id": "MSFT-AGT-002",
  "name": "Azure AI Agent Service not used",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service provides fully managed execution with built-in thread/file/tool management.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "azure",
    "microsoft"
  ]
}
```

### RE-AGENT-228-MSFT-AGT-003-microsoft - Semantic Kernel not evaluated for .NET/enterprise agents

- Source Rule ID: `MSFT-AGT-003`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `orchestration`
- Description: Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers when Semantic Kernel provides native plugin architecture and planners.

**IF** `orchestration_condition` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-228-MSFT-AGT-003-microsoft",
  "source_rule_id": "MSFT-AGT-003",
  "name": "Semantic Kernel not evaluated for .NET/enterprise agents",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers when Semantic Kernel provides native plugin architecture and planners.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "semantic-kernel",
    "microsoft"
  ]
}
```

### RE-AGENT-229-MSFT-AGT-004-microsoft - AutoGen not evaluated for multi-agent research tasks

- Source Rule ID: `MSFT-AGT-004`
- Provider: `microsoft`
- Severity: `optimization`
- Category: `orchestration`
- Description: Complex multi-agent coordination implemented from scratch; AutoGen provides battle-tested conversation patterns, group chats, and agent topologies.

**IF** `live_search_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-229-MSFT-AGT-004-microsoft",
  "source_rule_id": "MSFT-AGT-004",
  "name": "AutoGen not evaluated for multi-agent research tasks",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Complex multi-agent coordination implemented from scratch; AutoGen provides battle-tested conversation patterns, group chats, and agent topologies.",
  "when": {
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
  },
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
  ],
  "tags": [
    "multi-agent",
    "autogen",
    "microsoft"
  ]
}
```

### RE-AGENT-230-MSFT-AGT-005-microsoft - PTU not used for high-volume agent workloads

- Source Rule ID: `MSFT-AGT-005`
- Provider: `microsoft`
- Severity: `warning`
- Category: `cost`
- Description: High-volume agent deployment billed on pay-per-token; Provisioned Throughput Units offer 2–3× better cost at sustained high QPS.

**IF** `provisioned_capacity_evaluated` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `evaluate_provisioned_throughput_or_reserved_capacity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-230-MSFT-AGT-005-microsoft",
  "source_rule_id": "MSFT-AGT-005",
  "name": "PTU not used for high-volume agent workloads",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "High-volume agent deployment billed on pay-per-token; Provisioned Throughput Units offer 2\u20133\u00d7 better cost at sustained high QPS.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "ptu",
    "microsoft"
  ]
}
```

### RE-AGENT-231-MSFT-AGT-006-microsoft - Azure Monitor / Application Insights not integrated

- Source Rule ID: `MSFT-AGT-006`
- Provider: `microsoft`
- Severity: `warning`
- Category: `observability`
- Description: Agent runs produce no Azure-native telemetry - no dashboards, no alerts, no cost attribution by agent run type.

**IF** `tracing_enabled` `matches_risk_pattern` `True` for provider `microsoft`, **THEN** `enable_structured_tracing_metrics_and_audit_logs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-231-MSFT-AGT-006-microsoft",
  "source_rule_id": "MSFT-AGT-006",
  "name": "Azure Monitor / Application Insights not integrated",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "observability",
  "description": "Agent runs produce no Azure-native telemetry - no dashboards, no alerts, no cost attribution by agent run type.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "azure-monitor",
    "microsoft"
  ]
}
```

### RE-AGENT-232-MSFT-AGT-007-microsoft - Content Safety not applied to agent I/O

- Source Rule ID: `MSFT-AGT-007`
- Provider: `microsoft`
- Severity: `critical`
- Category: `safety`
- Description: Agent inputs and outputs bypass Azure AI Content Safety - no jailbreak detection, no harmful content filtering.

**IF** `safety_condition` `is_false_or_missing` `True` for provider `microsoft`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-232-MSFT-AGT-007-microsoft",
  "source_rule_id": "MSFT-AGT-007",
  "name": "Content Safety not applied to agent I/O",
  "rule_type": "agent",
  "provider": "microsoft",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent inputs and outputs bypass Azure AI Content Safety - no jailbreak detection, no harmful content filtering.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "content-safety",
    "microsoft"
  ]
}
```

### RE-AGENT-233-AGT-U-001-meta - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `meta`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `meta`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-233-AGT-U-001-meta",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-234-AGT-U-002-meta - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `meta`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `meta`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-234-AGT-U-002-meta",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-235-AGT-U-003-meta - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `meta`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `meta`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-235-AGT-U-003-meta",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-236-AGT-U-004-meta - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `meta`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-236-AGT-U-004-meta",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-237-AGT-U-005-meta - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `meta`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `meta`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-237-AGT-U-005-meta",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-238-AGT-U-006-meta - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `meta`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `meta`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-238-AGT-U-006-meta",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-239-AGT-U-007-meta - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `meta`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-239-AGT-U-007-meta",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-240-AGT-U-008-meta - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `meta`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `meta`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-240-AGT-U-008-meta",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-241-AGT-U-009-meta - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `meta`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `meta`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-241-AGT-U-009-meta",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-242-AGT-U-010-meta - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `meta`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-242-AGT-U-010-meta",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-243-AGT-U-011-meta - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `meta`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-243-AGT-U-011-meta",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-244-AGT-U-012-meta - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `meta`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `meta`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-244-AGT-U-012-meta",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-245-AGT-U-013-meta - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `meta`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-245-AGT-U-013-meta",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-246-AGT-U-014-meta - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `meta`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-246-AGT-U-014-meta",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-247-AGT-U-015-meta - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `meta`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-247-AGT-U-015-meta",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-248-META-AGT-001-meta - Llama Stack not used for standardised agent tooling

- Source Rule ID: `META-AGT-001`
- Provider: `meta`
- Severity: `optimization`
- Category: `orchestration`
- Description: Agent uses custom tool calling implementation; Llama Stack provides a standardised interface for tool calling, safety, memory, and eval.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `meta`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-248-META-AGT-001-meta",
  "source_rule_id": "META-AGT-001",
  "name": "Llama Stack not used for standardised agent tooling",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Agent uses custom tool calling implementation; Llama Stack provides a standardised interface for tool calling, safety, memory, and eval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "llama-stack",
    "meta"
  ]
}
```

### RE-AGENT-249-META-AGT-002-meta - Agent not fine-tuned on task-specific data

- Source Rule ID: `META-AGT-002`
- Provider: `meta`
- Severity: `optimization`
- Category: `model-config`
- Description: Generic Llama used for a specialised repetitive task - fine-tuning on domain data dramatically improves accuracy and reduces prompt length.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `meta`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-249-META-AGT-002-meta",
  "source_rule_id": "META-AGT-002",
  "name": "Agent not fine-tuned on task-specific data",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-config",
  "description": "Generic Llama used for a specialised repetitive task - fine-tuning on domain data dramatically improves accuracy and reduces prompt length.",
  "when": {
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
  },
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
  ],
  "tags": [
    "fine-tuning",
    "efficiency",
    "meta"
  ]
}
```

### RE-AGENT-250-META-AGT-003-meta - Large Llama model not quantised for self-hosted deployment

- Source Rule ID: `META-AGT-003`
- Provider: `meta`
- Severity: `warning`
- Category: `cost`
- Description: Running Llama 70B/405B in full FP16/BF16 requires 8–16 A100 GPUs; 4-bit quantisation (GGUF/GPTQ) cuts memory 4× with <5% quality loss.

**IF** `memory_enabled` `less_than` `5.0` for provider `meta`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-250-META-AGT-003-meta",
  "source_rule_id": "META-AGT-003",
  "name": "Large Llama model not quantised for self-hosted deployment",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "Running Llama 70B/405B in full FP16/BF16 requires 8\u201316 A100 GPUs; 4-bit quantisation (GGUF/GPTQ) cuts memory 4\u00d7 with <5% quality loss.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "quantisation",
    "meta"
  ]
}
```

### RE-AGENT-251-META-AGT-004-meta - Llama Guard not applied for safety filtering

- Source Rule ID: `META-AGT-004`
- Provider: `meta`
- Severity: `critical`
- Category: `safety`
- Description: Agent I/O not filtered through Llama Guard - open-source safety model available at no cost that catches harmful content and jailbreaks.

**IF** `cost_optimization_needed` `is_false_or_missing` `True` for provider `meta`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-251-META-AGT-004-meta",
  "source_rule_id": "META-AGT-004",
  "name": "Llama Guard not applied for safety filtering",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent I/O not filtered through Llama Guard - open-source safety model available at no cost that catches harmful content and jailbreaks.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "llama-guard",
    "meta"
  ]
}
```

### RE-AGENT-252-META-AGT-005-meta - Small Llama used as orchestrator for complex tasks

- Source Rule ID: `META-AGT-005`
- Provider: `meta`
- Severity: `warning`
- Category: `model-config`
- Description: Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning - these models lack the reasoning needed for reliable plan generation.

**IF** `model_selection` `matches_risk_pattern` `True` for provider `meta`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-252-META-AGT-005-meta",
  "source_rule_id": "META-AGT-005",
  "name": "Small Llama used as orchestrator for complex tasks",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning - these models lack the reasoning needed for reliable plan generation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-config",
    "planning",
    "meta"
  ]
}
```

### RE-AGENT-253-META-AGT-006-meta - vLLM not used for high-throughput self-hosted serving

- Source Rule ID: `META-AGT-006`
- Provider: `meta`
- Severity: `warning`
- Category: `performance`
- Description: Self-hosted Llama served with naive Hugging Face inference - missing continuous batching, PagedAttention, and tensor parallelism of vLLM.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `meta`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-253-META-AGT-006-meta",
  "source_rule_id": "META-AGT-006",
  "name": "vLLM not used for high-throughput self-hosted serving",
  "rule_type": "agent",
  "provider": "meta",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Self-hosted Llama served with naive Hugging Face inference - missing continuous batching, PagedAttention, and tensor parallelism of vLLM.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "vllm",
    "meta"
  ]
}
```

### RE-AGENT-254-AGT-U-001-openai - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `openai`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `openai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-254-AGT-U-001-openai",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-255-AGT-U-002-openai - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `openai`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `openai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-255-AGT-U-002-openai",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-256-AGT-U-003-openai - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `openai`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `openai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-256-AGT-U-003-openai",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-257-AGT-U-004-openai - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `openai`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-257-AGT-U-004-openai",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-258-AGT-U-005-openai - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `openai`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `openai`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-258-AGT-U-005-openai",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-259-AGT-U-006-openai - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `openai`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `openai`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-259-AGT-U-006-openai",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-260-AGT-U-007-openai - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `openai`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-260-AGT-U-007-openai",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-261-AGT-U-008-openai - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `openai`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `openai`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-261-AGT-U-008-openai",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-262-AGT-U-009-openai - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `openai`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `openai`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-262-AGT-U-009-openai",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-263-AGT-U-010-openai - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `openai`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-263-AGT-U-010-openai",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-264-AGT-U-011-openai - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `openai`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-264-AGT-U-011-openai",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-265-AGT-U-012-openai - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `openai`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `openai`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-265-AGT-U-012-openai",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-266-AGT-U-013-openai - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `openai`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-266-AGT-U-013-openai",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-267-AGT-U-014-openai - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `openai`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `openai`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-267-AGT-U-014-openai",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-268-AGT-U-015-openai - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `openai`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-268-AGT-U-015-openai",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-269-OAI-AGT-001-openai - Agent system prompt not cached (OpenAI)

- Source Rule ID: `OAI-AGT-001`
- Provider: `openai`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on OpenAI but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-269-OAI-AGT-001-openai",
  "source_rule_id": "OAI-AGT-001",
  "name": "Agent system prompt not cached (OpenAI)",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on OpenAI but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "openai"
  ]
}
```

### RE-AGENT-270-OAI-AGT-002-openai - Responses API built-in tools not evaluated

- Source Rule ID: `OAI-AGT-002`
- Provider: `openai`
- Severity: `optimization`
- Category: `tools`
- Description: Agent implements custom search/code/file tools when OpenAI's Responses API provides managed web_search, code_interpreter, and file_search natively.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `openai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-270-OAI-AGT-002-openai",
  "source_rule_id": "OAI-AGT-002",
  "name": "Responses API built-in tools not evaluated",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Agent implements custom search/code/file tools when OpenAI's Responses API provides managed web_search, code_interpreter, and file_search natively.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "responses-api",
    "openai"
  ]
}
```

### RE-AGENT-271-OAI-AGT-003-openai - parallel_tool_calls disabled

- Source Rule ID: `OAI-AGT-003`
- Provider: `openai`
- Severity: `warning`
- Category: `performance`
- Description: Agent calls tools sequentially even when they are independent - GPT-4o supports parallel_tool_calls for concurrent execution.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-271-OAI-AGT-003-openai",
  "source_rule_id": "OAI-AGT-003",
  "name": "parallel_tool_calls disabled",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Agent calls tools sequentially even when they are independent - GPT-4o supports parallel_tool_calls for concurrent execution.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "tools",
    "openai"
  ]
}
```

### RE-AGENT-272-OAI-AGT-004-openai - o-series reasoning model not used for planning

- Source Rule ID: `OAI-AGT-004`
- Provider: `openai`
- Severity: `optimization`
- Category: `planning`
- Description: Agent uses a standard GPT model for planning - o1/o3/o4 reasoning models produce significantly better structured plans for complex agents.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-272-OAI-AGT-004-openai",
  "source_rule_id": "OAI-AGT-004",
  "name": "o-series reasoning model not used for planning",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "planning",
  "description": "Agent uses a standard GPT model for planning - o1/o3/o4 reasoning models produce significantly better structured plans for complex agents.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "reasoning",
    "openai"
  ]
}
```

### RE-AGENT-273-OAI-AGT-005-openai - Assistants API not used for stateful agent

- Source Rule ID: `OAI-AGT-005`
- Provider: `openai`
- Severity: `optimization`
- Category: `orchestration`
- Description: Stateful agent managing threads, files, or run history with custom code when OpenAI's Assistants API handles all of this natively.

**IF** `orchestration_condition` `matches_risk_pattern` `True` for provider `openai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-273-OAI-AGT-005-openai",
  "source_rule_id": "OAI-AGT-005",
  "name": "Assistants API not used for stateful agent",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Stateful agent managing threads, files, or run history with custom code when OpenAI's Assistants API handles all of this natively.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "memory",
    "openai"
  ]
}
```

### RE-AGENT-274-OAI-AGT-006-openai - GPT-4o used for all subagent steps

- Source Rule ID: `OAI-AGT-006`
- Provider: `openai`
- Severity: `warning`
- Category: `cost`
- Description: Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality.

**IF** `cost_optimization_needed` `mismatched_for_task_complexity` `True` for provider `openai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-274-OAI-AGT-006-openai",
  "source_rule_id": "OAI-AGT-006",
  "name": "GPT-4o used for all subagent steps",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "openai"
  ]
}
```

### RE-AGENT-275-OAI-AGT-007-openai - OpenAI Swarm / Agents SDK not evaluated

- Source Rule ID: `OAI-AGT-007`
- Provider: `openai`
- Severity: `optimization`
- Category: `orchestration`
- Description: Multi-agent system built with custom orchestration code; OpenAI's Agents SDK provides handoffs, guardrails, and tracing out of the box.

**IF** `guardrails_enabled` `matches_risk_pattern` `True` for provider `openai`, **THEN** `enable_structured_tracing_metrics_and_audit_logs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-275-OAI-AGT-007-openai",
  "source_rule_id": "OAI-AGT-007",
  "name": "OpenAI Swarm / Agents SDK not evaluated",
  "rule_type": "agent",
  "provider": "openai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Multi-agent system built with custom orchestration code; OpenAI's Agents SDK provides handoffs, guardrails, and tracing out of the box.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "multi-agent",
    "openai"
  ]
}
```

### RE-AGENT-276-AGT-U-001-mistral - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `mistral`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `mistral`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-276-AGT-U-001-mistral",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-277-AGT-U-002-mistral - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `mistral`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `mistral`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-277-AGT-U-002-mistral",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-278-AGT-U-003-mistral - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `mistral`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-278-AGT-U-003-mistral",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-279-AGT-U-004-mistral - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `mistral`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-279-AGT-U-004-mistral",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-280-AGT-U-005-mistral - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `mistral`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `mistral`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-280-AGT-U-005-mistral",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-281-AGT-U-006-mistral - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `mistral`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `mistral`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-281-AGT-U-006-mistral",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-282-AGT-U-007-mistral - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `mistral`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-282-AGT-U-007-mistral",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-283-AGT-U-008-mistral - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `mistral`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `mistral`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-283-AGT-U-008-mistral",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-284-AGT-U-009-mistral - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `mistral`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `mistral`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-284-AGT-U-009-mistral",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-285-AGT-U-010-mistral - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `mistral`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-285-AGT-U-010-mistral",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-286-AGT-U-011-mistral - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `mistral`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-286-AGT-U-011-mistral",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-287-AGT-U-012-mistral - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `mistral`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `mistral`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-287-AGT-U-012-mistral",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-288-AGT-U-013-mistral - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `mistral`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-288-AGT-U-013-mistral",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-289-AGT-U-014-mistral - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `mistral`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-289-AGT-U-014-mistral",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-290-AGT-U-015-mistral - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `mistral`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-290-AGT-U-015-mistral",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-291-MIST-AGT-001-mistral - Agent system prompt not cached (Mistral)

- Source Rule ID: `MIST-AGT-001`
- Provider: `mistral`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Mistral but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-291-MIST-AGT-001-mistral",
  "source_rule_id": "MIST-AGT-001",
  "name": "Agent system prompt not cached (Mistral)",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Mistral but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "mistral"
  ]
}
```

### RE-AGENT-292-MIST-AGT-002-mistral - Parallel function calling not enabled

- Source Rule ID: `MIST-AGT-002`
- Provider: `mistral`
- Severity: `warning`
- Category: `performance`
- Description: Mistral models support parallel function calling but the agent calls tools sequentially, multiplying latency needlessly.

**IF** `tool_management` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-292-MIST-AGT-002-mistral",
  "source_rule_id": "MIST-AGT-002",
  "name": "Parallel function calling not enabled",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Mistral models support parallel function calling but the agent calls tools sequentially, multiplying latency needlessly.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "tools",
    "mistral"
  ]
}
```

### RE-AGENT-293-MIST-AGT-003-mistral - Mistral Large used for all steps

- Source Rule ID: `MIST-AGT-003`
- Provider: `mistral`
- Severity: `warning`
- Category: `cost`
- Description: Mistral Large ($2/$6 per MTok) used for simple subagent tasks where Ministral 3B ($0.04/$0.04) or Mistral Small suffices.

**IF** `cost_optimization_needed` `mismatched_for_task_complexity` `True` for provider `mistral`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-293-MIST-AGT-003-mistral",
  "source_rule_id": "MIST-AGT-003",
  "name": "Mistral Large used for all steps",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "Mistral Large ($2/$6 per MTok) used for simple subagent tasks where Ministral 3B ($0.04/$0.04) or Mistral Small suffices.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "mistral"
  ]
}
```

### RE-AGENT-294-MIST-AGT-004-mistral - Mistral Agents API not evaluated

- Source Rule ID: `MIST-AGT-004`
- Provider: `mistral`
- Severity: `optimization`
- Category: `orchestration`
- Description: Agent state management built with custom code; Mistral Agents API (beta) provides managed conversations, tool calling, and handoffs.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-294-MIST-AGT-004-mistral",
  "source_rule_id": "MIST-AGT-004",
  "name": "Mistral Agents API not evaluated",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "orchestration",
  "description": "Agent state management built with custom code; Mistral Agents API (beta) provides managed conversations, tool calling, and handoffs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "orchestration",
    "agents-api",
    "mistral"
  ]
}
```

### RE-AGENT-295-MIST-AGT-005-mistral - Mixtral 8x22B not considered for high-throughput agents

- Source Rule ID: `MIST-AGT-005`
- Provider: `mistral`
- Severity: `optimization`
- Category: `model-config`
- Description: High-throughput agent workload on dense models; Mixtral MoE architecture provides better token throughput at lower cost for latency-sensitive agents.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `mistral`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-295-MIST-AGT-005-mistral",
  "source_rule_id": "MIST-AGT-005",
  "name": "Mixtral 8x22B not considered for high-throughput agents",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "model-config",
  "description": "High-throughput agent workload on dense models; Mixtral MoE architecture provides better token throughput at lower cost for latency-sensitive agents.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "moe",
    "mistral"
  ]
}
```

### RE-AGENT-296-MIST-AGT-006-mistral - No structured output enforced for tool responses

- Source Rule ID: `MIST-AGT-006`
- Provider: `mistral`
- Severity: `warning`
- Category: `reliability`
- Description: Tool response parsing is done with fragile string matching; Mistral supports JSON mode and structured output for reliable tool integration.

**IF** `structured_output_required` `is_false_or_missing` `True` for provider `mistral`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-296-MIST-AGT-006-mistral",
  "source_rule_id": "MIST-AGT-006",
  "name": "No structured output enforced for tool responses",
  "rule_type": "agent",
  "provider": "mistral",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool response parsing is done with fragile string matching; Mistral supports JSON mode and structured output for reliable tool integration.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "structured-output",
    "mistral"
  ]
}
```

### RE-AGENT-297-AGT-U-001-cohere - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `cohere`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `cohere`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-297-AGT-U-001-cohere",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-298-AGT-U-002-cohere - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `cohere`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `cohere`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-298-AGT-U-002-cohere",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-299-AGT-U-003-cohere - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `cohere`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-299-AGT-U-003-cohere",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-300-AGT-U-004-cohere - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `cohere`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-300-AGT-U-004-cohere",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-301-AGT-U-005-cohere - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `cohere`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `cohere`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-301-AGT-U-005-cohere",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-302-AGT-U-006-cohere - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `cohere`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `cohere`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-302-AGT-U-006-cohere",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-303-AGT-U-007-cohere - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `cohere`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-303-AGT-U-007-cohere",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-304-AGT-U-008-cohere - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `cohere`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `cohere`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-304-AGT-U-008-cohere",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-305-AGT-U-009-cohere - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `cohere`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `cohere`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-305-AGT-U-009-cohere",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-306-AGT-U-010-cohere - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `cohere`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-306-AGT-U-010-cohere",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-307-AGT-U-011-cohere - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `cohere`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-307-AGT-U-011-cohere",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-308-AGT-U-012-cohere - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `cohere`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `cohere`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-308-AGT-U-012-cohere",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-309-AGT-U-013-cohere - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `cohere`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-309-AGT-U-013-cohere",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-310-AGT-U-014-cohere - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `cohere`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `cohere`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-310-AGT-U-014-cohere",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-311-AGT-U-015-cohere - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `cohere`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-311-AGT-U-015-cohere",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-312-COH-AGT-001-cohere - Agent system prompt not cached (Cohere)

- Source Rule ID: `COH-AGT-001`
- Provider: `cohere`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Cohere but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-312-COH-AGT-001-cohere",
  "source_rule_id": "COH-AGT-001",
  "name": "Agent system prompt not cached (Cohere)",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Cohere but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "cohere"
  ]
}
```

### RE-AGENT-313-COH-AGT-002-cohere - Rerank API not used for tool selection

- Source Rule ID: `COH-AGT-002`
- Provider: `cohere`
- Severity: `optimization`
- Category: `tools`
- Description: Agent selects tools via LLM reasoning alone; Cohere's Rerank API can re-score tool candidates semantically for higher selection accuracy.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-313-COH-AGT-002-cohere",
  "source_rule_id": "COH-AGT-002",
  "name": "Rerank API not used for tool selection",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Agent selects tools via LLM reasoning alone; Cohere's Rerank API can re-score tool candidates semantically for higher selection accuracy.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "rerank",
    "cohere"
  ]
}
```

### RE-AGENT-314-COH-AGT-003-cohere - Grounded generation not enabled for factual tasks

- Source Rule ID: `COH-AGT-003`
- Provider: `cohere`
- Severity: `warning`
- Category: `quality`
- Description: Command R+ supports grounded generation with document citations - disabling it means factual claims lack attribution and are harder to verify.

**IF** `grounding_enabled` `is_false_or_missing` `True` for provider `cohere`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-314-COH-AGT-003-cohere",
  "source_rule_id": "COH-AGT-003",
  "name": "Grounded generation not enabled for factual tasks",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "quality",
  "description": "Command R+ supports grounded generation with document citations - disabling it means factual claims lack attribution and are harder to verify.",
  "when": {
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
  },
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
  ],
  "tags": [
    "grounding",
    "citations",
    "cohere"
  ]
}
```

### RE-AGENT-315-COH-AGT-004-cohere - Connectors API not used for live data integration

- Source Rule ID: `COH-AGT-004`
- Provider: `cohere`
- Severity: `optimization`
- Category: `tools`
- Description: Agent fetches live data via custom tool wrappers; Cohere's Connectors API integrates data sources directly into the generation pipeline.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-315-COH-AGT-004-cohere",
  "source_rule_id": "COH-AGT-004",
  "name": "Connectors API not used for live data integration",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Agent fetches live data via custom tool wrappers; Cohere's Connectors API integrates data sources directly into the generation pipeline.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "connectors",
    "cohere"
  ]
}
```

### RE-AGENT-316-COH-AGT-005-cohere - Command R used when Command R+ needed for complex tool use

- Source Rule ID: `COH-AGT-005`
- Provider: `cohere`
- Severity: `warning`
- Category: `model-config`
- Description: Complex multi-tool agent using Command R - Command R+ has significantly stronger multi-step tool calling and reasoning capabilities.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-316-COH-AGT-005-cohere",
  "source_rule_id": "COH-AGT-005",
  "name": "Command R used when Command R+ needed for complex tool use",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "model-config",
  "description": "Complex multi-tool agent using Command R - Command R+ has significantly stronger multi-step tool calling and reasoning capabilities.",
  "when": {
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
  },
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
  ],
  "tags": [
    "model-config",
    "cohere"
  ]
}
```

### RE-AGENT-317-COH-AGT-006-cohere - Cohere Embed not used for semantic memory retrieval

- Source Rule ID: `COH-AGT-006`
- Provider: `cohere`
- Severity: `optimization`
- Category: `memory`
- Description: Agent memory retrieval uses keyword search or basic similarity; Cohere's Embed v3 models deliver state-of-the-art semantic recall.

**IF** `memory_enabled` `matches_risk_pattern` `True` for provider `cohere`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-317-COH-AGT-006-cohere",
  "source_rule_id": "COH-AGT-006",
  "name": "Cohere Embed not used for semantic memory retrieval",
  "rule_type": "agent",
  "provider": "cohere",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent memory retrieval uses keyword search or basic similarity; Cohere's Embed v3 models deliver state-of-the-art semantic recall.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "embeddings",
    "cohere"
  ]
}
```

### RE-AGENT-318-AGT-U-001-xai - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `xai`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `xai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-318-AGT-U-001-xai",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-319-AGT-U-002-xai - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `xai`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `xai`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-319-AGT-U-002-xai",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-320-AGT-U-003-xai - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `xai`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `xai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-320-AGT-U-003-xai",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-321-AGT-U-004-xai - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `xai`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-321-AGT-U-004-xai",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-322-AGT-U-005-xai - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `xai`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `xai`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-322-AGT-U-005-xai",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-323-AGT-U-006-xai - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `xai`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `xai`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-323-AGT-U-006-xai",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-324-AGT-U-007-xai - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `xai`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-324-AGT-U-007-xai",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-325-AGT-U-008-xai - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `xai`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `xai`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-325-AGT-U-008-xai",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-326-AGT-U-009-xai - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `xai`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `xai`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-326-AGT-U-009-xai",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-327-AGT-U-010-xai - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `xai`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-327-AGT-U-010-xai",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-328-AGT-U-011-xai - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `xai`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-328-AGT-U-011-xai",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-329-AGT-U-012-xai - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `xai`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `xai`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-329-AGT-U-012-xai",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-330-AGT-U-013-xai - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `xai`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-330-AGT-U-013-xai",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-331-AGT-U-014-xai - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `xai`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `xai`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-331-AGT-U-014-xai",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-332-AGT-U-015-xai - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `xai`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-332-AGT-U-015-xai",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-333-XAI-AGT-001-xai - Agent system prompt not cached (xAI)

- Source Rule ID: `XAI-AGT-001`
- Provider: `xai`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on xAI but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-333-XAI-AGT-001-xai",
  "source_rule_id": "XAI-AGT-001",
  "name": "Agent system prompt not cached (xAI)",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on xAI but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "xai"
  ]
}
```

### RE-AGENT-334-XAI-AGT-002-xai - Real-time X data not leveraged for social/market agents

- Source Rule ID: `XAI-AGT-002`
- Provider: `xai`
- Severity: `warning`
- Category: `tools`
- Description: Agent uses third-party social media APIs when Grok natively accesses real-time X posts, trends, and sentiment with no additional API setup.

**IF** `rag_enabled` `matches_risk_pattern` `True` for provider `xai`, **THEN** `route_to_rag_retrieval_and_chunking`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-334-XAI-AGT-002-xai",
  "source_rule_id": "XAI-AGT-002",
  "name": "Real-time X data not leveraged for social/market agents",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tools",
  "description": "Agent uses third-party social media APIs when Grok natively accesses real-time X posts, trends, and sentiment with no additional API setup.",
  "when": {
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
  },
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
  ],
  "tags": [
    "real-time-data",
    "x-platform",
    "xai"
  ]
}
```

### RE-AGENT-335-XAI-AGT-003-xai - Live web search not enabled for research agent

- Source Rule ID: `XAI-AGT-003`
- Provider: `xai`
- Severity: `optimization`
- Category: `tools`
- Description: Research agent uses a custom search tool; Grok's built-in live search provides real-time web results without additional API calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `xai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-335-XAI-AGT-003-xai",
  "source_rule_id": "XAI-AGT-003",
  "name": "Live web search not enabled for research agent",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Research agent uses a custom search tool; Grok's built-in live search provides real-time web results without additional API calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "search",
    "real-time",
    "xai"
  ]
}
```

### RE-AGENT-336-XAI-AGT-004-xai - Grok 3 Mini not used for cheap intermediate steps

- Source Rule ID: `XAI-AGT-004`
- Provider: `xai`
- Severity: `warning`
- Category: `cost`
- Description: All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning capability at a fraction of the cost for simple subagent tasks.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `xai`, **THEN** `toggle_reasoning_mode_based_on_task_complexity`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-336-XAI-AGT-004-xai",
  "source_rule_id": "XAI-AGT-004",
  "name": "Grok 3 Mini not used for cheap intermediate steps",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning capability at a fraction of the cost for simple subagent tasks.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "xai"
  ]
}
```

### RE-AGENT-337-XAI-AGT-005-xai - DeepSearch not used for comprehensive research tasks

- Source Rule ID: `XAI-AGT-005`
- Provider: `xai`
- Severity: `optimization`
- Category: `tools`
- Description: Research agent builds custom web crawl + synthesis pipelines; Grok's DeepSearch provides deep multi-source research synthesis natively.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `xai`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-337-XAI-AGT-005-xai",
  "source_rule_id": "XAI-AGT-005",
  "name": "DeepSearch not used for comprehensive research tasks",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "tools",
  "description": "Research agent builds custom web crawl + synthesis pipelines; Grok's DeepSearch provides deep multi-source research synthesis natively.",
  "when": {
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
  },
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
  ],
  "tags": [
    "research",
    "deepsearch",
    "xai"
  ]
}
```

### RE-AGENT-338-XAI-AGT-006-xai - Structured output not enforced for tool responses

- Source Rule ID: `XAI-AGT-006`
- Provider: `xai`
- Severity: `warning`
- Category: `reliability`
- Description: Tool results parsed with fragile regex from Grok free-form text; Grok supports JSON mode for reliable structured tool output.

**IF** `structured_output_required` `matches_risk_pattern` `True` for provider `xai`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-338-XAI-AGT-006-xai",
  "source_rule_id": "XAI-AGT-006",
  "name": "Structured output not enforced for tool responses",
  "rule_type": "agent",
  "provider": "xai",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool results parsed with fragile regex from Grok free-form text; Grok supports JSON mode for reliable structured tool output.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "structured-output",
    "xai"
  ]
}
```

### RE-AGENT-339-AGT-U-001-groq - No maximum iteration limit

- Source Rule ID: `AGT-U-001`
- Provider: `groq`
- Severity: `critical`
- Category: `reliability`
- Description: Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `groq`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-339-AGT-U-001-groq",
  "source_rule_id": "AGT-U-001",
  "name": "No maximum iteration limit",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "reliability",
  "description": "Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "reliability",
    "universal"
  ]
}
```

### RE-AGENT-340-AGT-U-002-groq - No per-run token budget

- Source Rule ID: `AGT-U-002`
- Provider: `groq`
- Severity: `critical`
- Category: `governance`
- Description: No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

**IF** `monthly_budget_configured` `is_false_or_missing` `True` for provider `groq`, **THEN** `configure_budget_limits_alerts_and_runaway_usage_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-340-AGT-U-002-groq",
  "source_rule_id": "AGT-U-002",
  "name": "No per-run token budget",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "governance",
  "description": "No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.",
  "when": {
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
  },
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
  ],
  "tags": [
    "governance",
    "cost",
    "universal"
  ]
}
```

### RE-AGENT-341-AGT-U-003-groq - No observability / tracing

- Source Rule ID: `AGT-U-003`
- Provider: `groq`
- Severity: `critical`
- Category: `observability`
- Description: Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

**IF** `tracing_enabled` `is_false_or_missing` `True` for provider `groq`, **THEN** `enforce_structured_output_schema`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-341-AGT-U-003-groq",
  "source_rule_id": "AGT-U-003",
  "name": "No observability / tracing",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "observability",
  "description": "Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.",
  "when": {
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
  },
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
  ],
  "tags": [
    "observability",
    "debugging",
    "universal"
  ]
}
```

### RE-AGENT-342-AGT-U-004-groq - No guardrails configured

- Source Rule ID: `AGT-U-004`
- Provider: `groq`
- Severity: `critical`
- Category: `safety`
- Description: Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

**IF** `guardrails_enabled` `is_false_or_missing` `True` for provider `groq`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-342-AGT-U-004-groq",
  "source_rule_id": "AGT-U-004",
  "name": "No guardrails configured",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "safety",
  "description": "Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "security",
    "universal"
  ]
}
```

### RE-AGENT-343-AGT-U-005-groq - Tool list too large for reliable selection

- Source Rule ID: `AGT-U-005`
- Provider: `groq`
- Severity: `warning`
- Category: `tool-management`
- Description: Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

**IF** `tool_management` `greater_than` `20` for provider `groq`, **THEN** `reduce_tool_surface_area_and_add_tool_router`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-343-AGT-U-005-groq",
  "source_rule_id": "AGT-U-005",
  "name": "Tool list too large for reliable selection",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "tool-management",
  "description": "Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.",
  "when": {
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
  },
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
  ],
  "tags": [
    "tools",
    "accuracy",
    "universal"
  ]
}
```

### RE-AGENT-344-AGT-U-006-groq - No tool call timeout

- Source Rule ID: `AGT-U-006`
- Provider: `groq`
- Severity: `warning`
- Category: `reliability`
- Description: Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `groq`, **THEN** `set_tool_call_timeout_and_fallback_handler`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-344-AGT-U-006-groq",
  "source_rule_id": "AGT-U-006",
  "name": "No tool call timeout",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-345-AGT-U-007-groq - No memory for multi-turn or stateful agent

- Source Rule ID: `AGT-U-007`
- Provider: `groq`
- Severity: `warning`
- Category: `memory`
- Description: Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

**IF** `input_tokens` `is_false_or_missing` `True` for provider `groq`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-345-AGT-U-007-groq",
  "source_rule_id": "AGT-U-007",
  "name": "No memory for multi-turn or stateful agent",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "memory",
  "description": "Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-346-AGT-U-008-groq - No planning for complex multi-step tasks

- Source Rule ID: `AGT-U-008`
- Provider: `groq`
- Severity: `warning`
- Category: `planning`
- Description: Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

**IF** `tool_management` `is_false_or_missing` `True` for provider `groq`, **THEN** `require_planning_step_for_complex_multi_step_tasks`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-346-AGT-U-008-groq",
  "source_rule_id": "AGT-U-008",
  "name": "No planning for complex multi-step tasks",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "planning",
  "description": "Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.",
  "when": {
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
  },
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
  ],
  "tags": [
    "planning",
    "efficiency",
    "universal"
  ]
}
```

### RE-AGENT-347-AGT-U-009-groq - No reflection / self-critique loop

- Source Rule ID: `AGT-U-009`
- Provider: `groq`
- Severity: `optimization`
- Category: `quality`
- Description: Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

**IF** `quality_condition` `is_false_or_missing` `True` for provider `groq`, **THEN** `add_reflection_quality_check_before_final_response`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-347-AGT-U-009-groq",
  "source_rule_id": "AGT-U-009",
  "name": "No reflection / self-critique loop",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "quality",
  "description": "Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.",
  "when": {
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
  },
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
  ],
  "tags": [
    "quality",
    "reflection",
    "universal"
  ]
}
```

### RE-AGENT-348-AGT-U-010-groq - Sequential tool execution for parallelisable tasks

- Source Rule ID: `AGT-U-010`
- Provider: `groq`
- Severity: `warning`
- Category: `performance`
- Description: Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

**IF** `tool_management` `matches_risk_pattern` `True` for provider `groq`, **THEN** `enable_parallel_tool_execution_for_independent_tools`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-348-AGT-U-010-groq",
  "source_rule_id": "AGT-U-010",
  "name": "Sequential tool execution for parallelisable tasks",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.",
  "when": {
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
  },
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
  ],
  "tags": [
    "performance",
    "latency",
    "tools",
    "universal"
  ]
}
```

### RE-AGENT-349-AGT-U-011-groq - No checkpoint / resume capability

- Source Rule ID: `AGT-U-011`
- Provider: `groq`
- Severity: `warning`
- Category: `reliability`
- Description: Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

**IF** `tool_management` `is_false_or_missing` `True` for provider `groq`, **THEN** `enable_checkpoint_resume_and_idempotent_steps`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-349-AGT-U-011-groq",
  "source_rule_id": "AGT-U-011",
  "name": "No checkpoint / resume capability",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "checkpointing",
    "universal"
  ]
}
```

### RE-AGENT-350-AGT-U-012-groq - No fallback model configured

- Source Rule ID: `AGT-U-012`
- Provider: `groq`
- Severity: `warning`
- Category: `reliability`
- Description: Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

**IF** `fallback_model_configured` `is_false_or_missing` `True` for provider `groq`, **THEN** `apply_backoff_retries_circuit_breaker_and_error_budget`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-350-AGT-U-012-groq",
  "source_rule_id": "AGT-U-012",
  "name": "No fallback model configured",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "fallback",
    "universal"
  ]
}
```

### RE-AGENT-351-AGT-U-013-groq - No model routing for hierarchical agent

- Source Rule ID: `AGT-U-013`
- Provider: `groq`
- Severity: `warning`
- Category: `cost`
- Description: All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

**IF** `model_routing_enabled` `is_false_or_missing` `True` for provider `groq`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-351-AGT-U-013-groq",
  "source_rule_id": "AGT-U-013",
  "name": "No model routing for hierarchical agent",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "universal"
  ]
}
```

### RE-AGENT-352-AGT-U-014-groq - No human-in-the-loop for high-stakes decisions

- Source Rule ID: `AGT-U-014`
- Provider: `groq`
- Severity: `warning`
- Category: `safety`
- Description: Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

**IF** `human_approval_required` `is_false_or_missing` `True` for provider `groq`, **THEN** `enable_input_output_guardrails_policy_checks_and_pii_controls`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-352-AGT-U-014-groq",
  "source_rule_id": "AGT-U-014",
  "name": "No human-in-the-loop for high-stakes decisions",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "safety",
  "description": "Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.",
  "when": {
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
  },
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
  ],
  "tags": [
    "safety",
    "human-oversight",
    "universal"
  ]
}
```

### RE-AGENT-353-AGT-U-015-groq - Memory not compressed for long-running agent

- Source Rule ID: `AGT-U-015`
- Provider: `groq`
- Severity: `optimization`
- Category: `memory`
- Description: Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

**IF** `input_tokens` `matches_risk_pattern` `True` for provider `groq`, **THEN** `enable_memory_with_retention_compression_and_relevance_filters`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-353-AGT-U-015-groq",
  "source_rule_id": "AGT-U-015",
  "name": "Memory not compressed for long-running agent",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "memory",
  "description": "Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.",
  "when": {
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
  },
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
  ],
  "tags": [
    "memory",
    "context-management",
    "universal"
  ]
}
```

### RE-AGENT-354-GROQ-AGT-001-groq - Agent system prompt not cached (Groq)

- Source Rule ID: `GROQ-AGT-001`
- Provider: `groq`
- Severity: `critical`
- Category: `caching`
- Description: Agent tool definitions and system prompt repeat on every step - caching available on Groq but not enabled.

**IF** `prompt_caching_enabled` `matches_risk_pattern` `True` for provider `groq`, **THEN** `enable_prompt_tool_schema_or_context_caching`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-354-GROQ-AGT-001-groq",
  "source_rule_id": "GROQ-AGT-001",
  "name": "Agent system prompt not cached (Groq)",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 100,
  "severity": "critical",
  "category": "caching",
  "description": "Agent tool definitions and system prompt repeat on every step - caching available on Groq but not enabled.",
  "when": {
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
  },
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
  ],
  "tags": [
    "caching",
    "cost",
    "groq"
  ]
}
```

### RE-AGENT-355-GROQ-AGT-002-groq - Large model used for latency-insensitive batch steps

- Source Rule ID: `GROQ-AGT-002`
- Provider: `groq`
- Severity: `warning`
- Category: `cost`
- Description: Groq's value proposition is ultra-low latency - using it for async batch steps wastes the premium pricing vs. standard cloud inference.

**IF** `batch_processing_enabled` `matches_risk_pattern` `True` for provider `groq`, **THEN** `move_async_workload_to_batch_processing`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-355-GROQ-AGT-002-groq",
  "source_rule_id": "GROQ-AGT-002",
  "name": "Large model used for latency-insensitive batch steps",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "Groq's value proposition is ultra-low latency - using it for async batch steps wastes the premium pricing vs. standard cloud inference.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "latency",
    "groq"
  ]
}
```

### RE-AGENT-356-GROQ-AGT-003-groq - Groq rate limits not accounted for in agent design

- Source Rule ID: `GROQ-AGT-003`
- Provider: `groq`
- Severity: `warning`
- Category: `reliability`
- Description: High-throughput agent may hit Groq's requests-per-minute limits causing agent failures - Groq has stricter rate limits than cloud providers.

**IF** `rate_limit_handling_enabled` `matches_risk_pattern` `True` for provider `groq`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-356-GROQ-AGT-003-groq",
  "source_rule_id": "GROQ-AGT-003",
  "name": "Groq rate limits not accounted for in agent design",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "reliability",
  "description": "High-throughput agent may hit Groq's requests-per-minute limits causing agent failures - Groq has stricter rate limits than cloud providers.",
  "when": {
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
  },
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
  ],
  "tags": [
    "reliability",
    "rate-limits",
    "groq"
  ]
}
```

### RE-AGENT-357-GROQ-AGT-004-groq - Llama 3.1 8B not used for cheap fast subagent steps

- Source Rule ID: `GROQ-AGT-004`
- Provider: `groq`
- Severity: `warning`
- Category: `cost`
- Description: All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10× lower cost.

**IF** `cost_optimization_needed` `matches_risk_pattern` `True` for provider `groq`, **THEN** `create_optimization_ticket_and_apply_category_specific_remediation`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-357-GROQ-AGT-004-groq",
  "source_rule_id": "GROQ-AGT-004",
  "name": "Llama 3.1 8B not used for cheap fast subagent steps",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "cost",
  "description": "All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10\u00d7 lower cost.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "model-routing",
    "groq"
  ]
}
```

### RE-AGENT-358-GROQ-AGT-005-groq - Groq not positioned as latency-critical path only

- Source Rule ID: `GROQ-AGT-005`
- Provider: `groq`
- Severity: `optimization`
- Category: `cost`
- Description: Groq's LPU advantage is latency, not throughput pricing - routing all traffic through Groq including non-latency-critical steps overspends.

**IF** `model_routing_enabled` `matches_risk_pattern` `True` for provider `groq`, **THEN** `enable_model_routing_by_complexity_cost_and_latency`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-358-GROQ-AGT-005-groq",
  "source_rule_id": "GROQ-AGT-005",
  "name": "Groq not positioned as latency-critical path only",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 50,
  "severity": "optimization",
  "category": "cost",
  "description": "Groq's LPU advantage is latency, not throughput pricing - routing all traffic through Groq including non-latency-critical steps overspends.",
  "when": {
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
  },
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
  ],
  "tags": [
    "cost",
    "routing",
    "groq"
  ]
}
```

### RE-AGENT-359-GROQ-AGT-006-groq - Streaming not used for real-time agent output

- Source Rule ID: `GROQ-AGT-006`
- Provider: `groq`
- Severity: `warning`
- Category: `performance`
- Description: Groq's main advantage is time-to-first-token - not streaming negates this benefit, making users wait for full response before seeing output.

**IF** `streaming_enabled` `matches_risk_pattern` `True` for provider `groq`, **THEN** `enable_streaming_progress_updates_for_interactive_runs`, **ELSE** continue monitoring.

```json
{
  "id": "RE-AGENT-359-GROQ-AGT-006-groq",
  "source_rule_id": "GROQ-AGT-006",
  "name": "Streaming not used for real-time agent output",
  "rule_type": "agent",
  "provider": "groq",
  "enabled": true,
  "priority": 70,
  "severity": "warning",
  "category": "performance",
  "description": "Groq's main advantage is time-to-first-token - not streaming negates this benefit, making users wait for full response before seeing output.",
  "when": {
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
  },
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
  ],
  "tags": [
    "streaming",
    "performance",
    "groq"
  ]
}
```
