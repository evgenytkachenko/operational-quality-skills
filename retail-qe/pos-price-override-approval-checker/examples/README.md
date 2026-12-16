# Manual price override evidence

Use one bounded test trace with a common, unique integer sequence across approval records and applied overrides. All tested overrides require a prior, single-use approval. Set `complete` true only if the relevant applied overrides and authoritative approvals are all present through the same cutoff. Pending requests and failed attempts are not applied effects.

- Each record supplies a unique opaque `id` within its own array and a positive `seq` from the same event order.
- Both record types contain the same action fields: `store`, `register`, `sale`, `line`, `sku`, `quantity`, `currency`, `old_unit_price`, `new_unit_price`. Prices are integer minor units; quantity is a positive integer. Use sanitized labels.
- Each approval adds `decision` (`approved` or `denied`), `approver_allowed` (the recorded authoritative permission decision), and `last_valid_seq` (last inclusive sequence at which it can be used).
- Each applied override adds `approval_id`, a reference to a separate approval or null when none was recorded.

The checker verifies supplied evidence under this simplified policy. It cannot authenticate records or recompute permissions, and it does not model revocation, partial approval, valid blanket approvals, discount eligibility, local law, or a live POS.

```sh
python3 scripts/check.py examples/clean.json
python3 scripts/check.py examples/fault.json
(cd scripts && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v)
```

The clean example applies the approved $70 price. The fault example applies $60 using the same approval. It also records a second applied effect using that approval. Exit 0: checks passed. Exit 1: findings. Exit 2: insufficient or malformed evidence. Python 3.9+, standard library only.
