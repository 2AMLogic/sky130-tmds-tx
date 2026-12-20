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


def _select(t, v, t_start, t_stop):
    idx = [i for i, ti in enumerate(t) if t_start <= ti <= t_stop]
    if len(idx) < 2:
        raise MetricError("window holds fewer than two samples")
    return t[idx[0]:idx[-1] + 1], v[idx[0]:idx[-1] + 1]


def crossing_times(t, v, level, edge="either", t_start=None, t_stop=None) -> list[float]:
    """Times ``v`` crosses ``level`` (linear interpolation), in order.

    ``edge`` selects ``rise``, ``fall`` or ``either``; ``t_start`` /
    ``t_stop`` bound the search to a window.
    """
    t, v = _check(t, v)
    if t_start is not None or t_stop is not None:
        t, v = _select(t, v, -float("inf") if t_start is None else t_start,
                       float("inf") if t_stop is None else t_stop)
    out = []
    for i in range(1, len(t)):
        a, b = v[i - 1] - level, v[i] - level
        if a == 0 and i > 1:
            continue
        if a == 0 or a * b < 0:
            rising = v[i] > v[i - 1]
            if edge == "either" or (edge == "rise") == rising:
                out.append(t[i - 1] if a == 0 else _interp(t[i - 1], v[i - 1], t[i], v[i], level))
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
    lo, hi = levels(t, v, t_start, t_stop)
    span = hi - lo
    if span <= 0:
        raise MetricError("zero swing: no edge to time")
    if not 0.0 <= low_frac < high_frac <= 1.0:
        raise MetricError("need 0 <= low_frac < high_frac <= 1")
    rising = direction == "rise"
    if not rising and direction != "fall":
        raise MetricError(f"unknown direction {direction!r}")
    first = lo + (low_frac if rising else high_frac) * span
    second = lo + (high_frac if rising else low_frac) * span
    t_first = crossing_times(t, v, first, direction, t_start, t_stop)
    t_second = crossing_times(t, v, second, direction, t_start, t_stop)
    if not t_first or not t_second:
        raise MetricError(f"the window holds no complete {direction} crossing both levels")
    return t_second[0] - t_first[0]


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
