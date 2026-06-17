"""
Multi-provider evaluation — run all provider token rule sets against the same context
and rank them by optimization score.

Run:
    python examples/multi_provider.py
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from rules_engine import RulesEngine
from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType


def main() -> None:
    # Shared context: a RAG pipeline not yet optimized
    ctx = TokenUsageContext(
        provider="",               # will be evaluated by all providers
        model="",
        input_tokens=15_000,
        output_tokens=2_000,
        system_prompt_tokens=3_000,
        conversation_turns=0,
        context_window_size=128_000,
        prompt_caching_enabled=False,
        batch_processing=False,
        full_document_in_context=True,
        rag_enabled=False,
        max_tokens_set=True,
        max_tokens_value=512,
        structured_output=True,
        application_type=ApplicationType.RAG,
        daily_requests=20_000,
        monthly_budget_usd=5_000.0,
        retry_rate=0.08,
        model_routing_enabled=False,
    )

    # ── Evaluate all providers ────────────────────────────────────────────
    engine = RulesEngine(name="all-providers-token-audit")
    for rs in TokenRuleSetRegistry.all():
        engine.register_ruleset(rs)

    report = engine.evaluate(ctx, context_label="RAG pipeline audit — all providers")
    print(report.summary())

    # ── Ranking ───────────────────────────────────────────────────────────
    print("\n📊 Provider Optimization Scores (descending):\n")
    ranked = sorted(report.results, key=lambda r: r.score, reverse=True)
    for i, r in enumerate(ranked, 1):
        bar = "█" * int(r.score / 5) + "░" * (20 - int(r.score / 5))
        print(f"  {i}. {r.ruleset_name:<45} {bar}  {r.score:>5.1f}/100")


if __name__ == "__main__":
    main()
