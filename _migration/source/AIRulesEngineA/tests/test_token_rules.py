"""Tests for token rule sets across all 9 providers.
Run: cd /Users/josekurian/AIRulesEngine && python -m pytest tests/ -v
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from rules_engine.rulesets.token import TokenRuleSetRegistry, TokenUsageContext, ApplicationType


def ctx(**kw) -> TokenUsageContext:
    defaults = dict(
        input_tokens=1000, output_tokens=500, system_prompt_tokens=200,
        context_window_size=128_000, prompt_caching_enabled=True,
        max_tokens_set=True, batch_processing=False,
        full_document_in_context=False, rag_enabled=False,
        extended_thinking=False, daily_requests=100,
        retry_rate=0.0, model_routing_enabled=True,
        monthly_budget_usd=1000.0, application_type=ApplicationType.CHATBOT,
    )
    defaults.update(kw)
    return TokenUsageContext(**defaults)


# ── Universal rules ───────────────────────────────────────────────────────────

def _base_result(c):
    from rules_engine.rulesets.token.base import BaseTokenRuleSet
    class _B(BaseTokenRuleSet):
        ruleset_id = "token-base-test2"
        ruleset_name = "Base Test2"
    return _B().evaluate(c)


def test_max_tokens_not_set_fires():
    ids = [v.rule_id for v in _base_result(ctx(max_tokens_set=False)).violations]
    assert "TOK-U-001" in ids


def test_max_tokens_set_passes():
    ids = [v.rule_id for v in _base_result(ctx(max_tokens_set=True)).violations]
    assert "TOK-U-001" not in ids


def test_full_doc_without_rag_fires():
    ids = [v.rule_id for v in _base_result(ctx(full_document_in_context=True, rag_enabled=False)).violations]
    assert "TOK-U-003" in ids


def test_full_doc_with_rag_passes():
    ids = [v.rule_id for v in _base_result(ctx(full_document_in_context=True, rag_enabled=True)).violations]
    assert "TOK-U-003" not in ids


def test_oversized_prompt_without_cache_fires():
    ids = [v.rule_id for v in _base_result(ctx(system_prompt_tokens=1500, prompt_caching_enabled=False)).violations]
    assert "TOK-U-010" in ids


def test_long_conversation_fires():
    ids = [v.rule_id for v in _base_result(ctx(conversation_turns=15, application_type=ApplicationType.CHATBOT)).violations]
    assert "TOK-U-004" in ids


def test_high_retry_rate_fires():
    ids = [v.rule_id for v in _base_result(ctx(retry_rate=0.15)).violations]
    assert "TOK-U-005" in ids


# ── Anthropic ─────────────────────────────────────────────────────────────────

def test_anthropic_caching_not_enabled():
    rs = TokenRuleSetRegistry.get("anthropic")
    ids = [v.rule_id for v in rs.evaluate(ctx(prompt_caching_enabled=False)).violations]
    assert "ANTH-001" in ids


def test_anthropic_opus_for_classification():
    rs = TokenRuleSetRegistry.get("anthropic")
    ids = [v.rule_id for v in rs.evaluate(ctx(model="claude-opus-4-6", application_type=ApplicationType.CLASSIFICATION)).violations]
    assert "ANTH-005" in ids


def test_anthropic_haiku_context_limit():
    rs = TokenRuleSetRegistry.get("anthropic")
    ids = [v.rule_id for v in rs.evaluate(ctx(model="claude-haiku-4-5", input_tokens=170_000)).violations]
    assert "ANTH-007" in ids


# ── OpenAI ────────────────────────────────────────────────────────────────────

def test_openai_long_context_surcharge():
    rs = TokenRuleSetRegistry.get("openai")
    ids = [v.rule_id for v in rs.evaluate(ctx(input_tokens=300_000)).violations]
    assert "OAI-001" in ids


def test_openai_gpt55_for_classification():
    rs = TokenRuleSetRegistry.get("openai")
    ids = [v.rule_id for v in rs.evaluate(ctx(model="gpt-5.5", application_type=ApplicationType.CLASSIFICATION)).violations]
    assert "OAI-004" in ids


def test_openai_o_series_for_chatbot():
    rs = TokenRuleSetRegistry.get("openai")
    ids = [v.rule_id for v in rs.evaluate(ctx(model="o1-preview", application_type=ApplicationType.CHATBOT)).violations]
    assert "OAI-007" in ids


# ── Google ────────────────────────────────────────────────────────────────────

def test_google_long_context_surcharge():
    rs = TokenRuleSetRegistry.get("google")
    ids = [v.rule_id for v in rs.evaluate(ctx(input_tokens=250_000)).violations]
    assert "GGL-001" in ids


def test_google_pro_for_classification():
    rs = TokenRuleSetRegistry.get("google")
    ids = [v.rule_id for v in rs.evaluate(ctx(model="gemini-3-pro", application_type=ApplicationType.CLASSIFICATION)).violations]
    assert "GGL-004" in ids


# ── All providers ─────────────────────────────────────────────────────────────

def test_all_rulesets_load():
    for rs in TokenRuleSetRegistry.all():
        assert len(rs.rules) > 0, f"{rs.ruleset_id} has no rules"


def test_all_have_unique_ids():
    ids = [rs.ruleset_id for rs in TokenRuleSetRegistry.all()]
    assert len(ids) == len(set(ids))


def test_evaluate_empty_context_no_crash():
    for rs in TokenRuleSetRegistry.all():
        result = rs.evaluate(TokenUsageContext())
        assert result is not None
        assert isinstance(result.score, float)


def test_catalog_lists_all_providers():
    catalog = TokenRuleSetRegistry.catalog()
    for p in ["anthropic", "openai", "google", "microsoft", "aws", "cohere", "xai", "meta", "mistral"]:
        assert p in catalog
