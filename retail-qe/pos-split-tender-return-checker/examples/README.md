# Split-tender return evidence

Scope: one synthetic sale with two or more captured tender legs in one currency. The packet contains complete expected-eligible returns and complete posted refunds as of the same cutoff. Pending authorizations, chargebacks, alternate payout destinations and tax/refund policy calculation are outside scope. All amounts are positive integer minor units; use opaque test IDs.

- `complete`: true only when both exports and their cutoff are verified. Use false if coverage is uncertain.
- `tenders`: array of unique `id` and `captured` amounts.
- `expected`: array of `return_id`, original `tender_id`, and independently approved `amount`. One row per return–tender pair. Include only allocations due to be posted by the cutoff.
- `posted`: array of `posting_id`, `return_id`, original `tender_id`, and positive posted `amount`. Use one row per recorded effect, never API request/transport retries. Duplicate posting IDs mark ambiguous evidence and are excluded from totals; inspect the source to determine whether they reflect a real repeat.

In both demos a $100 sale used $60 card and $40 store credit. Two partial returns total $70. In the fault demo, the second return sends $10 to the card instead of store credit. The $70 total still matches, and neither original tender cap is exceeded, so a total-only or cap-only check misses the error.

```sh
python3 scripts/check.py examples/clean.json
python3 scripts/check.py examples/fault.json
(cd scripts && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v)
```

Python 3.9+, standard library only. Exit 0: scoped checks passed. Exit 1: discrepancies. Exit 2: unusable, incomplete or ambiguous evidence. No production or processor validation.
