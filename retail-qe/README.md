# Retail QE tools

Two independent, company-neutral Agent Skills. Each uses synthetic examples and a standard-library Python helper. Neither connects to retail systems or requires an LLM.

| Tool | What to try |
| --- | --- |
| [Exploratory Session Debrief](exploratory-session-debrief/SKILL.md) | Compare reviewed evidence from two authored storefront sessions: findings, charter coverage, and review time. |
| [POS Stored-Value Ledger Checker](pos-stored-value-ledger-checker/SKILL.md) | Check gift-card or store-credit postings and catch a duplicate reversal despite a matching closing balance. |

From the repository root:

```sh
cd retail-qe
python3 exploratory-session-debrief/scripts/score.py exploratory-session-debrief/references/example.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/clean.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/fault.json
```

The last command is expected to exit 1. Both tools read local files only. Use synthetic or sanitized test data and review findings before acting on them.
