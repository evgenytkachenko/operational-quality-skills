"""Aggregate reviewed exploratory evidence; no browser or model calls."""
import argparse
import json
from pathlib import Path


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def locators(value):
    return isinstance(value, list) and bool(value) and all(map(nonempty, value))


def unique_ids(values, field):
    if not isinstance(values, list) or not all(map(nonempty, values)):
        raise ValueError(f"{field} must contain nonempty identifiers")
    if len(values) != len(set(values)):
        raise ValueError(f"{field} contains duplicate identifiers")
    return set(values)


def score(packet):
    charter = unique_ids(packet["charter_risks"], "charter_risks")
    if not charter:
        raise ValueError("at least one charter risk is required")
    reviews = packet["reviews"]
    if not isinstance(reviews, list) or len(reviews) != 2:
        raise ValueError("exactly two reviews are required")
    build_ids = unique_ids([review["build_id"] for review in reviews], "build_id")
    answer = packet["answer_key"]
    clean, seeded = answer["clean_build"], answer["seeded_build"]
    if unique_ids([clean, seeded], "answer key builds") != build_ids:
        raise ValueError("answer key must name both reviewed builds")
    seed = answer["seeded_finding_id"]
    rows, detected = [], False
    for review in reviews:
        build = review["build_id"]
        risks = review["risks"]
        risk_ids = unique_ids([risk["id"] for risk in risks], "reviewed risks")
        if not risk_ids <= charter or not all(locators(risk["evidence"]) for risk in risks):
            raise ValueError("every covered risk must be in the charter with an evidence locator")
        findings = review["findings"]
        finding_ids = unique_ids([finding["id"] for finding in findings], "findings")
        counts = dict.fromkeys(("confirmed", "unsupported", "unresolved"), 0)
        if build == seeded and seed is not None and (not nonempty(seed) or seed not in finding_ids):
            raise ValueError("seeded finding must name a finding on the seeded build or be null")
        for finding in findings:
            verdict = finding["verdict"]
            if verdict not in counts:
                raise ValueError("unknown finding verdict")
            if verdict == "confirmed" and not locators(finding["evidence"]):
                raise ValueError("confirmed findings need an evidence locator")
            counts[verdict] += 1
            if build == seeded and finding["id"] == seed and verdict == "confirmed":
                detected = True
        seconds = review["review_seconds"]
        if seconds is not None and (type(seconds) is not int or seconds < 0):
            raise ValueError("review_seconds must be a nonnegative integer or null")
        rows.append(dict(build_id=build, risks_with_evidence=len(risk_ids),
                         charter_risks=len(charter), coverage_gaps=sorted(charter-risk_ids),
                         finding_counts=counts, review_seconds=seconds))
    return {"seeded_defect_detected": detected, "reviews": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("packet", type=Path)
    args = parser.parse_args()
    try:
        packet = json.loads(args.packet.read_text(encoding="utf-8"))
        print(json.dumps(score(packet), indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        parser.exit(2, f"Invalid evaluation packet: {exc}\n")


if __name__ == "__main__":
    main()
