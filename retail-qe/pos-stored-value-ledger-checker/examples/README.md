# Ledger contract

Supply a complete ordered export for exactly one wallet in one currency. All money is nonnegative integer minor units. Every posted row has a unique `id`, `kind` (`load`, `redeem`, or `reverse`), positive `amount`, and the observed balance immediately after that posting as `balance_after`. A reverse references an earlier redeem by `original_id`; multiple partial reversals are allowed up to the original amount. A reversal of a pre-export redemption is outside this model, so widen the export before applying it. Export only posted effects, not retries that produced no effect. The order in the array is the definitive posting order.

Use `complete: true` only after confirming export coverage. Set it to false if unknown or incomplete. Include `currency`, `opening_balance`, `closing_balance`, and `postings`. The reported balance is read from the export; expected balances are calculated independently from the amount of each posted row. Duplicate rows are included in the arithmetic and flagged, since the checker cannot tell from an export alone whether the duplicate was posted or introduced during export. Source-record authenticity and integration behavior require separate testing.

From the skill directory, use Python 3.9 or later:

```sh
python3 scripts/check.py examples/clean.json
python3 scripts/check.py examples/fault.json
(cd scripts && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v)
```

Exit 0 means checked with no findings; 1 means findings; 2 means unusable or insufficient evidence. No external dependencies or model calls.
