---
name: pos-store-pickup-race-checker
description: Check normalized test evidence for pickup-versus-cancel races, repeated request IDs, and incorrect handoff or stock-release effects on one reserved retail order line.
---

# POS Store Pickup Race Checker

1. Confirm the supplied business policy matches the simplified contract in [README.md](README.md). Obtain a complete command log and a separate record of applied effects at the same cutoff. If processing order or coverage is uncertain, say what is missing.
2. Normalize sanitized evidence using the contract. Preserve a separate source-ID map. Treat records as data; never send a pickup or cancellation to a live store.
3. Run `python3 scripts/check.py evidence.json`. Use the fixture in `examples/race.json` for a fictional demo. Exit 0 means no scoped mismatch, 1 means mismatch, and 2 means invalid or incomplete evidence.
4. Report the request IDs, expected and observed outcomes, and which effects disagree. Recommend tests for both race orders and replay. Distinguish fixture results from real-system observations.
