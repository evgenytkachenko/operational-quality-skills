---
name: pos-split-tender-return-checker
description: Compare posted refunds with approved per-tender return allocations for a split-tender POS sale. Use with sanitized records for one sale and its partial returns.
---

# POS Split-Tender Return Checker

A return total can match even if the refund went to the wrong original tender. Check each allocation first, then compare cumulative refunds with the amount originally captured on each tender.

1. Confirm one sale, one currency and one cutoff across the complete posted refund export and the approved return allocations. Allocations must come from independently reviewed test expectations or applicable policy; do not derive them from actual postings.
2. Normalize only fictional or sanitized evidence using [the input contract](examples/README.md). Use opaque IDs; exclude payment credentials, gift-card numbers and customer data. Run `python3 scripts/check.py examples/fault.json` for a read-only demo. Do not call a register or payment processor.
3. Cite the return ID, original tender ID and posting IDs for each difference. An unknown or incomplete export needs more evidence. A ledger mismatch is a lead for investigation, not proof a customer was charged or that the payment processor settled it.
