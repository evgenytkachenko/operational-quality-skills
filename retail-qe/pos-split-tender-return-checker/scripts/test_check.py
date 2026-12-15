import copy
import json
from pathlib import Path
import unittest

from check import check


def load(name="clean"):
    return json.loads((Path(__file__).resolve().parents[1] / f"examples/{name}.json").read_text())


class AllocationTests(unittest.TestCase):
    def test_valid_partial_returns(self):
        self.assertEqual(check(load())["status"], "checked")

    def test_total_matches_but_destination_is_wrong(self):
        result = check(load("fault"))
        self.assertEqual(result["expected_total"], 7000)
        self.assertEqual(result["posted_total"], 7000)
        self.assertEqual([(f["tender_id"], f["expected"], f["posted"]) for f in result["findings"]],
                         [("card-leg", 2000, 3000), ("credit-leg", 1000, 0)])

    def test_multiple_postings_for_one_valid_allocation(self):
        data = load()
        last = data["posted"][-1]
        last["amount"] = 500
        data["posted"].append(dict(last, posting_id="extra", amount=500))
        self.assertEqual(check(data)["status"], "checked")

    def test_unknown_tender(self):
        data = load()
        data["posted"][0]["tender_id"] = "unknown-leg"
        self.assertIn("unknown_original_tender", [f["code"] for f in check(data)["findings"]])

    def test_cumulative_cap(self):
        data = load()
        data["posted"][2]["amount"] = 3600
        self.assertIn("tender_cap_exceeded", [f["code"] for f in check(data)["findings"]])

    def test_duplicate_export_rows_are_ambiguous(self):
        data = load()
        data["posted"].append(copy.deepcopy(data["posted"][0]))
        self.assertEqual(check(data)["duplicate_posting_ids"], ["post-1"])

    def test_missing_coverage_is_not_pass(self):
        self.assertEqual(check({"complete": False})["status"], "insufficient_evidence")

    def test_expected_allocation_cannot_exceed_capture(self):
        data = load()
        data["expected"][2]["amount"] = 3600
        self.assertRaisesRegex(ValueError, "expected refund exceeds", check, data)

    def test_boolean_amount_rejected(self):
        data = load()
        data["posted"][0]["amount"] = True
        self.assertRaises(ValueError, check, data)

    def test_unexpected_return_cannot_offset_another(self):
        data = load()
        data["posted"][0]["return_id"] = "unexpected"
        result = check(data)
        self.assertEqual(result["expected_total"], result["posted_total"])
        self.assertEqual({f["return_id"] for f in result["findings"]}, {"return-1", "unexpected"})


if __name__ == "__main__":
    unittest.main()
