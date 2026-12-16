import json
from pathlib import Path
import unittest

from check import check


def load(name="clean"):
    return json.loads((Path(__file__).resolve().parents[1] / f"examples/{name}.json").read_text())


class OverrideTests(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(check(load())["status"], "checked")

    def test_exact_price_and_single_use(self):
        findings = check(load("fault"))["findings"]
        self.assertEqual([f["code"] for f in findings], ["action_differs", "approval_reused"])
        self.assertEqual(findings[0]["fields"], ["new_unit_price"])

    def test_different_store(self):
        p = load()
        p["overrides"][0]["store"] = "s2"
        self.assertEqual(check(p)["findings"][0]["fields"], ["store"])

    def test_missing_approval(self):
        p = load()
        p["overrides"][0]["approval_id"] = None
        self.assertEqual(check(p)["findings"][0]["code"], "missing_approval")

    def test_cannot_substitute_late_approval(self):
        p = load()
        p["approvals"][0]["seq"] = 4
        self.assertEqual(check(p)["findings"][0]["code"], "approval_not_prior")

    def test_expiry_is_inclusive(self):
        p = load()
        p["overrides"][0]["seq"] = 5
        self.assertEqual(check(p)["status"], "checked")
        p["overrides"][0]["seq"] = 6
        self.assertEqual(check(p)["findings"][0]["code"], "approval_expired")

    def test_approval_and_permission_both_required(self):
        p = load()
        p["approvals"][0]["approver_allowed"] = False
        p["approvals"][0]["decision"] = "denied"
        self.assertEqual([f["code"] for f in check(p)["findings"]],
                         ["approval_denied", "permission_not_granted"])

    def test_tied_events_cannot_establish_order(self):
        p = load()
        p["overrides"][0]["seq"] = 2
        self.assertEqual(check(p)["status"], "insufficient_evidence")

    def test_no_actions_not_a_pass(self):
        p = load()
        p["overrides"] = []
        self.assertEqual(check(p)["status"], "insufficient_evidence")

    def test_incomplete_export_never_passes(self):
        self.assertEqual(check({"complete": False})["status"], "insufficient_evidence")


if __name__ == "__main__":
    unittest.main()
