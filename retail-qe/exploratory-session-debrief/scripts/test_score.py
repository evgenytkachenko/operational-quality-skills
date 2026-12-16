import json
from pathlib import Path
import unittest
from score import score


class ScoreTest(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((Path(__file__).resolve().parents[1] / "references/example.json").read_text())

    def test_paired_fixture(self):
        result = score(self.packet)
        clean, seeded = result["reviews"]
        self.assertTrue(result["seeded_defect_detected"])
        self.assertEqual(clean["coverage_gaps"], ["cart-persistence"])
        self.assertEqual(seeded["finding_counts"], {"confirmed": 1, "unsupported": 1, "unresolved": 0})
        self.assertEqual(seeded["review_seconds"], 64)

    def test_absent_seed_is_a_miss(self):
        self.packet["answer_key"]["seeded_finding_id"] = None
        self.assertFalse(score(self.packet)["seeded_defect_detected"])

    def test_unsupported_seed_is_a_miss(self):
        self.packet["reviews"][1]["findings"][0]["verdict"] = "unsupported"
        self.assertFalse(score(self.packet)["seeded_defect_detected"])

    def test_duplicate_risk_cannot_inflate_coverage(self):
        risks = self.packet["reviews"][0]["risks"]
        risks.append(risks[0])
        self.assertRaisesRegex(ValueError, "duplicate", score, self.packet)

    def test_unrelated_risk_rejected(self):
        self.packet["reviews"][0]["risks"][0]["id"] = "irrelevant"
        self.assertRaisesRegex(ValueError, "charter", score, self.packet)

    def test_confirmed_finding_requires_evidence(self):
        self.packet["reviews"][1]["findings"][0]["evidence"] = []
        self.assertRaisesRegex(ValueError, "locator", score, self.packet)

    def test_seed_id_cannot_link_to_other_build(self):
        self.packet["answer_key"]["seeded_finding_id"] = "wrong-build-id"
        self.assertRaisesRegex(ValueError, "seeded finding", score, self.packet)

    def test_unmeasured_time_is_not_zero(self):
        self.packet["reviews"][0]["review_seconds"] = None
        self.assertIsNone(score(self.packet)["reviews"][0]["review_seconds"])


if __name__ == "__main__":
    unittest.main()
