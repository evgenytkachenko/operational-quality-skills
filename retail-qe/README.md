# Retail QE tools

Three independent, company-neutral Agent Skills. Each uses synthetic examples and a standard-library Python helper. They run without retail-system access or a language model.

| Tool | What to try |
| --- | --- |
| [Exploratory Session Debrief](exploratory-session-debrief/SKILL.md) | Compare reviewed evidence from two authored storefront sessions: findings, charter coverage, and review time. |
| [POS Stored-Value Ledger Checker](pos-stored-value-ledger-checker/SKILL.md) | Check gift-card or store-credit postings and catch a duplicate reversal despite a matching closing balance. |
| [POS Split-Tender Return Checker](pos-split-tender-return-checker/SKILL.md) | Catch a partial refund sent to the wrong tender even when the return total matches. |

From the repository root:

```sh
cd retail-qe
python3 exploratory-session-debrief/scripts/score.py exploratory-session-debrief/references/example.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/clean.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/fault.json
python3 pos-split-tender-return-checker/scripts/check.py pos-split-tender-return-checker/examples/clean.json
python3 pos-split-tender-return-checker/scripts/check.py pos-split-tender-return-checker/examples/fault.json
```

The two fault commands are expected to exit 1. All three tools read local files only. Use synthetic or sanitized test data and review findings before acting on them.
