---
name: pos-stored-value-ledger-checker
description: Check a sanitized POS gift-card or store-credit ledger row by row for incorrect balances, duplicate effects, and refunds or reversals that exceed an original redemption.
---

# POS Stored-Value Ledger Checker

Use a complete, ordered export for one fictional or sanitized wallet. Use opaque test identifiers, never real gift-card numbers, PINs, credentials, or customer data. Review exported evidence only; do not connect to a register, payments service, or wallet.

1. Confirm that opening balance, ordered postings, and closing balance cover the same wallet, currency and cutoff. Check the [input contract](examples/README.md) before normalizing. If any posting may be missing, report insufficient evidence rather than a clean result.
2. Run `python3 scripts/check.py examples/clean.json` from the skill directory. Run it on `examples/fault.json` to see why a matching closing balance can still conceal bad posting behavior.
3. Map findings to source records. Separate a ledger discrepancy from a suspected application defect. For a follow-up test, vary partial reversal amounts, duplicate posting IDs, or intermediate balances one at a time.

This checks a simplified posted ledger, not issuance authorization, tax, settlement, unposted activity, or actual customer funds.
