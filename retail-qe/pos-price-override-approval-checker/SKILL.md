---
name: pos-price-override-approval-checker
description: Check whether a recorded manual POS price override matches a prior approval for that exact price, item, quantity and register context. Use on complete synthetic or sanitized test traces.
---

# POS Price Override Approval Checker

An override can be within a discount limit and still differ from what a supervisor approved. This checker reviews recorded effects against the separate approval record. It does not calculate a promotion or decide who has permission to approve.

1. Confirm the fixture uses a policy requiring one prior, single-use approval for every manual override. Confirm both event exports are complete through the same cutoff and that the permission decision at approval time is provided by the source. Do not guess missing permissions or chronology.
2. Use [the input contract](examples/README.md) to normalize only synthetic or sanitized data. Keep original opaque record IDs for follow-up. Never include credentials or customer data, and do not connect to or change registers.
3. Run `python3 scripts/check.py examples/fault.json`. Report mismatched fields and action/approval IDs. If evidence is missing or order cannot be established, report it as unresolved rather than passing the check.
