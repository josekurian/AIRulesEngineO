"""
Basic usage — evaluate a single provider's token rule set.

Run:
    python examples/basic_usage.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rules_engine import RulesEngine
from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType


def main() -> None:
    # ── 1. Describe the current usage context ──────────────────────────────
    ctx = TokenUsageContext(
        provider="anthropic",
        model="claude-opus-4-6",
        input_tokens=8_000,
        output_tokens=3_000,
        system_prompt_tokens=2_500,   # large system prompt
        conversation_turns=15,         # long conversation
        context_window_size=1_000_000,
        prompt_caching_enabled=False,  # not yet enabled → triggers ANTH-001
        cache_hit_rate=0.0,
        batch_processing=False,
        extended_thinking=False,
        full_document_in_context=True, # full docs pasted → triggers TOK-U-003
        rag_enabled=False,
        max_tokens_set=False,          # not set → triggers TOK-U-001
        structured_output=False,
        application_type=ApplicationType.CHATBOT,
        daily_requests=50_000,
        monthly_budget_usd=2_500.0,
        retry_rate=0.12,               # 12% retry rate → triggers TOK-U-005
    )

    # ── 2. Get the Anthropic rule set and evaluate ─────────────────────────
    ruleset = TokenRuleSetRegistry.get("anthropic")
    result = ruleset.evaluate(ctx)

    # ── 3. Print the full report ──────────────────────────────────────────
    print(result.summary())
    print(f"\nOverall score: {result.score}/100")
    print(f"Critical violations: {len(result.critical_violations)}")
    print(f"Rules passed: {result.passed_count}/{result.total_count}")


if __name__ == "__main__":
    main()
