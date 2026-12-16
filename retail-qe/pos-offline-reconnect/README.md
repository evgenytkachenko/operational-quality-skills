# Offline POS reconnect reconciliation

A register can replay an offline sale and report a successful sync while a later retry charges the customer again or removes stock twice. Compare the **local sales journal** with independent **order**, **payment capture**, and **inventory movement** exports before calling the batch reconciled.

This is a read-only, offline QA tool for a prepared export. It never connects to a real register, submits a payment, or changes inventory. The examples use fictional, single-payment sales and whole-unit inventory. They do not model card acceptance while offline, payment-network rules, real settlement, returns, or a store's accounting policies.

## Try it from the repository root

```sh
python3 retail-qe/pos-offline-reconnect/check.py retail-qe/pos-offline-reconnect/examples/replay-fault.json
python3 -m unittest discover -s retail-qe/pos-offline-reconnect -v
```

The first command is intentionally expected to exit 1. In its report, offline-041 has two payment captures totaling $96 instead of one $48 capture. The same sale removes two totes instead of one. The order itself appears only once.

| Example | Exit | Result |
| --- | --- | --- |
| clean.json | 0 | Both sales reconcile across all four records. |
| replay-fault.json | 1 | Duplicate capture, extra captured amount and extra inventory decrement. |
| partial.json | 2 | Payment coverage ends early; no reconciliation verdict. |
| Invalid input | 2 | Malformed evidence, distinct from incomplete exports. |

## Evidence contract

Provide a JSON object with version 1, a unique batch label for one lane and one offline session, a positive integer cutoff, and a sources object. Each source has its own batch, cutoff, complete flag, and rows. Use a common closed-batch cutoff anchored to the register's durable sequence, not four independent wall clocks. The check verifies the supplied metadata matches; it cannot independently prove completeness or that the exports came from separate systems. Mark partial exports as incomplete. If any required source is missing, partial, or covers a different batch or cutoff, obtain matching exports before drawing a conclusion.

The journal provides each sale_id, expected cents, and items (unique SKU and positive quantity). Orders and payments provide their own unique record_id, linked sale_id, and positive cents. Inventory rows use unique record_id, sale_id, SKU, and positive units_removed. Money uses integer cents in one currency. Normalize provider export rows to this fictional contract before running the check. Include only finalized sale effects as of that cutoff. A repeated export record ID is invalid evidence, while two distinct capture IDs for a sale flag a duplicate effect. A clean result covers only the versions and evidence supplied here.
