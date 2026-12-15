"""Verify prior exact approval for recorded manual POS price overrides."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

FIELDS = ("store", "register", "sale", "line", "sku", "quantity", "currency",
          "old_unit_price", "new_unit_price")


def integer(n, minimum=1):
    return type(n) is int and n >= minimum


def token(s):
    return isinstance(s, str) and bool(s.strip())


def parse_rows(packet, key):
    data = packet[key]
    if not isinstance(data, list) or not all(isinstance(row, dict) for row in data):
        raise ValueError(f"{key} must be an array of records")
    ids = set()
    for row in data:
        if not token(row["id"]) or row["id"] in ids or not integer(row["seq"]):
            raise ValueError(f"{key} requires unique IDs and positive integer sequences")
        ids.add(row["id"])
        if (not all(token(row[k]) for k in FIELDS[:5])
                or not integer(row["quantity"])
                or not token(row["currency"])
                or not re.fullmatch(r"[A-Z]{3}", row["currency"])
                or not all(integer(row[k], 0) for k in FIELDS[-2:])):
            raise ValueError(f"invalid action fields in {key}")
        if key == "approvals":
            if (row["decision"] not in ("approved", "denied")
                    or type(row["approver_allowed"]) is not bool
                    or not integer(row["last_valid_seq"], row["seq"] + 1)):
                raise ValueError("invalid approval decision, permission evidence or expiry")
        elif row["approval_id"] is not None and not token(row["approval_id"]):
            raise ValueError("approval_id must be an opaque identifier or null")
    return data


def check(packet):
    if not isinstance(packet, dict):
        raise ValueError("expected one test trace object")
    if packet.get("complete") is not True:
        return {"status": "insufficient_evidence", "reason": "export completeness unconfirmed"}
    approvals, actions = (parse_rows(packet, k) for k in ("approvals", "overrides"))
    sequence = [r["seq"] for r in approvals + actions]
    if len(sequence) != len(set(sequence)):
        return {"status": "insufficient_evidence", "reason": "ambiguous event order"}
    if not actions:
        return {"status": "insufficient_evidence", "reason": "no applied overrides to check"}
    by_id = {row["id"]: row for row in approvals}
    attempts = Counter()
    findings = []
    for action in sorted(actions, key=lambda r: r["seq"]):
        ref = action["approval_id"]

        def flag(code, **details):
            findings.append(dict(code=code, action_id=action["id"], approval_id=ref, **details))

        if ref not in by_id:
            flag("missing_approval")
            continue
        a = by_id[ref]
        attempts[ref] += 1
        if attempts[ref] > 1:
            flag("approval_reused")
        if a["decision"] != "approved":
            flag("approval_denied")
        if not a["approver_allowed"]:
            flag("permission_not_granted")
        if a["seq"] >= action["seq"]:
            flag("approval_not_prior")
        if action["seq"] > a["last_valid_seq"]:
            flag("approval_expired")
        changed = [k for k in FIELDS if action[k] != a[k]]
        if changed:
            flag("action_differs", fields=changed)
    return {"status": "findings" if findings else "checked", "actions_checked": len(actions),
            "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.packet.read_text(encoding="utf-8")))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Unusable evidence: {exc}\n")
    print(json.dumps(result, indent=2))
    return {"checked": 0, "findings": 1, "insufficient_evidence": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
