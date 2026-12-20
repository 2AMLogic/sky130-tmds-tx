"""Unit tests for sim/metrics.py on synthetic waveforms (no simulator).

Run with ``python3 -m unittest discover -s sim/tests`` or ``pytest sim/tests``.
"""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import metrics  # noqa: E402

UI = 1.0e-9            # a 1 ns unit interval keeps the arithmetic readable
STEP = 0.5e-12         # 0.5 ps sample step
LO, HI = 2.8, 3.3      # a 500 mV single-ended swing


def rc_edge(tau):
    """v(t) over one UI: a rise with RC time constant ``tau`` then a fall."""
    def edge(t, start, rising):
        x = t - start
        if x <= 0:
            return LO if rising else HI
        a = 1.0 - math.exp(-x / tau)
        return LO + (HI - LO) * (a if rising else 1.0 - a)
    return edge


def clock_pattern(n_ui, tau, start=0.0, delay=0.0):
    """Time and voltage of a 1010.. pattern with RC edges (rises on even UIs)."""
    shape = rc_edge(tau)
    ts, vs = [], []
    t = start
    while t < start + n_ui * UI:
        k = int((t - start) / UI)
        vs.append(shape(t + delay, start + k * UI, k % 2 == 0))
        ts.append(t)
        t += STEP
    return ts, vs


def complement(v, delay_steps=0):
    """The other line of the pair: the complement of ``v``, optionally lagged."""
    lagged = [v[0]] * delay_steps + v[:-delay_steps] if delay_steps else v
    return [HI + LO - x for x in lagged]


def nrz_lowpass(n_ui, tau, bits, step=STEP):
    """Differential NRZ waveform of ``bits`` (one per UI, bit 1 low) through a
    first-order RC low-pass of time constant ``tau``."""
    ts, vd = [], []
    v = (1 - 2 * bits[0]) * (HI - LO)
    k = dt = 0
    alpha = 1.0 - math.exp(-step / tau)
    while k < n_ui * (UI / step):
        target = (1 - 2 * bits[min(int(k * step / UI), n_ui - 1)]) * (HI - LO)
        v += (target - v) * alpha
        ts.append(k * step)
        vd.append(v)
        k += 1
    return ts, vd


class SwingTests(unittest.TestCase):
    def test_swing_is_peak_to_peak(self):
        t, v = clock_pattern(4, 100e-12)
        self.assertAlmostEqual(metrics.swing_pp(t, v), HI - LO, places=9)

    def test_differential_swing_doubles(self):
        t, vp = clock_pattern(4, 100e-12)
        vn = complement(vp)
        self.assertAlmostEqual(metrics.swing_pp(t, metrics.differential(t, vp, vn)),
                               2 * (HI - LO), places=9)


class EdgeTimeTests(unittest.TestCase):
    def test_exact_threshold_sample(self):
        self.assertEqual(metrics.crossing_times([0, 1, 2], [0, 0.5, 1], 0.5, "rise"), [1])
        self.assertEqual(metrics.crossing_times(range(4), [1, 0.5, 0.5, 0], 0.5, "fall"), [1])
        self.assertEqual(metrics.edge_time(range(6), range(6)), 3)

    def test_skips_incomplete_edges(self):
        self.assertAlmostEqual(metrics.edge_time(range(5), [0.5, 1, 0, 0.5, 1]), 1.2)
        self.assertAlmostEqual(metrics.edge_time(range(5), [1, 0.6, 1, 0.5, 0], "fall"), 1.2)
        with self.assertRaises(metrics.MetricError):
            metrics.edge_time(range(4), [0.5, 1, 0, 0.5])

    def test_rc_edge_matches_closed_form(self):
        tau = 100e-12
        t, v = clock_pattern(4, tau)
        expected = tau * math.log(0.8 / 0.2)
        rise = metrics.edge_time(t, v, "rise", 0.0, UI)
        fall = metrics.edge_time(t, v, "fall", UI, 2 * UI)
        self.assertAlmostEqual(rise, expected, delta=STEP)
        self.assertAlmostEqual(fall, expected, delta=STEP)

    def test_levels_are_relative_to_the_waveform(self):
        # a half-size swing still reports the same 20 %-80 % time
        tau = 100e-12
        t, v = clock_pattern(4, tau)
        scaled = [LO + (x - LO) * 0.5 for x in v]
        self.assertAlmostEqual(metrics.edge_time(t, scaled, "rise", 0.0, UI),
                               tau * math.log(4), delta=STEP)

    def test_mean_over_edges(self):
        tau = 80e-12
        t, v = clock_pattern(12, tau)
        mean = metrics.mean_edge_time(t, v, UI, 0.0, 6, "rise")
        self.assertAlmostEqual(mean, tau * math.log(4), delta=STEP)

    def test_window_with_the_wrong_edge_is_an_error(self):
        # the first UI holds a rise; asking for a fall there must not pass
        t, v = clock_pattern(4, 100e-12)
        with self.assertRaises(metrics.MetricError):
            metrics.edge_time(t, v, "fall", 0.0, UI)

    def test_flat_waveform_is_an_error(self):
        with self.assertRaises(metrics.MetricError):
            metrics.edge_time([0.0, 1e-12, 2e-12], [1.0, 1.0, 1.0], "rise")

    def test_wrong_direction_name_is_an_error(self):
        t, v = clock_pattern(4, 100e-12)
        with self.assertRaises(metrics.MetricError):
            metrics.edge_time(t, v, "sideways", 0.0, UI)


class SkewTests(unittest.TestCase):
    def test_injected_skew_is_recovered(self):
        tau = 100e-12
        t, vp = clock_pattern(8, tau)
        vn = complement(vp, delay_steps=100)   # 100 steps of 0.5 ps: the falling line lags 50 ps
        self.assertAlmostEqual(metrics.crossing_skew(t, vp, vn, UI, 0.0, 4), -50e-12, delta=STEP)

    def test_aligned_pair_has_zero_skew(self):
        t, vp = clock_pattern(8, 100e-12)
        vn = complement(vp)
        self.assertAlmostEqual(metrics.crossing_skew(t, vp, vn, UI, 0.0, 4), 0.0, delta=STEP)


class EyeTests(unittest.TestCase):
    def test_open_eye_of_a_fast_pattern(self):
        bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1] * 4
        t, vd = nrz_lowpass(len(bits), 60e-12, bits, step=2e-12)
        height, width = metrics.eye_opening(t, vd, UI, len(bits), 0.0, phases=50)
        self.assertLessEqual(height, 2 * (HI - LO) + 1e-12)   # never wider than the swing
        self.assertGreater(height, 0.95 * 2 * (HI - LO))      # settled by the UI centre
        self.assertLessEqual(width, UI)                      # never wider than a unit interval
        self.assertGreater(width, 0.9 * UI)                  # and open for most of it

    def test_closed_eye_of_a_sluggish_pattern(self):
        # negative case: a time constant far longer than the UI nearly closes it
        bits = [1, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 0, 1, 0, 0, 1] * 4
        swing = 2 * (HI - LO)
        t, vd = nrz_lowpass(len(bits), 10 * UI, bits, step=5e-12)
        height, width = metrics.eye_opening(t, vd, UI, len(bits), 0.0, phases=50)
        self.assertLess(height, 0.05 * swing)
        self.assertLess(width, 0.9 * UI)   # crossings spread away from one phase
        # and an exactly decision-level waveform has no opening at all
        flat = [0.0] * 200
        self.assertEqual(metrics.eye_opening([i * 1e-12 for i in range(200)], flat, 20e-12, 10, 0.0),
                         (0.0, 0.0))

    def test_trace_with_no_data_separation_is_a_closed_eye(self):
        # every UI repeats the same pulse, so no phase holds both a high and a low sample
        v = [0.0, 1.0, 0.0, 0.0] * 4 + [0.0]
        t = [0.25 * i for i in range(len(v))]
        self.assertEqual(metrics.eye_opening(t, v, 1, 4, 0, phases=4), (0.0, 0.0))


class WindowEdgeTests(unittest.TestCase):
    """Crossings, levels and edges in the partial segments at a window's ends."""

    T = [0.0, 1.0, 2.0, 3.0]

    def test_crossing_in_a_partial_first_segment_is_kept(self):
        # the trace crosses 0.5 at t = 0.5, between samples; the window starts at 0.25
        self.assertEqual(metrics.crossing_times(self.T, [0, 1, 1, 1], 0.5, "rise", 0.25, 2.1), [0.5])

    def test_crossing_in_a_partial_last_segment_is_kept(self):
        self.assertEqual(metrics.crossing_times(self.T, [1, 1, 1, 0], 0.5, "fall", 0.0, 2.75), [2.5])

    def test_crossing_clipped_out_by_the_window_is_dropped(self):
        # negative case: the window starts after the crossing at 0.5
        self.assertEqual(metrics.crossing_times(self.T, [0, 1, 1, 1], 0.5, "rise", 0.75, 2.1), [])
        self.assertEqual(metrics.crossing_times(self.T, [0, 1, 1, 1], 0.5, "rise", 0.0, 0.4), [])

    def test_levels_see_the_interpolated_bounds(self):
        lo, hi = metrics.levels(self.T, [0, 1, 1, 1], 0.25, 0.75)
        self.assertAlmostEqual(lo, 0.25)
        self.assertAlmostEqual(hi, 0.75)

    def test_edge_time_inside_one_segment(self):
        # a 0-to-1 ramp over 1 s, windowed strictly inside it: 20 %-80 % of the window's own span
        self.assertAlmostEqual(metrics.edge_time(self.T, [0, 1, 1, 1], "rise", 0.2, 0.8), 0.6 * 0.6)

    def test_window_outside_the_waveform_is_an_error(self):
        with self.assertRaises(metrics.MetricError):
            metrics.crossing_times(self.T, [0, 1, 1, 1], 0.5, "rise", 4.0, 5.0)
        with self.assertRaises(metrics.MetricError):
            metrics.crossing_times(self.T, [0, 1, 1, 1], 0.5, "rise", 1.0, 1.0)


class MalformedInputTests(unittest.TestCase):
    def test_non_monotonic_time_is_rejected(self):
        with self.assertRaises(metrics.MetricError):
            metrics.swing_pp([0.0, 2e-12, 1e-12], [0.0, 1.0, 2.0])

    def test_mismatched_lengths_are_rejected(self):
        with self.assertRaises(metrics.MetricError):
            metrics.swing_pp([0.0, 1e-12], [0.0])

    def test_too_few_samples_are_rejected(self):
        with self.assertRaises(metrics.MetricError):
            metrics.swing_pp([0.0], [0.0])

    def test_non_finite_sample_is_rejected(self):
        with self.assertRaises(metrics.MetricError):
            metrics.swing_pp([0.0, 1e-12], [0.0, float("nan")])


if __name__ == "__main__":
    unittest.main()
