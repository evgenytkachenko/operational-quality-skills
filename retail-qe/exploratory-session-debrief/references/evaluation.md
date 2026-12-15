# Paired evaluation

From the skill folder, with Python 3.9 or later:

```sh
python3 scripts/score.py references/example.json
(cd scripts && PYTHONDONTWRITEBYTECODE=1 python3 -m unittest -v)
```

The example is fictional. The reports and reviewer decisions were authored for demonstration; no browser, real store, or model ran. In a real exercise, collect evidence and freeze reviewer judgments before joining them with the answer key. The script aggregates those judgments; it does not independently verify artifacts, claim accuracy, or blindness.

- `charter_risks`: unique IDs for the same in-scope risks on both builds.
- `reviews`: two records identified by opaque `build_id`. `review_seconds` is measured nonnegative integer time, or null if unmeasured. Under `risks` the reviewer records the risk ID and one or more evidence locators for exercised risks only. Omitted risks stay in the denominator. Under `findings` assign a unique ID and one of `confirmed`, `unsupported`, or `unresolved`; confirmed claims require evidence locators. Use unresolved when evidence cannot settle a claim. An empty findings list makes no claims.
- `answer_key`: `clean_build`, `seeded_build`, and `seeded_finding_id`. After unblinding, use the ID of a report finding that accurately describes the seeded defect, or null when no finding describes it. Label the seed a hit only if this finding was also confirmed. The clean build means the specific seed is absent; incidental findings still require review.

Keep evidence references short and sanitized. A locator is a reference to something a reviewer checked, not proof by itself. In the example, the cart subtotal is wrong after a quantity change. The record is silent about the amount charged.
