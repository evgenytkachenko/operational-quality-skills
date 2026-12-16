"""Reconcile a closed, fictional offline-register batch against independent records."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

SOURCES = ("journal", "orders", "payments", "inventory")


def expect(condition, message):
    if not condition:
        raise ValueError(message)


def token(row, key):
    value = row.get(key)
    expect(isinstance(value, str) and bool(value.strip()), f"Invalid {key}")
    return value


def integer(row, key, minimum=1):
    value = row.get(key)
    expect(type(value) is int and value >= minimum, f"Invalid {key}")
    return value


def unique_rows(rows, key):
    seen = set()
    for row in rows:
        expect(isinstance(row, dict), "A record must be an object")
        identity = token(row, key)
        expect(identity not in seen, f"Repeated record ID in source: {key}")
        seen.add(identity)


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        expect(key not in result, "Duplicate JSON key")
        result[key] = value
    return result


def reconcile(data):
    expect(isinstance(data, dict) and data.get("version") == 1
           and type(data["version"]) is int, "Expected evidence format version 1")
    batch = token(data, "batch")
    cutoff = integer(data, "cutoff")
    sources = data.get("sources")
    expect(isinstance(sources, dict) and set(sources) <= set(SOURCES), "Invalid source names")
    rows, gaps = {}, []
    for name in SOURCES:
        if name not in sources:
            gaps.append({"source": name, "reason": "missing_export"})
            continue
        source = sources[name]
        expect(isinstance(source, dict), "Invalid source envelope")
        expect(type(source.get("complete")) is bool, "Invalid completeness flag")
        issues = []
        if token(source, "batch") != batch:
            issues.append("different_batch")
        if integer(source, "cutoff", 0) != cutoff:
            issues.append("different_cutoff")
        if not source["complete"]:
            issues.append("partial_export")
        expect(isinstance(source.get("rows"), list), "Invalid record list")
        rows[name] = source["rows"]
        unique_rows(rows[name], "sale_id" if name == "journal" else "record_id")
        gaps.extend({"source": name, "reason": reason} for reason in issues)

    # Even partial files must be structurally valid. Do not infer missing effects
    # from an incomplete or mismatched coverage window.
    for name, records in rows.items():
        for row in records:
            token(row, "sale_id")
            if name in ("journal", "orders", "payments"):
                integer(row, "cents")
            if name == "inventory":
                token(row, "sku")
                integer(row, "units_removed")
            if name == "journal":
                lines = row.get("items")
                expect(isinstance(lines, list) and bool(lines), "Missing sale items")
                unique_rows(lines, "sku")
                for line in lines:
                    integer(line, "quantity")

    if gaps:
        return {"status": "incomplete", "batch": batch, "cutoff": cutoff, "gaps": gaps}

    def finding(code, sale, **detail):
        findings.append({"code": code, "sale_id": sale, **detail})

    findings = []
    journal = {row["sale_id"]: row for row in rows["journal"]}
    grouped = {}
    for name in SOURCES[1:]:
        group = grouped[name] = defaultdict(list)
        for row in rows[name]:
            group[row["sale_id"]].append(row)
        for sale in sorted(group.keys() - journal.keys()):
            finding("unmatched_sale_effect", sale, source=name)

    for sale, original in sorted(journal.items()):
        for name, prefix in (("orders", "order"), ("payments", "capture")):
            actual = grouped[name][sale]
            if len(actual) != 1:
                finding(prefix + ("_missing" if not actual else "_duplicated"), sale,
                        expected=1, observed=len(actual))
            if actual and sum(row["cents"] for row in actual) != original["cents"]:
                finding(prefix + "_amount_mismatch", sale, expected=original["cents"],
                        observed=sum(row["cents"] for row in actual))
        expected = {line["sku"]: line["quantity"] for line in original["items"]}
        actual_units = Counter()
        for row in grouped["inventory"][sale]:
            actual_units[row["sku"]] += row["units_removed"]
        for sku in sorted(set(expected) | set(actual_units)):
            if expected.get(sku, 0) != actual_units[sku]:
                finding("inventory_quantity_mismatch", sale, sku=sku,
                        expected=expected.get(sku, 0), observed=actual_units[sku])
    return {"status": "findings" if findings else "checked", "batch": batch,
            "cutoff": cutoff, "sales": len(journal), "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evidence", type=Path, help="JSON file in the documented evidence format")
    args = parser.parse_args()
    try:
        with args.evidence.open(encoding="utf-8") as handle:
            report = reconcile(json.load(handle, object_pairs_hook=reject_duplicate_keys))
    except (OSError, ValueError) as exc:
        report = {"status": "invalid", "reason": str(exc)}
    print(json.dumps(report, indent=2, sort_keys=True))
    return {"checked": 0, "findings": 1, "incomplete": 2, "invalid": 2}[report["status"]]


if __name__ == "__main__":
    sys.exit(main())
