import json
from pathlib import Path
import unittest
from check import check


def load(name):
    return json.loads((Path(__file__).resolve().parents[1] / "examples" / name).read_text())


class LedgerTests(unittest.TestCase):
    def test_partial_reversal_control(self):
        self.assertEqual(check(load("clean.json"))["status"], "checked")

    def test_duplicate_can_hide_behind_matching_close(self):
        result = check(load("fault.json"))
        self.assertEqual(result["expected_closing"], result["observed_closing"])
        self.assertEqual([x["code"] for x in result["findings"]],
                         ["duplicate_posting", "reversal_exceeds_redemption"])

    def test_missing_original(self):
        data = load("clean.json")
        data["postings"][-1]["original_id"] = "outside-export"
        self.assertEqual(check(data)["findings"][0]["code"], "missing_original_redemption")

    def test_intermediate_mismatch(self):
        data = load("clean.json")
        data["postings"][1]["balance_after"] += 1
        self.assertEqual(check(data)["findings"][0]["code"], "running_balance_mismatch")

    def test_close_mismatch(self):
        data = load("clean.json")
        data["closing_balance"] += 1
        self.assertEqual(check(data)["findings"][0]["code"], "closing_balance_mismatch")

    def test_incomplete_export(self):
        self.assertEqual(check({"complete": False})["status"], "insufficient_evidence")

    def test_reject_boolean_amount(self):
        data = load("clean.json")
        data["postings"][0]["amount"] = True
        self.assertRaises(ValueError, check, data)

    def test_negative_balance_detected(self):
        data = load("clean.json")
        data["postings"][1]["amount"] = 6000
        self.assertIn("negative_running_balance", [i["code"] for i in check(data)["findings"]])


if __name__ == "__main__":
    unittest.main()
