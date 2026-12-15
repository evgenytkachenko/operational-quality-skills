"""Check posted refund allocations against independent expected allocations."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


def ident(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("identifiers must be nonempty strings")
    return value


def positive(value):
    if type(value) is not int or value <= 0:
        raise ValueError("amounts must be positive integer minor units")
    return value


def rows(data, key):
    result = data[key]
    if not isinstance(result, list) or not all(isinstance(row, dict) for row in result):
        raise ValueError(f"{key} must be an array of records")
    return result


def check(data):
    if not isinstance(data, dict):
        raise ValueError("expected a single sale packet object")
    if data.get("complete") is not True:
        return {"status": "insufficient_evidence", "reason": "export coverage is unconfirmed"}
    currency = data["currency"]
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError("currency must be a three-letter code")
    caps = {}
    for row in rows(data, "tenders"):
        key = ident(row["id"])
        if key in caps:
            raise ValueError(f"duplicate original tender {key}")
        caps[key] = positive(row["captured"])
    if len(caps) < 2:
        raise ValueError("at least two captured tender legs are required")
    expected, expected_by_tender = {}, Counter()
    for row in rows(data, "expected"):
        key = (ident(row["return_id"]), ident(row["tender_id"]))
        if key in expected or key[1] not in caps:
            raise ValueError("expected allocation duplicates a pair or names an unknown tender")
        expected[key] = positive(row["amount"])
        expected_by_tender[key[1]] += expected[key]
        if expected_by_tender[key[1]] > caps[key[1]]:
            raise ValueError(f"expected refund exceeds original captured amount for {key[1]}")

    parsed = []
    for row in rows(data, "posted"):
        parsed.append((ident(row["posting_id"]), ident(row["return_id"]),
                       ident(row["tender_id"]), positive(row["amount"])))
    counts = Counter(p[0] for p in parsed)
    duplicate_ids = sorted(pid for pid, count in counts.items() if count > 1)
    observed, by_tender, evidence, tender_evidence = Counter(), Counter(), defaultdict(list), defaultdict(list)
    findings = []
    for pid, rid, tid, amount in parsed:
        if counts[pid] > 1:
            continue
        key = (rid, tid)
        observed[key] += amount
        evidence[key].append(pid)
        by_tender[tid] += amount
        tender_evidence[tid].append(pid)
        if tid not in caps:
            findings.append({"code": "unknown_original_tender", "return_id": rid,
                             "tender_id": tid, "posting_id": pid})
    # Ambiguous imports do not support conclusions about allocation or cap totals.
    if duplicate_ids:
        return {"status": "insufficient_evidence", "reason": "duplicate posting identifiers",
                "duplicate_posting_ids": duplicate_ids}
    for rid, tid in sorted(expected.keys() | observed.keys()):
        key = (rid, tid)
        want, got = expected.get(key, 0), observed[key]
        if want != got:
            findings.append({"code": "allocation_mismatch", "return_id": rid, "tender_id": tid,
                             "expected": want, "posted": got, "posting_ids": evidence[key]})
    for tid, cap in sorted(caps.items()):
        if by_tender[tid] > cap:
            findings.append({"code": "tender_cap_exceeded", "tender_id": tid,
                             "captured": cap, "posted": by_tender[tid],
                             "posting_ids": tender_evidence[tid]})
    return {"status": "findings" if findings else "checked", "currency": currency,
            "expected_total": sum(expected.values()), "posted_total": sum(observed.values()),
            "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        data = json.loads(args.packet.read_text(encoding="utf-8"))
        result = check(data)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(2, f"Unusable evidence: {exc}\n")
    print(json.dumps(result, indent=2))
    return {"checked": 0, "findings": 1, "insufficient_evidence": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
