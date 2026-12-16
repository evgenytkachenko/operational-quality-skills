import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sample(name="clean"):
    return json.loads((HERE / "examples" / (name + ".json")).read_text())


def cli(path):
    with tempfile.TemporaryDirectory() as cwd:
        result = subprocess.run([sys.executable, str(HERE / "check.py"), str(path)],
                                cwd=cwd, capture_output=True, text=True, timeout=5)
    if result.stderr:
        raise AssertionError(result.stderr)
    return result.returncode, json.loads(result.stdout)


def cli_data(value):
    with tempfile.TemporaryDirectory() as root:
        path = Path(root) / "batch.json"
        path.write_text(json.dumps(value))
        return cli(path)


class ReconnectCLI(unittest.TestCase):
    def test_clean(self):
        code, report = cli(HERE / "examples/clean.json")
        self.assertEqual((code, report["status"], report["sales"], report["findings"]),
                         (0, "checked", 2, []))

    def test_reconnect_replay(self):
        code, report = cli(HERE / "examples/replay-fault.json")
        self.assertEqual((code, report["status"]), (1, "findings"))
        self.assertEqual([row["code"] for row in report["findings"]],
                         ["capture_duplicated", "capture_amount_mismatch",
                          "inventory_quantity_mismatch"])
        self.assertTrue(all(row["sale_id"] == "offline-041" for row in report["findings"]))

    def test_partial(self):
        code, report = cli(HERE / "examples/partial.json")
        self.assertEqual((code, report["status"]), (2, "incomplete"))
        self.assertNotIn("findings", report)
        self.assertEqual({g["reason"] for g in report["gaps"]},
                         {"different_cutoff", "partial_export"})

    def test_order_exists_but_capture_missing(self):
        evidence = sample()
        evidence["sources"]["payments"]["rows"].pop()
        code, report = cli_data(evidence)
        self.assertEqual((code, report["findings"][0]["code"]), (1, "capture_missing"))

    def test_same_total_different_sale_fails(self):
        evidence = sample()
        evidence["sources"]["payments"]["rows"][-1]["sale_id"] = "different-sale"
        code, report = cli_data(evidence)
        self.assertEqual(code, 1)
        self.assertEqual({x["code"] for x in report["findings"]},
                         {"capture_missing", "unmatched_sale_effect"})

    def test_wrong_batch_is_incomplete(self):
        evidence = sample()
        evidence["sources"]["orders"]["batch"] = "another-register"
        code, report = cli_data(evidence)
        self.assertEqual((code, report["status"]), (2, "incomplete"))
        self.assertEqual(report["gaps"], [{"source":"orders", "reason":"different_batch"}])

    def test_missing_export_is_incomplete(self):
        evidence = sample()
        del evidence["sources"]["inventory"]
        code, report = cli_data(evidence)
        self.assertEqual((code, report["status"]), (2, "incomplete"))
        self.assertEqual(report["gaps"], [{"source":"inventory", "reason":"missing_export"}])

    def test_duplicate_source_row_is_invalid_not_double_charge_proof(self):
        evidence = sample()
        rows = evidence["sources"]["payments"]["rows"]
        rows.append(rows[0])
        code, report = cli_data(evidence)
        self.assertEqual((code, report["status"]), (2, "invalid"))

    def test_boolean_money_rejected(self):
        evidence = sample()
        evidence["sources"]["payments"]["rows"][0]["cents"] = True
        code, report = cli_data(evidence)
        self.assertEqual((code, report["status"]), (2, "invalid"))

    def test_order_of_exports_does_not_change_result(self):
        evidence = sample("replay-fault")
        for source in evidence["sources"].values():
            source["rows"].reverse()
        self.assertEqual(cli_data(evidence), cli(HERE / "examples/replay-fault.json"))
