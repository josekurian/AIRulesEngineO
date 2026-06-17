# SecurityTuning Domain

The `SecurityTuning` domain adds deterministic checks for AI automation security,
GRC, audit readiness, and AI compliance operations. It was seeded from the local
AISecurityEngine console at `http://localhost:4173/index.html` and aligned with
current security and governance sources including NIST AI RMF, NIST CSF 2.0,
OWASP Top 10 for LLM Applications, ISO/IEC 42001, EU AI Act guidance, MITRE
ATLAS, CSA AI Controls Matrix, and SOC assurance practices.

## Coverage

- Prompt injection, indirect prompt injection, untrusted content isolation, system prompt leakage, and insecure output handling.
- External-agent trust, tenant isolation, intent routing, side-effect tool approval, tool allowlists, and rollback.
- Evidence hashing, retention classes, audit trails, policy-as-code, risk assessment, control mapping, and compliance framework mapping.
- Model security review, privacy review, legal review, training-data provenance, AI supply-chain review, red-team testing, adversarial testing, incident response, and continuous monitoring.
- EU AI Act high-risk classification, human oversight, NIST CSF Govern, ISO 42001 AI management controls, SOC 2 AI controls, third-party AI risk, connector secret scanning, vector-store access control, model DoS cost limits, and regulatory change monitoring.

## URF Evaluation Example

```json
{
  "provider": "universal",
  "rule_type": "security-tuning",
  "facts": {
    "prompt_injection_screening_missing": true,
    "external_agent_identity_unverified": true,
    "high_impact_approval_missing": true,
    "eu_ai_risk_classification_missing": true
  }
}
```

## Python Ruleset Example

```python
from rules_engine import RulesEngine
from rules_engine.rulesets.security_tuning import SecurityTuningContext, SecurityTuningRuleSet

ctx = SecurityTuningContext(
    prompt_injection_screening_enabled=False,
    external_agent_identity_verified=False,
    high_impact_action=True,
    human_approval_recorded=False,
)

report = RulesEngine().register_ruleset(SecurityTuningRuleSet()).evaluate(ctx)
```

## Research Basis

- NIST AI RMF and Generative AI Profile: AI risk identification, testing, governance, content provenance, incident disclosure, and trustworthy AI lifecycle controls.
- NIST CSF 2.0: the Govern function for cybersecurity strategy, policy, oversight, supply-chain risk, roles, and risk management.
- OWASP Top 10 for LLM Applications 2025: prompt injection, sensitive information disclosure, supply-chain vulnerabilities, data/model poisoning, insecure output handling, excessive agency, vector weaknesses, misinformation, and unbounded consumption.
- ISO/IEC 42001: AI management-system structure for roles, risk, lifecycle controls, accountability, transparency, and continuous improvement.
- EU AI Act: high-risk AI classification, risk management, technical documentation, logging, human oversight, robustness, cybersecurity, and deployer obligations.
- MITRE ATLAS and CSA AI Controls Matrix: adversarial AI threat modeling and cloud AI control coverage.
