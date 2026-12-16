import argparse
import json
from pathlib import Path


def need(condition, message):
    if not condition:
        raise ValueError(message)


def ident(x):
    return isinstance(x, str) and bool(x.strip())


def qty(x):
    return type(x) is int and x > 0


def check(data):
    need(isinstance(data, dict) and data.get("complete") is True,
         "confirm complete exports at the same cutoff")
    left, commands, effects = (data.get(k) for k in ("reserved", "commands", "effects"))
    need(qty(left) and isinstance(commands, list) and commands and isinstance(effects, list),
         "supply a positive reservation, nonempty commands, and an effects list")
    seen, expected, actual, effect_ids, findings = {}, {}, {}, set(), []
    for seq, row in enumerate(commands, 1):
        need(isinstance(row, dict) and type(row.get("seq")) is int and row["seq"] == seq,
             "commands must be in contiguous authoritative order starting at 1")
        key, action, units, result = (row.get(k) for k in ("id", "action", "qty", "result"))
        need(ident(key) and action in ("pickup", "cancel") and qty(units)
             and result in ("applied", "denied", "replay"), f"invalid command {seq}")
        if key in seen:
            want = "replay" if seen[key] == (action, units) else "denied"
        else:
            seen[key] = (action, units)
            want = "applied" if units <= left else "denied"
            if want == "applied":
                left -= units
                expected[key] = [("handoff" if action == "pickup" else "release", units)]
        if result != want:
            findings.append(dict(code="wrong_result", seq=seq, id=key, expected=want, actual=result))
    for n, row in enumerate(effects, 1):
        need(isinstance(row, dict), f"invalid effect row {n}")
        eid, key, kind, units = (row.get(k) for k in ("effect_id", "id", "kind", "qty"))
        need(ident(eid) and eid not in effect_ids and ident(key)
             and kind in ("handoff", "release") and qty(units), f"invalid or duplicate effect at row {n}")
        effect_ids.add(eid)
        actual.setdefault(key, []).append((kind, units))
    for key in sorted(expected.keys() | actual.keys()):
        want, got = expected.get(key, []), actual.get(key, [])
        if want != got:
            findings.append(dict(code="wrong_effects", id=key, expected=want, actual=got))
    return dict(status="mismatch" if findings else "clean", expected_remaining=left, findings=findings)


def main():
    parser = argparse.ArgumentParser(description="Check one store-pickup order line offline.")
    parser.add_argument("evidence", type=Path)
    try:
        result = check(json.loads(parser.parse_args().evidence.read_text(encoding="utf-8")))
    except (ValueError, OSError, RecursionError) as exc:
        print(json.dumps(dict(status="incomplete", reason=str(exc))))
        return 2
    print(json.dumps(result, indent=2))
    return int(result["status"] == "mismatch")


if __name__ == "__main__":
    raise SystemExit(main())
