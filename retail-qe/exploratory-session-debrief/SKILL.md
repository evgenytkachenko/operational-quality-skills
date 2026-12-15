---
name: exploratory-session-debrief
description: Turn a retail or web exploratory test charter and authorized session evidence into a human review packet, or evaluate the usefulness of two prepared exploratory session reports. Use for charter coverage, reproducible findings, evidence gaps, and handoff to a tester.
---

# Exploratory session debrief

Use authorized test evidence or a fictional storefront. Work from supplied artifacts by default. Do not visit systems, submit orders, change data, file defects, or contact people on the strength of this skill alone. Keep customer data, secrets and internal employer material out of portable reports.

## Debrief a session

1. List the charter risks and the build tested. For each risk, separate **exercised with evidence** from **not exercised** or **unclear**. Link an observed action and result to an artifact and a location such as a step or frame number. Time spent and clicks do not establish coverage.
2. For each possible defect, state the setup, smallest reproduction, expected result and source for that expectation, observed result, and evidence location. Mark unsupported claims as unverified. For example, a cart showing the wrong subtotal supports a display finding; it does not establish what a customer would have been charged.
3. End with the highest-risk gap and the next check a human should run. Do not infer a clean build from a session that found nothing.

## Evaluate two debriefs

Use one charter on two frozen fictional builds. Randomize or mask the build labels, and keep the seeded defect and answer key away from the explorer and the reviewer. The reviewer records which claims they verified, which lacked support, which risks have evidence, and actual review time. Reveal the answer key only after review, then score using [the offline runner](scripts/score.py) and [the input contract](references/evaluation.md).

Report detection, unsupported claims, evidenced coverage, and review time separately. A paired example is useful for diagnosing blind spots, not for estimating general reliability.
