"""Waveform metric extraction for TMDS lane simulations (pure Python).

Independent re-derivation of the figures ``klt sim`` computes inside its
corner decks (``sim/tmds_lane_pvt.py``): differential swing, 20 %-80 % rise
and fall times against the waveform's own low/high levels, intra-pair
crossing skew, and the folded eye opening. Standard library only, so the
unit tests in ``sim/tests/`` run anywhere Python does, with or without pytest.

Every function takes plain sequences of time and voltage samples and treats
the waveform as piecewise linear between samples, which is what a transient
simulation saves. Malformed input (mismatched or empty vectors, non-monotonic
time, an edge that never reaches its levels) raises :class:`MetricError`.
"""

from __future__ import annotations

from math import isfinite

LOW_FRAC = 0.2
HIGH_FRAC = 0.8


class MetricError(ValueError):
    """The waveform cannot yield the requested metric."""


def _check(t, v) -> tuple[list, list]:
    """Validate two aligned waveforms and return them as lists."""
    t, v = list(t), list(v)
    if len(t) != len(v):
        raise MetricError(f"time and voltage differ in length: {len(t)} vs {len(v)}")
    if len(t) < 2:
        raise MetricError("need at least two samples")
    prev = None
    for ti, vi in zip(t, v):
        if not isfinite(ti) or not isfinite(vi):
            raise MetricError("non-finite sample")
        if prev is not None and ti <= prev:
            raise MetricError("time is not strictly increasing")
        prev = ti
    return t, v


def _interp(t0, v0, t1, v1, level):
    if v1 == v0:
        return t0
    return t0 + (level - v0) * (t1 - t0) / (v1 - v0)


def _at(t, v, when):
    """Piecewise-linear value of the trace at ``when`` (inside its range)."""
    for i in range(len(t) - 1):
        if t[i] <= when <= t[i + 1]:
            return v[i] + (v[i + 1] - v[i]) * (when - t[i]) / (t[i + 1] - t[i])
    raise MetricError("window bound outside the waveform")


def _select(t, v, t_start, t_stop):
    """The piecewise-linear trace clipped to ``[t_start, t_stop]``.

    A bound that falls inside a segment adds an interpolated point there, so
    a crossing, level or edge in the partial segment is not lost.
    """
    lo, hi = max(t_start, t[0]), min(t_stop, t[-1])
    if not lo < hi:
        raise MetricError("window holds less than a span of the waveform")
    ts, vs = [lo], [_at(t, v, lo)]
    for ti, vi in zip(t, v):
        if lo < ti < hi:
            ts.append(ti)
            vs.append(vi)
    ts.append(hi)
    vs.append(_at(t, v, hi))
    return ts, vs


def crossing_times(t, v, level, edge="either", t_start=None, t_stop=None) -> list[float]:
    """Times ``v`` crosses ``level`` (linear interpolation), in order.

    ``edge`` selects ``rise``, ``fall`` or ``either``; ``t_start`` /
    ``t_stop`` bound the search to a window.
    """
    t, v = _check(t, v)
    if t_start is not None or t_stop is not None:
        t, v = _select(t, v, -float("inf") if t_start is None else t_start,
                       float("inf") if t_stop is None else t_stop)
    if edge not in ("rise", "fall", "either"):
        raise MetricError(f"unknown edge {edge!r}")
    out = []
    at_start = v[0] == level
    for i, (a, b) in enumerate(zip(v, v[1:])):
        if a == b:
            continue
        # Count the first arrival at a level, including an exact sample.
        # If the trace starts on the level, count its first departure.
        if a < level <= b or b <= level < a or at_start:
            direction = "rise" if b > a else "fall"
            if edge in ("either", direction):
                out.append(_interp(t[i], a, t[i + 1], b, level))
        at_start = False
    return out


def swing_pp(t, v) -> float:
    """Peak-to-peak voltage."""
    t, v = _check(t, v)
    return max(v) - min(v)


def levels(t, v, t_start=None, t_stop=None):
    """The waveform's own low and high level inside a window."""
    t, v = _check(t, v)
    if t_start is not None or t_stop is not None:
        t, v = _select(t, v, -float("inf") if t_start is None else t_start,
                       float("inf") if t_stop is None else t_stop)
    return min(v), max(v)


def edge_time(t, v, direction="rise", t_start=None, t_stop=None,
              low_frac=LOW_FRAC, high_frac=HIGH_FRAC) -> float:
    """20 %-80 % rise (or fall) time of one edge inside a window.

    The levels are fractions of the waveform's own low/high level in the
    window, so the result does not depend on the absolute swing.
    """
    t, v = _check(t, v)
    if direction not in ("rise", "fall"):
        raise MetricError(f"unknown direction {direction!r}")
    if not 0.0 <= low_frac < high_frac <= 1.0:
        raise MetricError("need 0 <= low_frac < high_frac <= 1")
    if t_start is not None or t_stop is not None:
        t, v = _select(t, v, t[0] if t_start is None else t_start,
                       t[-1] if t_stop is None else t_stop)
    if direction == "fall":
        v = [-x for x in v]
        low_frac, high_frac = 1 - high_frac, 1 - low_frac
    lo, hi = min(v), max(v)
    if hi == lo:
        raise MetricError("zero swing: no edge to time")
    first = lo + low_frac * (hi - lo)
    second = lo + high_frac * (hi - lo)
    start = None
    for i, (a, b) in enumerate(zip(v, v[1:])):
        if b < first:
            start = None
        if a <= first <= b and b > a and start is None:
            start = _interp(t[i], a, t[i + 1], b, first)
        if start is not None and a < second <= b:
            return _interp(t[i], a, t[i + 1], b, second) - start
    raise MetricError(f"the window holds no complete {direction} crossing both levels")


def mean_edge_time(t, v, ui, t_start, n_edges, direction="rise",
                   low_frac=LOW_FRAC, high_frac=HIGH_FRAC) -> float:
    """Mean 20 %-80 % time over ``n_edges`` edges of a clock pattern.

    The pattern alternates every UI, so the edges of one direction sit in
    every other UI: UI ``2k`` of ``[t_start, t_start + n_edges * 2 * ui)``.
    An edge missing from any of them is an error, so a silent partial
    average is impossible.
    """
    times = []
    for k in range(n_edges):
        a, b = t_start + 2 * k * ui, t_start + (2 * k + 1) * ui
        try:
            times.append(edge_time(t, v, direction, a, b, low_frac, high_frac))
        except MetricError as exc:
            raise MetricError(f"UI {k} starting at {a:g} s has no complete {direction}: {exc}") from None
    return sum(times) / len(times)


def crossing_skew(t, vp, vn, ui, t_start, n_edges=1) -> float:
    """Intra-pair skew: the 50 % rise crossing of ``vp`` minus the 50 % fall
    crossing of ``vn``, averaged over ``n_edges`` clock-pattern UIs (every
    other UI holds a rise/fall pair). Negative when the rising line leads.
    """
    t, vp = _check(t, vp)
    _, vn = _check(t, vn)
    out = []
    for k in range(n_edges):
        a, b = t_start + 2 * k * ui, t_start + (2 * k + 1) * ui
        lop, hip = levels(t, vp, a, b)
        lon, hin = levels(t, vn, a, b)
        tr = crossing_times(t, vp, lop + 0.5 * (hip - lop), "rise", a, b)
        tf = crossing_times(t, vn, lon + 0.5 * (hin - lon), "fall", a, b)
        if not tr or not tf:
            raise MetricError(f"UI {k} starting at {a:g} s lacks a rise/fall crossing pair")
        out.append(tr[0] - tf[0])
    return sum(out) / len(out)


def _sample(t, v, when):
    """Linear interpolation of ``v`` at ``when`` (inside the time range)."""
    lo, hi = 0, len(t) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if t[mid] <= when:
            lo = mid
        else:
            hi = mid
    if t[lo] <= when <= t[hi]:
        return v[lo] + (v[hi] - v[lo]) * (when - t[lo]) / (t[hi] - t[lo])
    raise MetricError("sampling instant outside the waveform")


def eye_opening(t, v, ui, n_ui, t_start, phases=64):
    """Folded eye of a NRZ waveform: ``(height, width)``.

    The window ``[t_start, t_start + n_ui * ui)`` is folded into ``n_ui``
    unit intervals and sampled at ``phases`` instants per UI; the decision
    level is the midpoint of the window's own low/high level. Height is the
    widest vertical opening over the sampling phases (lowest high sample
    minus highest low sample); width is the largest circular gap between
    the phases at which the waveform crosses the decision level, i.e. the
    horizontal opening at that level. A waveform with no swing has no eye.
    """
    t, v = _check(t, v)
    if n_ui < 2 or phases < 2:
        raise MetricError("need n_ui >= 2 and phases >= 2")
    t_stop = t_start + n_ui * ui
    lo, hi = levels(t, v, t_start, t_stop)
    span = hi - lo
    if span <= 0:
        return 0.0, 0.0
    mid = lo + 0.5 * span
    step = ui / phases
    height = float("-inf")
    for p in range(phases):
        high, low = [], []
        for k in range(n_ui):
            value = _sample(t, v, t_start + k * ui + p * step)
            (high if value >= mid else low).append(value)
        if high and low:
            height = max(height, min(high) - max(low))
    if height == float("-inf"):
        # No sampling phase sees both a high and a low sample: the data
        # never separates, so the eye is closed.
        return 0.0, 0.0
    crossings = sorted(((tc - t_start) % ui) for tc in crossing_times(t, v, mid, t_start=t_start, t_stop=t_stop))
    if not crossings:
        return height, 0.0
    gaps = [b - a for a, b in zip(crossings, crossings[1:])] + [ui - crossings[-1] + crossings[0]]
    return height, max(gaps)


def differential(t, vp, vn) -> list[float]:
    """``vp - vn`` sample by sample."""
    t, vp = _check(t, vp)
    _, vn = _check(t, vn)
    return [a - b for a, b in zip(vp, vn)]
