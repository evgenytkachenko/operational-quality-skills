# POS Store Pickup Race Checker

This focused lab checks which command should win when pickup and cancellation compete for reserved units. It compares command outcomes with separately supplied handoff and release records. It complements broad omnichannel allocation checks.

```sh
python3 scripts/check.py examples/control.json
python3 scripts/check.py examples/race.json
python3 tests/test_check.py
```

## Contract (Python 3.10+, no dependencies)

Input describes one order line. Set `complete: true` only after confirming command and effect exports cover the same cutoff. Supply the initial positive integer quantity as `reserved`.

Each `commands` row has contiguous integer `seq` starting at 1 (actual processing order), request `id`, `action` (`pickup` or `cancel`), positive integer `qty`, and `result` (`applied`, `denied`, or `replay`). A new request consumes reserved units only when there are enough for the whole request. Reusing the same request ID and payload replays the earlier outcome, including earlier denials, without another effect. Reusing the ID with a different payload is denied.

Each `effects` row has unique `effect_id`, request `id`, `kind` (`handoff` for pickup or `release` for cancellation), and positive integer `qty`. Exactly one effect is expected for each accepted original command. Distinct IDs for an extra effect are reported as a mismatch; duplicate effect IDs make the export ambiguous. Effect timestamps are outside scope.

This is a read-only checker for a fixed reservation. It cannot verify source coverage or infer ordering from timestamps, and does not cover replenishment, compensation, reservation expiry, split stores, or retailer-specific policies. The fixtures are fictional.
