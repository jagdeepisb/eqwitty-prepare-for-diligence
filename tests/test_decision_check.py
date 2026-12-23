import unittest
from fractions import Fraction
from tools.decision_check import retention


class Retention(unittest.TestCase):
    def setUp(self):
        self.base = [("p1", "a", 5), ("p2", "b", 10)]
        self.later = [("p3", "a", 10), ("p4", "c", 5), ("p5", "a", 0)]

    def run_case(self, controls=(2, 15), **changes):
        flags = dict(independent=True, complete_equal_windows=True, identities_reconciled=True,
                     expected_rows=(len(self.base), len(self.later)))
        return retention(self.base, self.later, controls, **(flags | changes))

    def test_control_independence(self):
        self.assertEqual(self.run_case(), Fraction(1, 2))
        for controls in (None, (None, 15), (2, None), (3, 15), (2, 14), (2, "15")):
            self.assertIsNone(self.run_case(controls))
        for field in ("independent", "complete_equal_windows", "identities_reconciled"):
            self.assertIsNone(self.run_case(**{field: False}))
        self.assertIsNone(self.run_case(expected_rows=(2, 4)))

    def test_bad_keys(self):
        for bad in [None, "-", " — ", "N/A", "unknown", "?", "", "TBD", "placeholder"]:
            self.base[0] = ("p1", bad, 5)
            self.assertIsNone(self.run_case())
        self.base[0] = (" P3 ", "a", 5)
        self.assertIsNone(self.run_case())

    def test_reversed_and_empty(self):
        self.later[0] = ("p3", "a", 0)
        self.assertEqual(self.run_case((1, 5)), 0)
        self.later = []
        self.assertEqual(self.run_case((0, 0)), 0)
        self.base = []
        self.assertIsNone(self.run_case((0, 0)))

    def test_more_than_eight_rows(self):
        self.later.extend((f"extra{i}", "a", 1) for i in range(100))
        self.assertEqual(self.run_case((2, 115)), Fraction(1, 2))
        self.later[-1] = self.later[4]
        self.assertIsNone(self.run_case((2, 115)))
