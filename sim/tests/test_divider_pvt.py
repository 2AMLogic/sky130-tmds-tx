"""Negative controls for the divider's cycle-by-cycle verdict."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import divider_pvt as bench


class DivisionTest(unittest.TestCase):
    def setUp(self):
        self.trial = bench.Trial(bench.NOMINAL, 0.5, 1000)
        begin, _ = self.trial.window
        period = self.trial.period
        self.mid, self.high, self.low = [], [], []
        for i in range(bench.OBSERVE):
            at = begin + (i + 0.25) * period
            rising = i % 2 == 0
            self.mid.append((at, "rise" if rising else "fall"))
            rail = self.high if rising else self.low
            rail.extend(
                [
                    (at + 0.1 * period, "rise" if rising else "fall"),
                    (at + 0.9 * period, "fall" if rising else "rise"),
                ]
            )

    def duty(self):
        return bench.output_duty(self.trial, self.mid, self.high, self.low)

    def test_nominal_division(self):
        self.assertAlmostEqual(self.duty(), 50)

    def test_stuck_and_skipped_cycle(self):
        self.mid.pop(3)
        self.assertIsNone(self.duty())
        self.mid.clear()
        self.assertIsNone(self.duty())

    def test_period_error_with_correct_edge_count_and_mean(self):
        at, edge = self.mid[2]
        self.mid[2] = (at + 0.1 * self.trial.period, edge)
        self.assertIsNone(self.duty())

    def test_one_runt_lobe_with_normal_half_rail_crossings(self):
        # Reaches 90% but drops back below it before the center of this high.
        self.high[1] = (self.high[0][0] + 1, "fall")
        self.assertIsNone(self.duty())

    def test_frequency_ceiling_and_failed_nominal_are_independent(self):
        duties = {(t.mhz, t.duty): 50 for t in bench.trials()}
        duties[bench.NOMINAL, 0.5] = None
        verdict, highest, high, low, *_ = bench.format_readings(duties, [1, 1, 1])
        self.assertEqual(verdict, "FAIL")
        self.assertEqual(highest, "≥1942.5")
        self.assertEqual((high, low), ("≤150.0", "≤150.0"))

    def test_truncated_evidence_cannot_generate_a_verdict(self):
        with self.assertRaisesRegex(ValueError, "incomplete crossing"):
            bench.events(
                {"name": "mid", "value": 2, "crossings": {"truncated": True, "times": [1], "edges": ["rise"]}}
            )
