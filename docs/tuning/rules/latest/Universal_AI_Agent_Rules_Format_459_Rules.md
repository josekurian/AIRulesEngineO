# Universal AI Agent Rule Format Catalog

This catalog combines 359 Token Usage and Agent Rules with the additional 100 Enterprise Agentic Automation rules into one universal RuleEngine-ready format.

## Universal Rule Schema

```json
{
  "universal_rule_id": "URF-0001",
  "source_catalog": "catalog name",
  "source_rule_id": "original rule id",
  "name": "rule name",
  "rule_type": "token | agent | enterprise-automation",
  "provider": "openai | anthropic | google | aws | microsoft | meta | mistral | cohere | xai | universal",
  "enabled": true,
  "priority": 100,
  "severity": "critical | warning | optimization | info",
  "category": "category",
  "description": "human-readable explanation",
  "condition": {
    "all": [
      {
        "fact": "metric_or_config",
        "operator": "operator",
        "value": "expected"
      }
    ]
  },
  "then_actions": [
    {
      "type": "emit_finding"
    },
    {
      "type": "recommend_remediation"
    }
  ],
  "else_actions": [
    {
      "type": "continue"
    }
  ],
  "telemetry": {
    "emit_finding": true,
    "log_decision": true,
    "track_cost": true,
    "track_latency": true,
    "audit_required": true
  },
  "tags": [
    "tag1",
    "tag2"
  ]
}
```

## RuleEngine Execution Pattern

1. Load all rules into the runtime catalog.
2. Filter by provider, rule_type, enabled flag, category, and severity.
3. Evaluate `condition` against live telemetry, configuration, request metadata, agent traces, and governance context.
4. Execute `then_actions` when the condition is true.
5. Execute `else_actions` when no violation or optimization opportunity is detected.
6. Persist findings, remediation actions, and audit logs for real-time dashboards.

## Combined Rules

### URF-0001 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0002 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0003 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0004 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0005 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0006 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0007 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0008 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0009 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** google
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0010 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0011 — Long-context surcharge threshold breached (Google)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-001
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Input exceeds 200,000 tokens on Google. Gemini Pro above 200K: $2->$4/MTok input, $12->$24/MTok output.

```json
{
  "if": {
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
  ]
}
```

### URF-0012 — Prompt caching not enabled (Google Gemini)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-002
- **Type:** token
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Google Gemini but not active.

```json
{
  "if": {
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
  ]
}
```

### URF-0013 — Context cache minimum 32K not met

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-003
- **Type:** token
- **Provider:** google
- **Severity:** info
- **Category:** caching
- **Priority:** 30
- **Description:** Google context caching requires ≥32K tokens; current prefix is smaller.

```json
{
  "if": {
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
  ]
}
```

### URF-0014 — Gemini Pro for tasks suited to Flash

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-004
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Pro-tier model used where Flash achieves comparable quality at 15–20x lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0015 — Two-pass strategy for long summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-005
- **Type:** token
- **Provider:** google
- **Severity:** optimization
- **Category:** context-management
- **Priority:** 50
- **Description:** Long docs sent directly to Pro; Flash pre-summarization avoids 200K cliff.

```json
{
  "if": {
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
  ]
}
```

### URF-0016 — Gemini thinking mode on for simple task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-006
- **Type:** token
- **Provider:** google
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Thinking tokens billed at output rates; no benefit for classification/extraction.

```json
{
  "if": {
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
  ]
}
```

### URF-0017 — Free tier available for low-volume use

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GGL-007
- **Type:** token
- **Provider:** google
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Daily requests <500 but budget is set; AI Studio free tier may cover this.

```json
{
  "if": {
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
  ]
}
```

### URF-0018 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0019 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0020 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0021 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0022 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0023 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0024 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0025 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0026 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0027 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0028 — High traffic — PTUs not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-001
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** deployment
- **Priority:** 70
- **Description:** 10K+ daily requests but Provisioned Throughput Units not in use.

```json
{
  "if": {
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
  ]
}
```

### URF-0029 — Azure infra overhead not budgeted

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-002
- **Type:** token
- **Provider:** microsoft
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Azure bills run 15–40% higher than per-token rates due to support/networking.

```json
{
  "if": {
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
  ]
}
```

### URF-0030 — GPT-4o for tasks suited to GPT-5-nano

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-003
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** GPT-4o ($2.50/$10) used for tasks GPT-5-nano ($0.05/$0.40) handles well.

```json
{
  "if": {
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
  ]
}
```

### URF-0031 — High error rate — rate limit handling missing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-004
- **Type:** token
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Error rate >5% suggests rate-limit errors with inadequate retry logic.

```json
{
  "if": {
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
  ]
}
```

### URF-0032 — Private endpoint egress costs not tracked

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-005
- **Type:** token
- **Provider:** microsoft
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** High-volume app with private endpoints - egress fees not in per-token pricing.

```json
{
  "if": {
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
  ]
}
```

### URF-0033 — Prompt caching not enabled (Azure OpenAI)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-006
- **Type:** token
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Azure OpenAI but not active.

```json
{
  "if": {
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
  ]
}
```

### URF-0034 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0035 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0036 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0037 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0038 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0039 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0040 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0041 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0042 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0043 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0044 — Long-context surcharge threshold breached (OpenAI)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-001
- **Type:** token
- **Provider:** openai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Input exceeds 272,000 tokens on OpenAI. GPT-5.4 above 272K: $5.00/MTok instead of $2.50 - 2x surcharge.

```json
{
  "if": {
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
  ]
}
```

### URF-0045 — Prompt below 1,024 tokens — no auto-caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-002
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** caching
- **Priority:** 50
- **Description:** OpenAI auto-caches ≥1,024 token prompts; current prompts are shorter.

```json
{
  "if": {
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
  ]
}
```

### URF-0046 — Output token ratio unusually high

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-003
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** Output >80% of input tokens. GPT output costs 6–12x more than input.

```json
{
  "if": {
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
  ]
}
```

### URF-0047 — GPT-5.5/Pro used for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-004
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** GPT-5.5 ($5/$30) or Pro ($15/$120) used where GPT-5 Mini suffices.

```json
{
  "if": {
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
  ]
}
```

### URF-0048 — Flex processing tier not used for batch workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-005
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** batch-processing
- **Priority:** 50
- **Description:** Flex combines batch rates + prompt caching for maximum savings.

```json
{
  "if": {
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
  ]
}
```

### URF-0049 — Fine-tuning not evaluated for high-volume repetitive task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-006
- **Type:** token
- **Provider:** openai
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** High volume + fine-tuning available, but no fine-tuned model in use.

```json
{
  "if": {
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
  ]
}
```

### URF-0050 — o-series reasoning model for non-reasoning task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-007
- **Type:** token
- **Provider:** openai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** o1/o3/o4 model used for task that doesn't need chain-of-thought reasoning.

```json
{
  "if": {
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
  ]
}
```

### URF-0051 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0052 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0053 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0054 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0055 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0056 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0057 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0058 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0059 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0060 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** cohere
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0061 — Rerank API not used in RAG pipeline

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-001
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** rag
- **Priority:** 70
- **Description:** RAG active but Rerank not applied - too many documents sent to generation model.

```json
{
  "if": {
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
  ]
}
```

### URF-0062 — Command R+ for standard RAG — Command R may suffice

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-002
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** Command R+ in use; Command R is optimized for RAG at lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0063 — Manual doc injection instead of Cohere Connectors

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-003
- **Type:** token
- **Provider:** cohere
- **Severity:** optimization
- **Category:** rag
- **Priority:** 50
- **Description:** Documents manually pasted into context; native connector API is more efficient.

```json
{
  "if": {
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
  ]
}
```

### URF-0064 — Embeddings regenerated on every request

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-004
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** embedding
- **Priority:** 70
- **Description:** Cohere Embed called repeatedly for same static documents - should be pre-computed.

```json
{
  "if": {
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
  ]
}
```

### URF-0065 — Embeddings generated one document at a time

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-005
- **Type:** token
- **Provider:** cohere
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Cohere Embed called per-document; batch embedding is far more efficient.

```json
{
  "if": {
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
  ]
}
```

### URF-0066 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0067 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0068 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0069 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0070 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0071 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0072 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0073 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0074 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** xai
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0075 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** xai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0076 — Live web search enabled — adding token overhead

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-001
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Each search result injects tokens; wasteful for static knowledge tasks.

```json
{
  "if": {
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
  ]
}
```

### URF-0077 — Grok-3 for tasks suited to Grok-3-mini

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-002
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Full Grok-3 used where Grok-3-mini provides comparable quality at lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0078 — Grok-3-mini reasoning mode for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-003
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning mode active; thinking tokens billed at output rates for simple tasks.

```json
{
  "if": {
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
  ]
}
```

### URF-0079 — Not using OpenAI SDK compatibility layer

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-004
- **Type:** token
- **Provider:** xai
- **Severity:** info
- **Category:** implementation
- **Priority:** 30
- **Description:** xAI API is fully OpenAI-compatible; raw HTTP client misses SDK optimizations.

```json
{
  "if": {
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
  ]
}
```

### URF-0080 — Context window utilization above 80%

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-005
- **Type:** token
- **Provider:** xai
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Input consuming >80% of Grok context window; risks truncation.

```json
{
  "if": {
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
  ]
}
```

### URF-0081 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0082 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0083 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0084 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0085 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0086 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0087 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0088 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0089 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0090 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0091 — Prompt caching not enabled (Anthropic)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-001
- **Type:** token
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Caching available on Anthropic but not active.

```json
{
  "if": {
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
  ]
}
```

### URF-0092 — Cache hit rate below 60%

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-002
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** caching
- **Priority:** 70
- **Description:** Caching enabled but <60% hit rate - stable prefix changes too frequently.

```json
{
  "if": {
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
  ]
}
```

### URF-0093 — MessageBatches API not used

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-003
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** 50% batch discount available but not in use for async workloads.

```json
{
  "if": {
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
  ]
}
```

### URF-0094 — Extended thinking — verify task warrants it

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-004
- **Type:** token
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** Extended thinking active; reasoning tokens billed at full output rates.

```json
{
  "if": {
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
  ]
}
```

### URF-0095 — Opus used for tasks suited to Haiku

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-005
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Opus ($5/$25) used for classification/extraction where Haiku ($1/$5) suffices.

```json
{
  "if": {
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
  ]
}
```

### URF-0096 — Opus 4.7 new tokenizer inflates token counts

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-006
- **Type:** token
- **Provider:** anthropic
- **Severity:** info
- **Category:** model-config
- **Priority:** 30
- **Description:** Opus 4.7 tokenizer generates up to 35% more tokens for same input.

```json
{
  "if": {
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
  ]
}
```

### URF-0097 — Haiku context limit approaching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-007
- **Type:** token
- **Provider:** anthropic
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Input >160K approaching Haiku's 200K limit; requests may be truncated.

```json
{
  "if": {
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
  ]
}
```

### URF-0098 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0099 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0100 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0101 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0102 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0103 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0104 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0105 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0106 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0107 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** meta
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0108 — 70B+ model for tasks suited to 8B

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-001
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Large Llama (70B/405B) used for tasks 8B handles at 60–80% lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0109 — Full-precision model — quantization not applied

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-002
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** infrastructure
- **Priority:** 70
- **Description:** FP16/BF16 in use; 4-bit quantization reduces GPU memory 75% with minimal quality loss.

```json
{
  "if": {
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
  ]
}
```

### URF-0110 — Single-request inference — batching not used

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-003
- **Type:** token
- **Provider:** meta
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** GPU compute most efficient when batched; one-at-a-time wastes capacity.

```json
{
  "if": {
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
  ]
}
```

### URF-0111 — Speculative decoding not enabled

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-004
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** infrastructure
- **Priority:** 50
- **Description:** Speculative decoding with a small draft model reduces latency 2–3x at no quality cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0112 — Self-hosted Llama at low volume — managed API may be cheaper

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-005
- **Type:** token
- **Provider:** meta
- **Severity:** optimization
- **Category:** deployment
- **Priority:** 50
- **Description:** Low request volume; fixed GPU instance cost likely exceeds managed API pricing.

```json
{
  "if": {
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
  ]
}
```

### URF-0113 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0114 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0115 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0116 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0117 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0118 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0119 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0120 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0121 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0122 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** aws
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0123 — Bedrock Batch Inference not used

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-001
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** 50% batch discount available but real-time API used for async workloads.

```json
{
  "if": {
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
  ]
}
```

### URF-0124 — Bedrock Provisioned Throughput not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-002
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** deployment
- **Priority:** 50
- **Description:** 5K+ daily requests but provisioned throughput not in use.

```json
{
  "if": {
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
  ]
}
```

### URF-0125 — Model invocation logging not enabled

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-003
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** governance
- **Priority:** 70
- **Description:** Without CloudWatch logging, token usage is invisible and anomalies undetected.

```json
{
  "if": {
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
  ]
}
```

### URF-0126 — Cross-region inference not configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-004
- **Type:** token
- **Provider:** aws
- **Severity:** optimization
- **Category:** reliability
- **Priority:** 50
- **Description:** No cross-region inference - risks higher latency and capacity throttling.

```json
{
  "if": {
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
  ]
}
```

### URF-0127 — Bedrock Guardrails adding overhead

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-005
- **Type:** token
- **Provider:** aws
- **Severity:** info
- **Category:** cost-awareness
- **Priority:** 30
- **Description:** Guardrails active at high volume - each check adds latency and token cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0128 — Claude Opus on Bedrock for classification

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-006
- **Type:** token
- **Provider:** aws
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Claude Opus via Bedrock for classification; Haiku is 80% cheaper.

```json
{
  "if": {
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
  ]
}
```

### URF-0129 — max_tokens not set

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-001
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** output-control
- **Priority:** 100
- **Description:** No explicit max_tokens; model generates to default maximum.

```json
{
  "if": {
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
  ]
}
```

### URF-0130 — Unstructured output for structured task

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-002
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** output-control
- **Priority:** 70
- **Description:** No JSON/YAML format enforced for extraction/classification.

```json
{
  "if": {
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
  ]
}
```

### URF-0131 — Full document loaded without RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-003
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** context-management
- **Priority:** 100
- **Description:** Entire documents pasted inline; only a few passages are relevant.

```json
{
  "if": {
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
  ]
}
```

### URF-0132 — Long conversation without summarization

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-004
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** context-management
- **Priority:** 70
- **Description:** Many turns without history compression; every call re-sends full history.

```json
{
  "if": {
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
  ]
}
```

### URF-0133 — High retry rate

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-005
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Over 10% of requests are retries - missing or weak error handling.

```json
{
  "if": {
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
  ]
}
```

### URF-0134 — No model routing for high-volume app

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-006
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** All requests use the same model regardless of task complexity.

```json
{
  "if": {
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
  ]
}
```

### URF-0135 — Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-007
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API used for workloads that don't need immediate responses.

```json
{
  "if": {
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
  ]
}
```

### URF-0136 — Extended thinking on for simple tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-008
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Reasoning tokens billed at output rates but not needed for this task.

```json
{
  "if": {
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
  ]
}
```

### URF-0137 — No monthly budget configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-009
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** governance
- **Priority:** 50
- **Description:** No spend budget set; runaway usage undetected until invoice.

```json
{
  "if": {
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
  ]
}
```

### URF-0138 — Oversized system prompt without caching

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** TOK-U-010
- **Type:** token
- **Provider:** mistral
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** System prompt >1,000 tokens re-billed on every request.

```json
{
  "if": {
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
  ]
}
```

### URF-0139 — Mistral Large for tasks suited to Mistral Small

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-001
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** model-selection
- **Priority:** 70
- **Description:** Mistral Large used where Small achieves comparable results at 5–8x lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0140 — General model for code — Codestral available

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-002
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** model-selection
- **Priority:** 50
- **Description:** General Mistral model used for code; Codestral is faster, cheaper, and purpose-built.

```json
{
  "if": {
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
  ]
}
```

### URF-0141 — Mixtral context size suboptimal

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-003
- **Type:** token
- **Provider:** mistral
- **Severity:** info
- **Category:** model-config
- **Priority:** 30
- **Description:** Mixtral most efficient at 4K–16K tokens; very short or very long prompts are suboptimal.

```json
{
  "if": {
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
  ]
}
```

### URF-0142 — Mistral Batch API not used for async workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-004
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** batch-processing
- **Priority:** 70
- **Description:** Real-time API in use; Mistral Batch API offers 50% off for async workloads.

```json
{
  "if": {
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
  ]
}
```

### URF-0143 — JSON mode not used for structured output tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-005
- **Type:** token
- **Provider:** mistral
- **Severity:** optimization
- **Category:** output-control
- **Priority:** 50
- **Description:** Without JSON mode, model generates preamble before JSON payload.

```json
{
  "if": {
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
  ]
}
```

### URF-0144 — Large tool definitions not cached

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MST-006
- **Type:** token
- **Provider:** mistral
- **Severity:** warning
- **Category:** caching
- **Priority:** 70
- **Description:** Static tool/function definitions re-sent on every call - adds 500–2,000+ tokens.

```json
{
  "if": {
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
  ]
}
```

### URF-0145 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0146 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0147 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0148 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0149 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0150 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0151 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0152 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0153 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0154 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0155 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0156 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0157 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0158 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0159 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0160 — Agent system prompt not cached (AWS Bedrock)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-001
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on AWS Bedrock but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0161 — Bedrock Agents not used for managed orchestration

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-002
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent orchestration built on custom Lambda functions; Bedrock Agents provides managed action groups, session state, and execution trace natively.

```json
{
  "if": {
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
  ]
}
```

### URF-0162 — Bedrock Knowledge Bases not used for RAG

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-003
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent retrieves documents via custom vector store; Bedrock Knowledge Bases provides managed RAG with OpenSearch, Kendra, or S3 as data sources.

```json
{
  "if": {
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
  ]
}
```

### URF-0163 — Bedrock Guardrails not configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-004
- **Type:** agent
- **Provider:** aws
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent I/O bypasses content filtering; Bedrock Guardrails provides topic blocking, PII redaction, grounding, and word filters managed in console.

```json
{
  "if": {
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
  ]
}
```

### URF-0164 — Bedrock Agent Memory not enabled for stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-005
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent stores session state in custom DynamoDB tables; Bedrock Agent Memory provides managed cross-session memory with configurable retention.

```json
{
  "if": {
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
  ]
}
```

### URF-0165 — Lambda cold starts not mitigated for tool execution

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-006
- **Type:** agent
- **Provider:** aws
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Agent tools implemented as Lambda functions without provisioned concurrency - cold starts add 500ms–3s latency to the first tool call per run.

```json
{
  "if": {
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
  ]
}
```

### URF-0166 — Multi-agent collaboration not used for complex pipelines

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AWS-AGT-007
- **Type:** agent
- **Provider:** aws
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Complex workflows run as a single Bedrock Agent; Bedrock now supports native multi-agent collaboration (supervisor + subagents) without custom routing.

```json
{
  "if": {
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
  ]
}
```

### URF-0167 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0168 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0169 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0170 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0171 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0172 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0173 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0174 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0175 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0176 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0177 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0178 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0179 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0180 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0181 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0182 — Agent system prompt not cached (Google)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-001
- **Type:** agent
- **Provider:** google
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Google but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0183 — Native Google Search grounding not enabled

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-002
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** tools
- **Priority:** 70
- **Description:** Research or Q&A agent retrieves web facts via custom tools when Gemini's native grounding delivers real-time Google Search results with citations.

```json
{
  "if": {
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
  ]
}
```

### URF-0184 — Agent Development Kit (ADK) not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-003
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Multi-agent pipeline built with custom orchestration; Google's ADK provides native multi-agent coordination, evaluation, and deployment.

```json
{
  "if": {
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
  ]
}
```

### URF-0185 — 1M-token context window under-utilised for memory

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-004
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent uses a vector store for memory when Gemini 2.0 Flash's 1M-token window could hold entire session history or knowledge base inline.

```json
{
  "if": {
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
  ]
}
```

### URF-0186 — Multimodal capability not used for document agents

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-005
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Document processing agent extracts text via OCR/parsers when Gemini can process PDFs, images, audio, and video natively in one call.

```json
{
  "if": {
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
  ]
}
```

### URF-0187 — Vertex AI Agent Builder not evaluated for enterprise

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-006
- **Type:** agent
- **Provider:** google
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Enterprise agent deployment built on custom infra; Vertex AI Agent Builder offers managed scaling, IAM, data residency, and compliance controls.

```json
{
  "if": {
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
  ]
}
```

### URF-0188 — Gemini Flash not used for cheap subagent steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GOOG-AGT-007
- **Type:** agent
- **Provider:** google
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agent steps use Gemini Pro/Ultra ($3.50/$21 per MTok) when Gemini 2.0 Flash ($0.10/$0.40) handles most execution steps.

```json
{
  "if": {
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
  ]
}
```

### URF-0189 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0190 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0191 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0192 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0193 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0194 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0195 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0196 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0197 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0198 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0199 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0200 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0201 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0202 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0203 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0204 — Agent system prompt not cached (Anthropic)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-001
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Anthropic but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0205 — Extended thinking not used for planning-heavy agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-002
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Claude's extended thinking dramatically improves plan quality for research, coding, and decision-support agents - but it's disabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0206 — Computer Use API not leveraged for desktop automation

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-003
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent performs desktop/browser automation via fragile shell scripts or Selenium, when Claude's Computer Use API provides a native solution.

```json
{
  "if": {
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
  ]
}
```

### URF-0207 — Opus used for all subagent steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-004
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agent steps use Claude Opus ($5/$25 per MTok) - subagent tasks like tool parsing and summarisation can run on Haiku ($0.80/$4).

```json
{
  "if": {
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
  ]
}
```

### URF-0208 — Tool schemas not cached between agent steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-005
- **Type:** agent
- **Provider:** anthropic
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Tool JSON schemas are re-sent on every agent step - at 20 tools × ~300 tokens each, that's 6,000 tokens of repeated overhead per step.

```json
{
  "if": {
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
  ]
}
```

### URF-0209 — Streaming not enabled for interactive agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-006
- **Type:** agent
- **Provider:** anthropic
- **Severity:** optimization
- **Category:** performance
- **Priority:** 50
- **Description:** Interactive agent returns final output only - users wait the full multi-step execution time with no progress feedback.

```json
{
  "if": {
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
  ]
}
```

### URF-0210 — No audit logging for autonomous agent actions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** ANTH-AGT-007
- **Type:** agent
- **Provider:** anthropic
- **Severity:** warning
- **Category:** governance
- **Priority:** 70
- **Description:** Agent performs real-world actions (API calls, DB writes, emails) without an immutable audit log - no accountability trail.

```json
{
  "if": {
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
  ]
}
```

### URF-0211 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0212 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0213 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0214 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0215 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0216 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0217 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0218 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0219 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0220 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0221 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0222 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0223 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0224 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0225 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0226 — Agent system prompt not cached (Microsoft Azure)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-001
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Microsoft Azure but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0227 — Azure AI Agent Service not used

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-002
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Custom agent orchestration on Azure VMs/containers; Azure AI Agent Service provides fully managed execution with built-in thread/file/tool management.

```json
{
  "if": {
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
  ]
}
```

### URF-0228 — Semantic Kernel not evaluated for .NET/enterprise agents

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-003
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Enterprise agent in C#/.NET built with raw HTTP calls or custom wrappers when Semantic Kernel provides native plugin architecture and planners.

```json
{
  "if": {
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
  ]
}
```

### URF-0229 — AutoGen not evaluated for multi-agent research tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-004
- **Type:** agent
- **Provider:** microsoft
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Complex multi-agent coordination implemented from scratch; AutoGen provides battle-tested conversation patterns, group chats, and agent topologies.

```json
{
  "if": {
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
  ]
}
```

### URF-0230 — PTU not used for high-volume agent workloads

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-005
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** High-volume agent deployment billed on pay-per-token; Provisioned Throughput Units offer 2–3× better cost at sustained high QPS.

```json
{
  "if": {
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
  ]
}
```

### URF-0231 — Azure Monitor / Application Insights not integrated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-006
- **Type:** agent
- **Provider:** microsoft
- **Severity:** warning
- **Category:** observability
- **Priority:** 70
- **Description:** Agent runs produce no Azure-native telemetry - no dashboards, no alerts, no cost attribution by agent run type.

```json
{
  "if": {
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
  ]
}
```

### URF-0232 — Content Safety not applied to agent I/O

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MSFT-AGT-007
- **Type:** agent
- **Provider:** microsoft
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent inputs and outputs bypass Azure AI Content Safety - no jailbreak detection, no harmful content filtering.

```json
{
  "if": {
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
  ]
}
```

### URF-0233 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0234 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0235 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0236 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0237 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0238 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0239 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0240 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0241 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0242 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0243 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0244 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0245 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0246 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0247 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0248 — Llama Stack not used for standardised agent tooling

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-001
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent uses custom tool calling implementation; Llama Stack provides a standardised interface for tool calling, safety, memory, and eval.

```json
{
  "if": {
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
  ]
}
```

### URF-0249 — Agent not fine-tuned on task-specific data

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-002
- **Type:** agent
- **Provider:** meta
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** Generic Llama used for a specialised repetitive task - fine-tuning on domain data dramatically improves accuracy and reduces prompt length.

```json
{
  "if": {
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
  ]
}
```

### URF-0250 — Large Llama model not quantised for self-hosted deployment

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-003
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Running Llama 70B/405B in full FP16/BF16 requires 8–16 A100 GPUs; 4-bit quantisation (GGUF/GPTQ) cuts memory 4× with <5% quality loss.

```json
{
  "if": {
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
  ]
}
```

### URF-0251 — Llama Guard not applied for safety filtering

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-004
- **Type:** agent
- **Provider:** meta
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent I/O not filtered through Llama Guard - open-source safety model available at no cost that catches harmful content and jailbreaks.

```json
{
  "if": {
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
  ]
}
```

### URF-0252 — Small Llama used as orchestrator for complex tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-005
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Llama 3.2 1B/3B used as the orchestrator for complex multi-step planning - these models lack the reasoning needed for reliable plan generation.

```json
{
  "if": {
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
  ]
}
```

### URF-0253 — vLLM not used for high-throughput self-hosted serving

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** META-AGT-006
- **Type:** agent
- **Provider:** meta
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Self-hosted Llama served with naive Hugging Face inference - missing continuous batching, PagedAttention, and tensor parallelism of vLLM.

```json
{
  "if": {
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
  ]
}
```

### URF-0254 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0255 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0256 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0257 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0258 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0259 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0260 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0261 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0262 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0263 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0264 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0265 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0266 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0267 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0268 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0269 — Agent system prompt not cached (OpenAI)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-001
- **Type:** agent
- **Provider:** openai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on OpenAI but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0270 — Responses API built-in tools not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-002
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent implements custom search/code/file tools when OpenAI's Responses API provides managed web_search, code_interpreter, and file_search natively.

```json
{
  "if": {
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
  ]
}
```

### URF-0271 — parallel_tool_calls disabled

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-003
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Agent calls tools sequentially even when they are independent - GPT-4o supports parallel_tool_calls for concurrent execution.

```json
{
  "if": {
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
  ]
}
```

### URF-0272 — o-series reasoning model not used for planning

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-004
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** planning
- **Priority:** 50
- **Description:** Agent uses a standard GPT model for planning - o1/o3/o4 reasoning models produce significantly better structured plans for complex agents.

```json
{
  "if": {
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
  ]
}
```

### URF-0273 — Assistants API not used for stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-005
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Stateful agent managing threads, files, or run history with custom code when OpenAI's Assistants API handles all of this natively.

```json
{
  "if": {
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
  ]
}
```

### URF-0274 — GPT-4o used for all subagent steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-006
- **Type:** agent
- **Provider:** openai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Expensive GPT-4o ($2.50/$10 per MTok) handling simple subagent tasks where GPT-4o-mini ($0.15/$0.60) delivers equivalent quality.

```json
{
  "if": {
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
  ]
}
```

### URF-0275 — OpenAI Swarm / Agents SDK not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** OAI-AGT-007
- **Type:** agent
- **Provider:** openai
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Multi-agent system built with custom orchestration code; OpenAI's Agents SDK provides handoffs, guardrails, and tracing out of the box.

```json
{
  "if": {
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
  ]
}
```

### URF-0276 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0277 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0278 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0279 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0280 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0281 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0282 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0283 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0284 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0285 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0286 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0287 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0288 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0289 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0290 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0291 — Agent system prompt not cached (Mistral)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-001
- **Type:** agent
- **Provider:** mistral
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Mistral but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0292 — Parallel function calling not enabled

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-002
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Mistral models support parallel function calling but the agent calls tools sequentially, multiplying latency needlessly.

```json
{
  "if": {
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
  ]
}
```

### URF-0293 — Mistral Large used for all steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-003
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Mistral Large ($2/$6 per MTok) used for simple subagent tasks where Ministral 3B ($0.04/$0.04) or Mistral Small suffices.

```json
{
  "if": {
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
  ]
}
```

### URF-0294 — Mistral Agents API not evaluated

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-004
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** orchestration
- **Priority:** 50
- **Description:** Agent state management built with custom code; Mistral Agents API (beta) provides managed conversations, tool calling, and handoffs.

```json
{
  "if": {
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
  ]
}
```

### URF-0295 — Mixtral 8x22B not considered for high-throughput agents

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-005
- **Type:** agent
- **Provider:** mistral
- **Severity:** optimization
- **Category:** model-config
- **Priority:** 50
- **Description:** High-throughput agent workload on dense models; Mixtral MoE architecture provides better token throughput at lower cost for latency-sensitive agents.

```json
{
  "if": {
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
  ]
}
```

### URF-0296 — No structured output enforced for tool responses

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** MIST-AGT-006
- **Type:** agent
- **Provider:** mistral
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool response parsing is done with fragile string matching; Mistral supports JSON mode and structured output for reliable tool integration.

```json
{
  "if": {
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
  ]
}
```

### URF-0297 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0298 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0299 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0300 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0301 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0302 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0303 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0304 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0305 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0306 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0307 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0308 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0309 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0310 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0311 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0312 — Agent system prompt not cached (Cohere)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-001
- **Type:** agent
- **Provider:** cohere
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Cohere but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0313 — Rerank API not used for tool selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-002
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent selects tools via LLM reasoning alone; Cohere's Rerank API can re-score tool candidates semantically for higher selection accuracy.

```json
{
  "if": {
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
  ]
}
```

### URF-0314 — Grounded generation not enabled for factual tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-003
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** quality
- **Priority:** 70
- **Description:** Command R+ supports grounded generation with document citations - disabling it means factual claims lack attribution and are harder to verify.

```json
{
  "if": {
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
  ]
}
```

### URF-0315 — Connectors API not used for live data integration

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-004
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Agent fetches live data via custom tool wrappers; Cohere's Connectors API integrates data sources directly into the generation pipeline.

```json
{
  "if": {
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
  ]
}
```

### URF-0316 — Command R used when Command R+ needed for complex tool use

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-005
- **Type:** agent
- **Provider:** cohere
- **Severity:** warning
- **Category:** model-config
- **Priority:** 70
- **Description:** Complex multi-tool agent using Command R - Command R+ has significantly stronger multi-step tool calling and reasoning capabilities.

```json
{
  "if": {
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
  ]
}
```

### URF-0317 — Cohere Embed not used for semantic memory retrieval

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** COH-AGT-006
- **Type:** agent
- **Provider:** cohere
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent memory retrieval uses keyword search or basic similarity; Cohere's Embed v3 models deliver state-of-the-art semantic recall.

```json
{
  "if": {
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
  ]
}
```

### URF-0318 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0319 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0320 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0321 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0322 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0323 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0324 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0325 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0326 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0327 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0328 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0329 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0330 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0331 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0332 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0333 — Agent system prompt not cached (xAI)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-001
- **Type:** agent
- **Provider:** xai
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on xAI but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0334 — Real-time X data not leveraged for social/market agents

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-002
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** tools
- **Priority:** 70
- **Description:** Agent uses third-party social media APIs when Grok natively accesses real-time X posts, trends, and sentiment with no additional API setup.

```json
{
  "if": {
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
  ]
}
```

### URF-0335 — Live web search not enabled for research agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-003
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Research agent uses a custom search tool; Grok's built-in live search provides real-time web results without additional API calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0336 — Grok 3 Mini not used for cheap intermediate steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-004
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All steps use Grok 3 (large); Grok 3 Mini provides the same reasoning capability at a fraction of the cost for simple subagent tasks.

```json
{
  "if": {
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
  ]
}
```

### URF-0337 — DeepSearch not used for comprehensive research tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-005
- **Type:** agent
- **Provider:** xai
- **Severity:** optimization
- **Category:** tools
- **Priority:** 50
- **Description:** Research agent builds custom web crawl + synthesis pipelines; Grok's DeepSearch provides deep multi-source research synthesis natively.

```json
{
  "if": {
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
  ]
}
```

### URF-0338 — Structured output not enforced for tool responses

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** XAI-AGT-006
- **Type:** agent
- **Provider:** xai
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool results parsed with fragile regex from Grok free-form text; Grok supports JSON mode for reliable structured tool output.

```json
{
  "if": {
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
  ]
}
```

### URF-0339 — No maximum iteration limit

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-001
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** reliability
- **Priority:** 100
- **Description:** Agent has no max_iterations cap - a stuck tool loop can run indefinitely, consuming unlimited tokens and budget.

```json
{
  "if": {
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
  ]
}
```

### URF-0340 — No per-run token budget

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-002
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** No token_budget_per_run configured; a single agent run can exhaust your entire monthly budget on pathological inputs.

```json
{
  "if": {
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
  ]
}
```

### URF-0341 — No observability / tracing

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-003
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** observability
- **Priority:** 100
- **Description:** Agent runs produce no traces or structured logs - impossible to debug failures, measure latency, or audit decisions.

```json
{
  "if": {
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
  ]
}
```

### URF-0342 — No guardrails configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-004
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** safety
- **Priority:** 100
- **Description:** Agent has no input/output safety filters - vulnerable to prompt injection, data exfiltration, and policy violations.

```json
{
  "if": {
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
  ]
}
```

### URF-0343 — Tool list too large for reliable selection

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-005
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** tool-management
- **Priority:** 70
- **Description:** Agent has >20 tools - LLM tool selection accuracy degrades significantly above this threshold, causing wrong-tool calls and retries.

```json
{
  "if": {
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
  ]
}
```

### URF-0344 — No tool call timeout

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-006
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Tool calls have no timeout - a hanging external API blocks the entire agent run and holds open LLM context.

```json
{
  "if": {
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
  ]
}
```

### URF-0345 — No memory for multi-turn or stateful agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-007
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** memory
- **Priority:** 70
- **Description:** Agent that handles multi-turn workflows has no memory - each run starts from scratch, losing context and requiring repeated tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0346 — No planning for complex multi-step tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-008
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** planning
- **Priority:** 70
- **Description:** Agent jumps straight to tool use without generating a plan - leads to inefficient paths, backtracking, and wasted tool calls.

```json
{
  "if": {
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
  ]
}
```

### URF-0347 — No reflection / self-critique loop

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-009
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** quality
- **Priority:** 50
- **Description:** Agent outputs are not self-evaluated before delivery - errors and hallucinations pass through unchecked.

```json
{
  "if": {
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
  ]
}
```

### URF-0348 — Sequential tool execution for parallelisable tasks

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-010
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Tools are called one-at-a-time when many could run in parallel, multiplying latency linearly with the number of tools called.

```json
{
  "if": {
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
  ]
}
```

### URF-0349 — No checkpoint / resume capability

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-011
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Long-running agent has no checkpoint - any failure restarts the entire run, wasting all tokens and tool calls from the interrupted session.

```json
{
  "if": {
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
  ]
}
```

### URF-0350 — No fallback model configured

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-012
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** Agent has a single model with no fallback - provider outages or rate-limit surges cause 100% failure with no graceful degradation.

```json
{
  "if": {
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
  ]
}
```

### URF-0351 — No model routing for hierarchical agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-013
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All agents in a multi-agent system use the same expensive model - simple subagent tasks don't need flagship model capability.

```json
{
  "if": {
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
  ]
}
```

### URF-0352 — No human-in-the-loop for high-stakes decisions

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-014
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Agent autonomously executes high-impact actions (code deployment, payments, data deletion) without human approval.

```json
{
  "if": {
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
  ]
}
```

### URF-0353 — Memory not compressed for long-running agent

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** AGT-U-015
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** memory
- **Priority:** 50
- **Description:** Agent accumulates raw message history without compression - context window fills up, causing truncation or 400 errors.

```json
{
  "if": {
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
  ]
}
```

### URF-0354 — Agent system prompt not cached (Groq)

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-001
- **Type:** agent
- **Provider:** groq
- **Severity:** critical
- **Category:** caching
- **Priority:** 100
- **Description:** Agent tool definitions and system prompt repeat on every step - caching available on Groq but not enabled.

```json
{
  "if": {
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
  ]
}
```

### URF-0355 — Large model used for latency-insensitive batch steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-002
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** Groq's value proposition is ultra-low latency - using it for async batch steps wastes the premium pricing vs. standard cloud inference.

```json
{
  "if": {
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
  ]
}
```

### URF-0356 — Groq rate limits not accounted for in agent design

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-003
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** reliability
- **Priority:** 70
- **Description:** High-throughput agent may hit Groq's requests-per-minute limits causing agent failures - Groq has stricter rate limits than cloud providers.

```json
{
  "if": {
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
  ]
}
```

### URF-0357 — Llama 3.1 8B not used for cheap fast subagent steps

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-004
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** cost
- **Priority:** 70
- **Description:** All Groq steps use Llama 3.3 70B ($0.59/$0.79 per MTok); Llama 3.1 8B on Groq ($0.05/$0.08) handles many subagent tasks at 10× lower cost.

```json
{
  "if": {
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
  ]
}
```

### URF-0358 — Groq not positioned as latency-critical path only

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-005
- **Type:** agent
- **Provider:** groq
- **Severity:** optimization
- **Category:** cost
- **Priority:** 50
- **Description:** Groq's LPU advantage is latency, not throughput pricing - routing all traffic through Groq including non-latency-critical steps overspends.

```json
{
  "if": {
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
  ]
}
```

### URF-0359 — Streaming not used for real-time agent output

- **Source Catalog:** Token+Agent RuleEngine Catalog
- **Source Rule ID:** GROQ-AGT-006
- **Type:** agent
- **Provider:** groq
- **Severity:** warning
- **Category:** performance
- **Priority:** 70
- **Description:** Groq's main advantage is time-to-first-token - not streaming negates this benefit, making users wait for full response before seeing output.

```json
{
  "if": {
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
  ]
}
```

### URF-0360 — Enterprise Agentic Automation Optimization Rule 001

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-001
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 100
- **Description:** Universal enterprise automation governance rule 001 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0361 — Enterprise Agentic Automation Optimization Rule 002

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-002
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 99
- **Description:** Universal enterprise automation governance rule 002 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0362 — Enterprise Agentic Automation Optimization Rule 003

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-003
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 99
- **Description:** Universal enterprise automation governance rule 003 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0363 — Enterprise Agentic Automation Optimization Rule 004

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-004
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 98
- **Description:** Universal enterprise automation governance rule 004 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0364 — Enterprise Agentic Automation Optimization Rule 005

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-005
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 98
- **Description:** Universal enterprise automation governance rule 005 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0365 — Enterprise Agentic Automation Optimization Rule 006

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-006
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 97
- **Description:** Universal enterprise automation governance rule 006 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0366 — Enterprise Agentic Automation Optimization Rule 007

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-007
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 97
- **Description:** Universal enterprise automation governance rule 007 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0367 — Enterprise Agentic Automation Optimization Rule 008

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-008
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 96
- **Description:** Universal enterprise automation governance rule 008 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0368 — Enterprise Agentic Automation Optimization Rule 009

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-009
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 96
- **Description:** Universal enterprise automation governance rule 009 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0369 — Enterprise Agentic Automation Optimization Rule 010

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-010
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Universal enterprise automation governance rule 010 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0370 — Enterprise Agentic Automation Optimization Rule 011

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-011
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 95
- **Description:** Universal enterprise automation governance rule 011 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0371 — Enterprise Agentic Automation Optimization Rule 012

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-012
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 94
- **Description:** Universal enterprise automation governance rule 012 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0372 — Enterprise Agentic Automation Optimization Rule 013

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-013
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 94
- **Description:** Universal enterprise automation governance rule 013 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0373 — Enterprise Agentic Automation Optimization Rule 014

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-014
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 93
- **Description:** Universal enterprise automation governance rule 014 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0374 — Enterprise Agentic Automation Optimization Rule 015

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-015
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** governance
- **Priority:** 93
- **Description:** Universal enterprise automation governance rule 015 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0375 — Enterprise Agentic Automation Optimization Rule 016

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-016
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 92
- **Description:** Universal enterprise automation governance rule 016 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0376 — Enterprise Agentic Automation Optimization Rule 017

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-017
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 92
- **Description:** Universal enterprise automation governance rule 017 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0377 — Enterprise Agentic Automation Optimization Rule 018

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-018
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 91
- **Description:** Universal enterprise automation governance rule 018 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0378 — Enterprise Agentic Automation Optimization Rule 019

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-019
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 91
- **Description:** Universal enterprise automation governance rule 019 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0379 — Enterprise Agentic Automation Optimization Rule 020

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-020
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** critical
- **Category:** cost-control
- **Priority:** 90
- **Description:** Universal enterprise automation governance rule 020 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0380 — Enterprise Agentic Automation Optimization Rule 021

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-021
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 90
- **Description:** Universal enterprise automation governance rule 021 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0381 — Enterprise Agentic Automation Optimization Rule 022

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-022
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 89
- **Description:** Universal enterprise automation governance rule 022 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0382 — Enterprise Agentic Automation Optimization Rule 023

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-023
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 89
- **Description:** Universal enterprise automation governance rule 023 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0383 — Enterprise Agentic Automation Optimization Rule 024

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-024
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 88
- **Description:** Universal enterprise automation governance rule 024 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0384 — Enterprise Agentic Automation Optimization Rule 025

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-025
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 88
- **Description:** Universal enterprise automation governance rule 025 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0385 — Enterprise Agentic Automation Optimization Rule 026

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-026
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 87
- **Description:** Universal enterprise automation governance rule 026 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0386 — Enterprise Agentic Automation Optimization Rule 027

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-027
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 87
- **Description:** Universal enterprise automation governance rule 027 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0387 — Enterprise Agentic Automation Optimization Rule 028

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-028
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 86
- **Description:** Universal enterprise automation governance rule 028 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0388 — Enterprise Agentic Automation Optimization Rule 029

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-029
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 86
- **Description:** Universal enterprise automation governance rule 029 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0389 — Enterprise Agentic Automation Optimization Rule 030

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-030
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** cost-control
- **Priority:** 85
- **Description:** Universal enterprise automation governance rule 030 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0390 — Enterprise Agentic Automation Optimization Rule 031

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-031
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 85
- **Description:** Universal enterprise automation governance rule 031 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0391 — Enterprise Agentic Automation Optimization Rule 032

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-032
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 84
- **Description:** Universal enterprise automation governance rule 032 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0392 — Enterprise Agentic Automation Optimization Rule 033

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-033
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 84
- **Description:** Universal enterprise automation governance rule 033 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0393 — Enterprise Agentic Automation Optimization Rule 034

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-034
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 83
- **Description:** Universal enterprise automation governance rule 034 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0394 — Enterprise Agentic Automation Optimization Rule 035

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-035
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 83
- **Description:** Universal enterprise automation governance rule 035 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0395 — Enterprise Agentic Automation Optimization Rule 036

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-036
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 82
- **Description:** Universal enterprise automation governance rule 036 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0396 — Enterprise Agentic Automation Optimization Rule 037

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-037
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 82
- **Description:** Universal enterprise automation governance rule 037 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0397 — Enterprise Agentic Automation Optimization Rule 038

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-038
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 81
- **Description:** Universal enterprise automation governance rule 038 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0398 — Enterprise Agentic Automation Optimization Rule 039

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-039
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 81
- **Description:** Universal enterprise automation governance rule 039 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0399 — Enterprise Agentic Automation Optimization Rule 040

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-040
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 80
- **Description:** Universal enterprise automation governance rule 040 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0400 — Enterprise Agentic Automation Optimization Rule 041

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-041
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 80
- **Description:** Universal enterprise automation governance rule 041 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0401 — Enterprise Agentic Automation Optimization Rule 042

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-042
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 79
- **Description:** Universal enterprise automation governance rule 042 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0402 — Enterprise Agentic Automation Optimization Rule 043

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-043
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 79
- **Description:** Universal enterprise automation governance rule 043 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0403 — Enterprise Agentic Automation Optimization Rule 044

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-044
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 78
- **Description:** Universal enterprise automation governance rule 044 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0404 — Enterprise Agentic Automation Optimization Rule 045

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-045
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** reliability
- **Priority:** 78
- **Description:** Universal enterprise automation governance rule 045 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0405 — Enterprise Agentic Automation Optimization Rule 046

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-046
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 77
- **Description:** Universal enterprise automation governance rule 046 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0406 — Enterprise Agentic Automation Optimization Rule 047

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-047
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 77
- **Description:** Universal enterprise automation governance rule 047 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0407 — Enterprise Agentic Automation Optimization Rule 048

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-048
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 76
- **Description:** Universal enterprise automation governance rule 048 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0408 — Enterprise Agentic Automation Optimization Rule 049

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-049
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 76
- **Description:** Universal enterprise automation governance rule 049 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0409 — Enterprise Agentic Automation Optimization Rule 050

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-050
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 75
- **Description:** Universal enterprise automation governance rule 050 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0410 — Enterprise Agentic Automation Optimization Rule 051

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-051
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 75
- **Description:** Universal enterprise automation governance rule 051 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0411 — Enterprise Agentic Automation Optimization Rule 052

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-052
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 74
- **Description:** Universal enterprise automation governance rule 052 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0412 — Enterprise Agentic Automation Optimization Rule 053

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-053
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 74
- **Description:** Universal enterprise automation governance rule 053 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0413 — Enterprise Agentic Automation Optimization Rule 054

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-054
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 73
- **Description:** Universal enterprise automation governance rule 054 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0414 — Enterprise Agentic Automation Optimization Rule 055

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-055
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 73
- **Description:** Universal enterprise automation governance rule 055 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0415 — Enterprise Agentic Automation Optimization Rule 056

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-056
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 72
- **Description:** Universal enterprise automation governance rule 056 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0416 — Enterprise Agentic Automation Optimization Rule 057

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-057
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 72
- **Description:** Universal enterprise automation governance rule 057 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0417 — Enterprise Agentic Automation Optimization Rule 058

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-058
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 71
- **Description:** Universal enterprise automation governance rule 058 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0418 — Enterprise Agentic Automation Optimization Rule 059

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-059
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 71
- **Description:** Universal enterprise automation governance rule 059 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0419 — Enterprise Agentic Automation Optimization Rule 060

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-060
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** agent-orchestration
- **Priority:** 70
- **Description:** Universal enterprise automation governance rule 060 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0420 — Enterprise Agentic Automation Optimization Rule 061

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-061
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 70
- **Description:** Universal enterprise automation governance rule 061 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0421 — Enterprise Agentic Automation Optimization Rule 062

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-062
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 69
- **Description:** Universal enterprise automation governance rule 062 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0422 — Enterprise Agentic Automation Optimization Rule 063

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-063
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 69
- **Description:** Universal enterprise automation governance rule 063 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0423 — Enterprise Agentic Automation Optimization Rule 064

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-064
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 68
- **Description:** Universal enterprise automation governance rule 064 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0424 — Enterprise Agentic Automation Optimization Rule 065

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-065
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 68
- **Description:** Universal enterprise automation governance rule 065 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0425 — Enterprise Agentic Automation Optimization Rule 066

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-066
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 67
- **Description:** Universal enterprise automation governance rule 066 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0426 — Enterprise Agentic Automation Optimization Rule 067

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-067
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 67
- **Description:** Universal enterprise automation governance rule 067 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0427 — Enterprise Agentic Automation Optimization Rule 068

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-068
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 66
- **Description:** Universal enterprise automation governance rule 068 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0428 — Enterprise Agentic Automation Optimization Rule 069

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-069
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 66
- **Description:** Universal enterprise automation governance rule 069 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0429 — Enterprise Agentic Automation Optimization Rule 070

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-070
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** warning
- **Category:** safety
- **Priority:** 65
- **Description:** Universal enterprise automation governance rule 070 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0430 — Enterprise Agentic Automation Optimization Rule 071

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-071
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 65
- **Description:** Universal enterprise automation governance rule 071 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0431 — Enterprise Agentic Automation Optimization Rule 072

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-072
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 64
- **Description:** Universal enterprise automation governance rule 072 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0432 — Enterprise Agentic Automation Optimization Rule 073

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-073
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 64
- **Description:** Universal enterprise automation governance rule 073 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0433 — Enterprise Agentic Automation Optimization Rule 074

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-074
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 63
- **Description:** Universal enterprise automation governance rule 074 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0434 — Enterprise Agentic Automation Optimization Rule 075

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-075
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** safety
- **Priority:** 63
- **Description:** Universal enterprise automation governance rule 075 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0435 — Enterprise Agentic Automation Optimization Rule 076

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-076
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 62
- **Description:** Universal enterprise automation governance rule 076 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0436 — Enterprise Agentic Automation Optimization Rule 077

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-077
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 62
- **Description:** Universal enterprise automation governance rule 077 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0437 — Enterprise Agentic Automation Optimization Rule 078

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-078
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 61
- **Description:** Universal enterprise automation governance rule 078 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0438 — Enterprise Agentic Automation Optimization Rule 079

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-079
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 61
- **Description:** Universal enterprise automation governance rule 079 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0439 — Enterprise Agentic Automation Optimization Rule 080

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-080
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 60
- **Description:** Universal enterprise automation governance rule 080 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0440 — Enterprise Agentic Automation Optimization Rule 081

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-081
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 60
- **Description:** Universal enterprise automation governance rule 081 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0441 — Enterprise Agentic Automation Optimization Rule 082

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-082
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 59
- **Description:** Universal enterprise automation governance rule 082 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0442 — Enterprise Agentic Automation Optimization Rule 083

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-083
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 59
- **Description:** Universal enterprise automation governance rule 083 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0443 — Enterprise Agentic Automation Optimization Rule 084

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-084
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 58
- **Description:** Universal enterprise automation governance rule 084 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0444 — Enterprise Agentic Automation Optimization Rule 085

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-085
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 58
- **Description:** Universal enterprise automation governance rule 085 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0445 — Enterprise Agentic Automation Optimization Rule 086

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-086
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 57
- **Description:** Universal enterprise automation governance rule 086 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0446 — Enterprise Agentic Automation Optimization Rule 087

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-087
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 57
- **Description:** Universal enterprise automation governance rule 087 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0447 — Enterprise Agentic Automation Optimization Rule 088

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-088
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 56
- **Description:** Universal enterprise automation governance rule 088 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0448 — Enterprise Agentic Automation Optimization Rule 089

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-089
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 56
- **Description:** Universal enterprise automation governance rule 089 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0449 — Enterprise Agentic Automation Optimization Rule 090

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-090
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** performance
- **Priority:** 55
- **Description:** Universal enterprise automation governance rule 090 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0450 — Enterprise Agentic Automation Optimization Rule 091

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-091
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 55
- **Description:** Universal enterprise automation governance rule 091 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0451 — Enterprise Agentic Automation Optimization Rule 092

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-092
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 54
- **Description:** Universal enterprise automation governance rule 092 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0452 — Enterprise Agentic Automation Optimization Rule 093

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-093
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 54
- **Description:** Universal enterprise automation governance rule 093 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0453 — Enterprise Agentic Automation Optimization Rule 094

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-094
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 53
- **Description:** Universal enterprise automation governance rule 094 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0454 — Enterprise Agentic Automation Optimization Rule 095

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-095
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 53
- **Description:** Universal enterprise automation governance rule 095 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0455 — Enterprise Agentic Automation Optimization Rule 096

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-096
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 52
- **Description:** Universal enterprise automation governance rule 096 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0456 — Enterprise Agentic Automation Optimization Rule 097

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-097
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 52
- **Description:** Universal enterprise automation governance rule 097 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0457 — Enterprise Agentic Automation Optimization Rule 098

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-098
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 51
- **Description:** Universal enterprise automation governance rule 098 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0458 — Enterprise Agentic Automation Optimization Rule 099

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-099
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 51
- **Description:** Universal enterprise automation governance rule 099 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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

### URF-0459 — Enterprise Agentic Automation Optimization Rule 100

- **Source Catalog:** 100 Enterprise Agentic Automation Rules
- **Source Rule ID:** EAUTO-100
- **Type:** enterprise-automation
- **Provider:** universal
- **Severity:** optimization
- **Category:** continuous-improvement
- **Priority:** 50
- **Description:** Universal enterprise automation governance rule 100 for optimizing AI agent workflows, orchestration, safety, cost, reliability, and real-time decision quality.

```json
{
  "if": {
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
  },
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
