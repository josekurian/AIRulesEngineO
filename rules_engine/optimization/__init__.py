"""Shared optimization contracts and deterministic adapter."""

from rules_engine.optimization.contracts import (
    CompatibilityBaselineResponse,
    MatchedRuleDigest,
    NormalizedFacts,
    OptimizationObligation,
    OptimizationOperation,
    OptimizationJobResponse,
    OptimizationProgressEvent,
    OptimizationRequest,
    OptimizationResponse,
)
from rules_engine.optimization.jobs import InMemoryOptimizationJobStore
from rules_engine.optimization.service import (
    build_capability_registry,
    build_operations_dashboard,
    build_rollout_governance,
    build_runtime_identity_view,
    build_ruleset_hash,
    compatibility_baseline,
    run_optimization,
)

__all__ = [
    "CompatibilityBaselineResponse",
    "MatchedRuleDigest",
    "NormalizedFacts",
    "OptimizationObligation",
    "OptimizationOperation",
    "OptimizationJobResponse",
    "OptimizationProgressEvent",
    "OptimizationRequest",
    "OptimizationResponse",
    "InMemoryOptimizationJobStore",
    "build_capability_registry",
    "build_operations_dashboard",
    "build_rollout_governance",
    "build_runtime_identity_view",
    "build_ruleset_hash",
    "compatibility_baseline",
    "run_optimization",
]
