"""
AWSTokenRuleSet — token optimization rules for Amazon Bedrock (AWS).

Amazon Bedrock provides access to foundation models from Anthropic, Meta,
Mistral, Cohere, Amazon Titan, and others via a managed AWS API.

Key features:
  - On-demand pricing mirrors provider rates + small AWS markup
  - Provisioned throughput: reserved capacity at predictable pricing
  - Model invocation logging → CloudWatch for cost analysis
  - Batch inference: 50% off for async workloads
  - Cross-region inference: auto-routes to lowest-latency region
"""

from __future__ import annotations

from rules_engine.core.rule import Rule, RuleAction, Severity
from rules_engine.core.registry import RuleSetRegistry
from rules_engine.rulesets.token.base import BaseTokenRuleSet
from rules_engine.rulesets.token.context import ApplicationType


@RuleSetRegistry.register
class AWSTokenRuleSet(BaseTokenRuleSet):
    """Token optimization rules for Amazon Bedrock (AWS)."""

    ruleset_id = "token-aws"
    ruleset_name = "Amazon Bedrock (AWS) — Token Optimization"
    provider = "aws"
    metadata = {
        "version": "1.0.0",
        "docs": "https://docs.aws.amazon.com/bedrock/latest/userguide/",
        "pricing_ref": "https://aws.amazon.com/bedrock/pricing/",
    }

    def _build_rules(self) -> list[Rule]:
        return super()._build_rules() + self._provider_rules()

    def _provider_rules(self) -> list[Rule]:
        return [
            # ── Batch inference ──────────────────────────────────────────────
            Rule(
                id="AWS-001",
                name="Bedrock Batch Inference not used for async workloads",
                description=(
                    "Amazon Bedrock Batch Inference provides 50% discount on token costs "
                    "for offline/async workloads. Real-time inference is in use instead."
                ),
                severity=Severity.WARNING,
                category="batch-processing",
                condition=lambda ctx: (
                    not ctx.batch_processing
                    and ctx.application_type in (
                        ApplicationType.BATCH_PROCESSING,
                        ApplicationType.SUMMARIZATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Use Bedrock Batch Inference for offline data processing. "
                        "Submit S3 JSON batch files and retrieve results when complete."
                    ),
                    estimated_savings="50% on all token costs for async workloads",
                    implementation_hint=(
                        "bedrock.create_model_invocation_job(\n"
                        "    modelId='anthropic.claude-sonnet-4-6-v1:0',\n"
                        "    inputDataConfig={'s3InputDataConfig': {'s3Uri': 's3://...'}},\n"
                        "    outputDataConfig={'s3OutputDataConfig': {'s3Uri': 's3://...'}}\n"
                        ")"
                    ),
                    documentation_url="https://docs.aws.amazon.com/bedrock/latest/userguide/batch-inference.html",
                ),
                tags=["batch", "cost", "aws"],
            ),
            # ── Provisioned throughput ───────────────────────────────────────
            Rule(
                id="AWS-002",
                name="High-volume workload — Bedrock Provisioned Throughput not evaluated",
                description=(
                    "Request volume is high but Bedrock Provisioned Throughput is not in use. "
                    "Provisioned units offer predictable pricing and higher throughput limits."
                ),
                severity=Severity.OPTIMIZATION,
                category="deployment",
                condition=lambda ctx: ctx.daily_requests > 5000 and not ctx.metadata.get("provisioned_throughput"),
                action=RuleAction(
                    recommendation=(
                        "Purchase Bedrock Provisioned Throughput units for sustained workloads. "
                        "Provides dedicated capacity and lower per-token cost at scale."
                    ),
                    estimated_savings="20–50% at sustained high throughput",
                    implementation_hint=(
                        "bedrock.purchase_provisioned_model_throughput(\n"
                        "    modelUnits=10,\n"
                        "    modelId='anthropic.claude-sonnet-4-6-v1:0',\n"
                        "    provisionedModelName='my-provisioned-model'\n"
                        ")"
                    ),
                    documentation_url="https://docs.aws.amazon.com/bedrock/latest/userguide/prov-throughput.html",
                ),
                tags=["provisioned", "deployment", "aws"],
            ),
            # ── Model invocation logging ─────────────────────────────────────
            Rule(
                id="AWS-003",
                name="Model invocation logging not enabled",
                description=(
                    "Bedrock model invocation logging to CloudWatch is not configured. "
                    "Without logging, token usage is invisible and cost anomalies go undetected."
                ),
                severity=Severity.WARNING,
                category="governance",
                condition=lambda ctx: not ctx.metadata.get("invocation_logging_enabled"),
                action=RuleAction(
                    recommendation=(
                        "Enable Bedrock model invocation logging to CloudWatch. "
                        "Create CloudWatch alarms for token usage and cost thresholds."
                    ),
                    estimated_savings="Enables detection of 20–40% waste from unoptimized endpoints",
                    implementation_hint=(
                        "bedrock.put_model_invocation_logging_configuration(\n"
                        "    loggingConfig={\n"
                        "        'cloudWatchConfig': {\n"
                        "            'logGroupName': '/aws/bedrock/invocations',\n"
                        "            'roleArn': 'arn:aws:iam::...'\n"
                        "        }\n"
                        "    }\n"
                        ")"
                    ),
                ),
                tags=["governance", "logging", "aws"],
            ),
            # ── Cross-region inference ───────────────────────────────────────
            Rule(
                id="AWS-004",
                name="Cross-region inference not configured for resilience",
                description=(
                    "Bedrock cross-region inference automatically routes requests to "
                    "the lowest-latency available region. It is not configured, "
                    "risking higher latency and capacity throttling."
                ),
                severity=Severity.OPTIMIZATION,
                category="reliability",
                condition=lambda ctx: not ctx.metadata.get("cross_region_inference"),
                action=RuleAction(
                    recommendation=(
                        "Use Bedrock cross-region inference profiles to enable automatic "
                        "failover across regions for higher throughput and lower latency."
                    ),
                    estimated_savings="Reduces latency-related retries and throttle waste",
                    implementation_hint=(
                        "modelId='us.anthropic.claude-sonnet-4-6-v1:0'  # Cross-region profile prefix"
                    ),
                    documentation_url="https://docs.aws.amazon.com/bedrock/latest/userguide/inference-profiles.html",
                ),
                tags=["cross-region", "reliability", "aws"],
            ),
            # ── Guardrails cost ──────────────────────────────────────────────
            Rule(
                id="AWS-005",
                name="Bedrock Guardrails adding token overhead",
                description=(
                    "Amazon Bedrock Guardrails add input/output token overhead for "
                    "content filtering. Each guardrail check adds latency and token cost."
                ),
                severity=Severity.INFO,
                category="cost-awareness",
                condition=lambda ctx: ctx.metadata.get("guardrails_enabled") and ctx.daily_requests > 1000,
                action=RuleAction(
                    recommendation=(
                        "Audit guardrail configurations. Disable unused content filters. "
                        "Use lightweight regex-based filters for high-volume low-risk endpoints."
                    ),
                    estimated_savings="5–15% by removing redundant guardrail checks",
                    implementation_hint="Review active policies in Bedrock console → Guardrails → Policy review.",
                ),
                tags=["guardrails", "cost-awareness", "aws"],
            ),
            # ── Model selection for Bedrock ──────────────────────────────────
            Rule(
                id="AWS-006",
                name="Using Claude Opus on Bedrock for tasks suited to Haiku",
                description=(
                    "Claude Opus via Bedrock is in use for a task type that Claude Haiku "
                    "handles at 80% lower cost. Bedrock pass-through pricing amplifies this gap."
                ),
                severity=Severity.WARNING,
                category="model-selection",
                condition=lambda ctx: (
                    "claude" in ctx.model.lower()
                    and "opus" in ctx.model.lower()
                    and ctx.application_type in (
                        ApplicationType.CLASSIFICATION,
                        ApplicationType.EXTRACTION,
                    )
                ),
                action=RuleAction(
                    recommendation=(
                        "Switch to anthropic.claude-haiku-4-5-v1:0 on Bedrock for "
                        "classification and extraction tasks."
                    ),
                    estimated_savings="Up to 80% cost reduction",
                    implementation_hint='modelId="anthropic.claude-haiku-4-5-v1:0"',
                ),
                tags=["model-selection", "cost", "aws"],
            ),
        ]
