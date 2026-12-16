import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from check import check

class Cases(unittest.TestCase):
    def setUp(self):
        self.case = self.fixture("control")

    def fixture(self, name):
        return json.loads((ROOT / "examples" / (name + ".json")).read_text())

    def test_clean(self):
        self.assertEqual(check(self.case)["status"], "clean")

    def test_race(self):
        self.assertEqual([f["code"] for f in check(self.fixture("race"))["findings"]],
                         ["wrong_result", "wrong_effects"])

    def test_both_race_orders(self):
        for winner, loser, effect in [("pickup","cancel","handoff"),("cancel","pickup","release")]:
            with self.subTest(winner=winner):
                c = dict(complete=True,reserved=1,
                         commands=[dict(seq=1,id="w",action=winner,qty=1,result="applied"),
                                   dict(seq=2,id="l",action=loser,qty=1,result="denied")],
                         effects=[dict(effect_id="e",id="w",kind=effect,qty=1)])
                self.assertEqual(check(c)["status"], "clean")

    def test_duplicate_effect(self):
        self.case["effects"].append(dict(self.case["effects"][0], effect_id="extra"))
        self.assertEqual(check(self.case)["findings"][0]["code"], "wrong_effects")

    def test_missing_effect(self):
        self.case["effects"].pop()
        self.assertEqual(check(self.case)["findings"][0]["id"], "C1")

    def test_changed_payload_denied(self):
        self.case["commands"][2].update(action="cancel",result="denied")
        self.assertEqual(check(self.case)["status"], "clean")

    def test_denial_replays(self):
        self.case["commands"].append(dict(self.case["commands"][-1],seq=5,result="replay"))
        self.assertEqual(check(self.case)["status"], "clean")

    def test_bad_order(self):
        self.case["commands"][0]["seq"] = 2
        self.assertRaises(ValueError, check, self.case)

    def test_duplicate_export_ids(self):
        self.case["effects"].append(self.case["effects"][0])
        self.assertRaises(ValueError, check, self.case)

    def test_incomplete(self):
        self.assertRaises(ValueError, check, self.fixture("incomplete"))

    def test_cli(self):
        for name, code in [("control",0),("race",1),("incomplete",2)]:
            r = subprocess.run([sys.executable, str(ROOT / "scripts/check.py"),
                                str(ROOT / "examples" / (name + ".json"))], capture_output=True)
            self.assertEqual(r.returncode, code, r.stderr)
            self.assertIn("status", json.loads(r.stdout))

if __name__ == "__main__":
    unittest.main()
