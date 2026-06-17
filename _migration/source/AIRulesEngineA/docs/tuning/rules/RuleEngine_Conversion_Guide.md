# RuleEngine Conversion Guide

ChatGPT cannot directly access http://localhost:8000 or browse your local machine.

To convert all 359 rules (144 Token + 215 Agent):
1. Export the catalogs as JSON/YAML/CSV.
2. Upload the exported files.
3. I can generate:
   - RuleEngine JSON
   - Drools rules
   - Open Policy Agent policies
   - NRules rules
   - Python rule-engine definitions
   - Markdown catalogs
   - DOCX handbooks

Example:

```json
{
  "rule_id":"TOK-U-001",
  "name":"max_tokens not set",
  "severity":"critical"
}
```
