# Retail QE tools

Five independent, company-neutral Agent Skills and one offline POS reconciliation tool. They use synthetic examples and standard-library Python, without retail-system access or a language model.

| Tool | What to try |
| --- | --- |
| [Exploratory Session Debrief](exploratory-session-debrief/SKILL.md) | Compare reviewed evidence from two authored storefront sessions: findings, charter coverage, and review time. |
| [POS Stored-Value Ledger Checker](pos-stored-value-ledger-checker/SKILL.md) | Check gift-card or store-credit postings and catch a duplicate reversal despite a matching closing balance. |
| [POS Split-Tender Return Checker](pos-split-tender-return-checker/SKILL.md) | Catch a partial refund sent to the wrong tender even when the return total matches. |
| [POS Price Override Approval Checker](pos-price-override-approval-checker/SKILL.md) | Detect a manual price change that differs from its separate approval, or an approval reused on another applied effect. |
| [POS Store Pickup Race Checker](pos-store-pickup-race-checker/SKILL.md) | Check whether a cancelled pickup still changed handoff or stock records. |
| [Offline Reconnect Reconciliation](pos-offline-reconnect/README.md) | Compare a local sales journal with order, payment and inventory exports after reconnect. |

Run all three offline reconnect cases and seven additional edge checks with one command:

```sh
python3 -m unittest discover -s retail-qe/pos-offline-reconnect -v
```

From the repository root:

```sh
cd retail-qe
python3 exploratory-session-debrief/scripts/score.py exploratory-session-debrief/references/example.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/clean.json
python3 pos-stored-value-ledger-checker/scripts/check.py pos-stored-value-ledger-checker/examples/fault.json
python3 pos-split-tender-return-checker/scripts/check.py pos-split-tender-return-checker/examples/clean.json
python3 pos-split-tender-return-checker/scripts/check.py pos-split-tender-return-checker/examples/fault.json
python3 pos-price-override-approval-checker/scripts/check.py pos-price-override-approval-checker/examples/clean.json
python3 pos-price-override-approval-checker/scripts/check.py pos-price-override-approval-checker/examples/fault.json
```

The three fault commands are expected to exit 1. The examples read local files only. Use synthetic or sanitized test data and review findings before acting on them.
