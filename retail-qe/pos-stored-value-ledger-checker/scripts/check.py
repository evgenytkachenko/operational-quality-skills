"""Check a complete, ordered, single-wallet stored-value ledger."""
import argparse
import json
from pathlib import Path
import re


def money(value, minimum=0):
    return type(value) is int and value >= minimum


def token(value):
    return isinstance(value, str) and bool(value.strip())


def check(data):
    if not isinstance(data, dict):
        raise ValueError("expected a ledger object")
    if data.get("complete") is not True:
        return {"status": "insufficient_evidence", "reason": "posting coverage is unconfirmed"}
    opening, closing = data["opening_balance"], data["closing_balance"]
    currency, postings = data["currency"], data["postings"]
    if (not money(opening) or not money(closing) or not isinstance(currency, str)
            or not re.fullmatch(r"[A-Z]{3}", currency) or not isinstance(postings, list)):
        raise ValueError("invalid opening balance, closing balance, currency or posting list")
    findings, seen, redemptions, reversed_amount = [], set(), {}, {}
    expected = opening
    for row_number, row in enumerate(postings, 1):
        if not isinstance(row, dict):
            raise ValueError(f"invalid posting at row {row_number}")
        key, kind, amount, balance = (row[k] for k in ("id", "kind", "amount", "balance_after"))
        if (not token(key) or kind not in ("load", "redeem", "reverse")
                or not money(amount, 1) or type(balance) is not int
                or (kind == "reverse" and not token(row.get("original_id")))):
            raise ValueError(f"invalid posting fields at row {row_number}")

        def flag(code, **details):
            findings.append(dict(code=code, row=row_number, id=key, **details))

        duplicate = key in seen
        if duplicate:
            flag("duplicate_posting")
        seen.add(key)
        if kind == "redeem" and not duplicate:
            redemptions[key] = amount
        if kind == "reverse":
            original = row["original_id"]
            if original not in redemptions:
                flag("missing_original_redemption", original_id=original)
            else:
                cumulative = reversed_amount.get(original, 0) + amount
                reversed_amount[original] = cumulative
                if cumulative > redemptions[original]:
                    flag("reversal_exceeds_redemption", original_id=original,
                         allowed=redemptions[original], actual=cumulative)
        expected += amount if kind != "redeem" else -amount
        if expected < 0:
            flag("negative_running_balance", expected=expected)
        if balance != expected:
            flag("running_balance_mismatch", expected=expected, actual=balance)
    if closing != expected:
        findings.append(dict(code="closing_balance_mismatch", expected=expected, actual=closing))
    return {"status": "findings" if findings else "checked", "currency": currency,
            "expected_closing": expected, "observed_closing": closing, "findings": findings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path)
    args = parser.parse_args()
    try:
        result = check(json.loads(args.ledger.read_text(encoding="utf-8")))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.exit(2, f"Unusable ledger: {exc}\n")
    print(json.dumps(result, indent=2))
    return {"checked": 0, "findings": 1, "insufficient_evidence": 2}[result["status"]]


if __name__ == "__main__":
    raise SystemExit(main())
