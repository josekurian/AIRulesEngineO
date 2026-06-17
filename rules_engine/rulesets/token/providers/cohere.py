"""
CohereTokenRuleSet — token optimization rules for Cohere models.

Covers: Command R, Command R+, Embed, Rerank
Key features:
  - Native RAG support via connectors and document grounding
  - Rerank API: efficiently re-scores retrieved documents before generation
  - Embed API: high-quality embeddings for semantic search
  - Trials available; production requires enterprise agreements
  - Command R+ designed for complex RAG, multi-step reasoning
  - Command R optimized for cost-efficient RAG at scale
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class CohereTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules for Cohere Command/Embed/Rerank models."""

    ruleset_id = "token-cohere"
    ruleset_name = "Cohere — Token Optimization"
    provider = "cohere"
    metadata = {
        "version": "1.0.0",
        "docs": "https://docs.cohere.com/",
        "pricing_ref": "https://cohere.com/pricing",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Rerank before generate ───────────────────────────────────────
            Rule(
                id="COH-001",
                name="Rerank API not used before generation in RAG pipeline",
                description=(
                    "A RAG pipeline is in use but the Cohere Rerank API is not applied "
                    "before generation. Without reranking, large numbers of retrieved "
                    "documents are sent to the generation model, inflating input tokens."
                ),
                severity=Severity.WARNING,
                category="rag",
                condition=lambda ctx: (
                    ctx.rag_enabled
                    and ctx.application_type == ApplicationType.RAG
                    and not ctx.metadata.get("rerank_enabled")
                    and ctx.input_tokens > 4000
                ),
                action=RuleAction(
                    recommendation=(
                        "Add a Cohere Rerank step between retrieval and generation. "
                        "Rerank the top-20 retrieved documents → keep only top-3 for generation. "
                        "This reduces generation input tokens by 85%."
                    ),
                    estimated_savings="50–85% on RAG generation input tokens",
                    implementation_hint=(
                        "results = co.rerank(\n"
                        "    model='rerank-english-v3.0',\n"
                        "    query=query, documents=retrieved_docs, top_n=3\n"
                        ")\n"
                        "# Use only results.results[:3] for generation"
                    ),
                    documentation_url="https://docs.cohere.com/docs/rerank-2",
                ),
                tags=["rag", "rerank", "cohere"],
            ),
            # ── Command R vs R+ selection ────────────────────────────────────
            Rule(
                id="COH-002",
                name="Command R+ used for standard RAG — Command R may suffice",
                description=(
                    "Command R+ is in use for RAG. Command R is optimized specifically "
                    "for RAG at significantly lower cost, with near-identical accuracy "
                    "for most retrieval-augmented tasks."
                ),
                severity=Severity.OPTIMIZATION,
                category="model-selection",
                condition=lambda ctx: (
                    "r+" in ctx.model.lower() or "command-r-plus" in ctx.model.lower()
                    and ctx.application_type == ApplicationType.RAG
                ),
                action=RuleAction(
                    recommendation=(
                        "A/B test Command R vs Command R+ for your RAG workload. "
                        "Command R is purpose-built for RAG at lower cost."
                    ),
                    estimated_savings="Typically 40–60% by switching from R+ to R for RAG",
                    implementation_hint='model="command-r"',
                ),
                tags=["model-selection", "rag", "cohere"],
            ),
            # ── Native connector vs manual RAG ───────────────────────────────
            Rule(
                id="COH-003",
                name="Manual document injection when Cohere Connectors could be used",
                description=(
                    "Documents are manually inserted into the prompt context. "
                    "Cohere's native connector API handles document grounding more "
                    "efficiently, reducing manual token overhead."
                ),
                severity=Severity.OPTIMIZATION,
                category="rag",
                condition=lambda ctx: (
                    ctx.full_document_in_context
                    and ctx.application_type == ApplicationType.RAG
                    and not ctx.metadata.get("connectors_enabled")
                ),
                action=RuleAction(
                    recommendation=(
                        "Use Cohere's built-in document connectors or the documents parameter "
                        "in the Chat API instead of manually injecting document text."
                    ),
                    estimated_savings="10–30% by letting Cohere manage document formatting",
                    implementation_hint=(
                        "co.chat(\n"
                        "    message=query,\n"
                        "    documents=[{'title': t, 'snippet': s} for t, s in docs],\n"
                        ")"
                    ),
                    documentation_url="https://docs.cohere.com/docs/retrieval-augmented-generation-rag",
                ),
                tags=["rag", "connectors", "cohere"],
            ),
            # ── Embed model efficiency ───────────────────────────────────────
            Rule(
                id="COH-004",
                name="Embeddings regenerated on every request",
                description=(
                    "Cohere Embed is called repeatedly for the same static documents. "
                    "Embeddings for static knowledge bases should be pre-computed and cached."
                ),
                severity=Severity.WARNING,
                category="embedding",
                condition=lambda ctx: (
                    ctx.application_type == ApplicationType.EMBEDDING
                    and not ctx.metadata.get("embeddings_cached")
                    and ctx.daily_requests > 500
                ),
                action=RuleAction(
                    recommendation=(
                        "Pre-compute and store embeddings for all static documents. "
                        "Only re-embed when documents change."
                    ),
                    estimated_savings="60–90% on embedding API calls for static corpora",
                    implementation_hint=(
                        "Compute once: embeddings = co.embed(texts=docs).embeddings\n"
                        "Store in: pgvector / Pinecone / Qdrant\n"
                        "Only re-embed on document update."
                    ),
                ),
                tags=["embedding", "caching", "cohere"],
            ),
            # ── Batch embed ──────────────────────────────────────────────────
            Rule(
                id="COH-005",
                name="Embeddings generated one document at a time",
                description=(
                    "Cohere Embed is called per-document rather than in batches. "
                    "Batch embedding is significantly more efficient and cheaper per token."
                ),
                severity=Severity.WARNING,
                category="batch-processing",
                condition=lambda ctx: (
                    ctx.application_type == ApplicationType.EMBEDDING
                    and not ctx.batch_processing
                    and ctx.daily_requests > 100
                ),
                action=RuleAction(
                    recommendation=(
                        "Batch documents into groups of up to 96 texts per embed call. "
                        "This maximizes throughput and reduces per-token overhead."
                    ),
                    estimated_savings="30–50% on embedding costs and latency",
                    implementation_hint=(
                        "BATCH_SIZE = 96\n"
                        "for i in range(0, len(docs), BATCH_SIZE):\n"
                        "    batch = docs[i:i+BATCH_SIZE]\n"
                        "    co.embed(texts=batch, model='embed-english-v3.0')"
                    ),
                ),
                tags=["embedding", "batch", "cohere"],
            ),
        ]
