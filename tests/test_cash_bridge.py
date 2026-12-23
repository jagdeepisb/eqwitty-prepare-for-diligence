import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from reconcile import reconcile


class CashBridge(unittest.TestCase):
    def setUp(self):
        self.case = json.loads((ROOT / "examples/cash-bridge.json").read_text())

    def test_complete_handoff(self):
        result = reconcile(self.case)
        self.assertEqual([s["available_after"] for s in result["events"]], [6000, 44000])
        self.assertEqual([result[k] for k in ("opening_available", "minimum_available",
                                             "first_breach", "gap")], [52000, 6000, "2031-06-03", 6000])
        self.assertEqual(result["events"][1]["source"], "E3 line 2")

    def test_delayed_receipt(self):
        self.case["events"].pop()
        self.assertEqual(reconcile(self.case)["ending_available"], 6000)

    def test_same_day_order_changes_trough(self):
        self.case["events"][1]["date"] = "2031-06-03"
        self.assertEqual(reconcile(self.case)["gap"], 6000)
        self.case["events"].reverse()
        self.assertIsNone(reconcile(self.case)["first_breach"])

    def test_opening_breach_without_events(self):
        self.case.update(events=[], floor=53000)
        self.assertEqual(reconcile(self.case)["first_breach"], self.case["as_of"])

    def test_equality_and_negative_projected_cash(self):
        self.case["events"][0]["amount"] = -40000
        self.assertIsNone(reconcile(self.case)["first_breach"])
        self.case["events"][0]["amount"] = -60000
        self.assertEqual(reconcile(self.case)["gap"], 20000)

    def test_invalid_inputs_fail_closed(self):
        invalid = [("kind", "portfolio"), ("entity", " "), ("currency", ""), ("currency", "USD/EUR"), ("floor", True),
                   ("opening_total", 3.2), ("opening_total", -1), ("unavailable", 74000),
                   ("unit", "thousands"), ("as_of", "20310201"), ("events", None), ("floor", -1)]
        for field, value in invalid:
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                reconcile({**self.case, field: value})
        for field, value in [("date", "2031-05-30"), ("date", "2031-02-30"),
                             ("source", ""), ("basis", "guaranteed"), ("amount", True)]:
            case = copy.deepcopy(self.case)
            case["events"][0][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                reconcile(case)
        for data in [[], {}, {**self.case, "unrecognized": 3}]:
            with self.assertRaises(ValueError):
                reconcile(data)
        self.case["events"].reverse()
        with self.assertRaises(ValueError):
            reconcile(self.case)

    def test_cli_preserves_input_and_rejects_invalid_json(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bridge.json"
            for content, success in [(json.dumps(self.case), True), ("{", False),
                                     ('{"kind":"cash","kind":"cash"}', False), ("42", False)]:
                path.write_text(content)
                run = subprocess.run([sys.executable, ROOT / "tools/reconcile.py", path],
                                     text=True, capture_output=True)
                self.assertEqual(run.returncode == 0, success)
                self.assertEqual(path.read_text(), content)
                if success:
                    self.assertEqual(json.loads(run.stdout)["ending_available"], 44000)
                else:
                    self.assertFalse(run.stdout)
                    self.assertTrue(run.stderr)
