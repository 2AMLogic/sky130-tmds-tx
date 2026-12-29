"""cocotb testbench for the SKY130 digital top, ``rtl/tmds_tx_digital.v``.

The top is three ``tmds_encoder`` + ``tmds_serializer`` data lanes and a
fourth serializer forwarding the TMDS clock character. What it adds over the
two module benches is the *handoff*: four lanes side by side, each handing
the custom final 2:1 multiplexer five 2-bit words per pixel period on a
half-rate clock. This bench reconstructs every 10-bit character from those
five ordered pairs and compares it bit for bit, LSB first, from reset
through blanking into active video -- with three *independently driven*
data lanes, so a lane that reads another lane's inputs cannot pass.

How the bench observes the handoff
----------------------------------
There is no final multiplexer to simulate (it is custom work tracked
separately), so the bench models it: for every ``clk_half`` cycle it samples
``ser[0]`` in the middle of the high half and ``ser[1]`` in the middle of
the low half. Those two samples are the two bits the multiplexer would put
on the wire in that cycle, in that order. Everything below is checked on
that sampled stream; the per-frame word reconstruction uses the same samples
paired up.

Timing, and why the expected stream is exact rather than searched for
---------------------------------------------------------------------
This is the 720p60 functional test, at the real rates: the simulator runs
at 100 fs precision (``runner.py`` sets 1 ns / 100 fs), at which the bit
period is 1346.8 ps, the pixel period exactly ten of those (13468.0 ps),
and the half-rate pair cadence two (2693.6 ps) -- 742.5 MHz, 74.25 MHz and
371.25 MHz to within a part per million (the exact periods are 1346.8013,
13468.01 and 2693.60 ps). Nothing is rounded to a whole picosecond, as the
module benches round theirs, and ``test_timebase_is_720p60`` measures the
periods off the driven clocks to prove it rather than assume it. Reset is released the way the top's contract says it must be -- after a
``clk_pix`` rising edge and before the ``clk_bit`` edge one bit period
later -- so the phase of ``clk_half`` against ``clk_pix`` is fixed and every
pair's time is known: pair ``k`` of the character for pixel period ``j`` is
on ``ser`` from ``(10 j + 5 + 2 k)`` bit periods after the release edge.
The bench therefore predicts the *whole* stream, including the two all-zero
pairs the half-rate register emits before the first character and the four
control characters the encoder pipeline flushes, and asserts the sampled
stream equals it position for position. The module benches search for an
alignment offset instead; here an offset would hide exactly the
lane-to-lane misalignment this bench exists to catch.

Absolute frequency is still only a label on the waveform: this shows
function at the 720p60 periods, not that the logic closes timing there.

Running with back-annotated delays
---------------------------------
Five plusargs, all in ticks of 100 fs, exist for the SDF leg
(``gate_level/sdf/``). Left out, as every other leg leaves them, the bench
drives and samples exactly as described above.

``+t_bit=``
    The ``clk_bit`` period; every other period follows from it.
``+sample_delay=``
    Added to both sample points of the modelled multiplexer. The DUT's ``ser``
    settles later, relative to its own ``clk_half`` output, than the middle of
    the half cycle.
``+clk_lag=``
    The most a ``clk_half`` output may lag the ideal ``clk_bit`` edge. Reads of
    ``clk_half`` move later by this much, and the edge times are bounded by it.
``+clear_delay=``
    How long ``rst`` takes to reach ``ser`` in the mid-stream reset test.
``+quiet=``
    How long the clocks are held low, with reset asserted and inputs idle,
    before they start in each test. Without it a test's first inputs move on
    its first clock edge, and the restarted clocks can cut a pulse short.

Expected values and pair order do not depend on any of them.

Negative control (Leg 3) is not in this file: runner.py runs this same test
module, unmodified, against negative_control/tmds_tx_digital_broken.v, whose
lane 1 encoder reads lane 0's data bus, and asserts it fails.
"""

from __future__ import annotations

import random
import sys
from itertools import pairwise
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import cocotb  # noqa: E402
import handoff_model as model  # noqa: E402
from cocotb.clock import Clock  # noqa: E402
from cocotb.triggers import FallingEdge, RisingEdge, Timer  # noqa: E402
from cocotb.utils import get_sim_time  # noqa: E402

# The simulator's time precision, set by runner.py (1 ns / 100 fs). Every
# period below is an integer number of these ticks, so each is exact.
TICK_FS = 100

# 720p60 in ticks of 100 fs: the 742.5 MHz bit period is 1346.8013 ps, so
# 1346.8 ps = 13468 ticks to 100 fs; the pixel period is exactly ten of
# them, and the half-rate pair cadence is two.
T_BIT = int(cocotb.plusargs.get("t_bit", 13468))
T_PIX = 10 * T_BIT
T_HALF = 2 * T_BIT

#: Where reset is released: after the ``clk_pix`` rising edge R0, and before
#: the ``clk_bit`` edge one bit period later (the top's reset contract).
RELEASE_DELAY = T_BIT // 4

#: Reading a register right after its clock edge can return the pre-edge
#: value on Icarus; every read is moved this far past the edge instead.
SETTLE = T_BIT // 4

# Delay allowances, all zero-delay values unless a plusarg says otherwise.
SAMPLE_DELAY = int(cocotb.plusargs.get("sample_delay", 0))
CLK_LAG = int(cocotb.plusargs.get("clk_lag", 0))
CLEAR_DELAY = int(cocotb.plusargs.get("clear_delay", 1))
QUIET = int(cocotb.plusargs.get("quiet", 0))

DATA_LANES = (0, 1, 2)
CLOCK_LANE = "clk"
ALL_LANES = ("0", "1", "2", CLOCK_LANE)

#: Symbols driven per lane in the long run.
N_SYMBOLS = 300


def _now() -> int:
    """Simulation time in ticks."""
    return round(get_sim_time(unit="fs")) // TICK_FS


def _wait(ticks: int) -> Timer:
    return Timer(ticks * TICK_FS, unit="fs")


def _ps(ticks: int) -> str:
    return f"{ticks * TICK_FS / 1000:.1f} ps"


def _mhz(ticks: int) -> float:
    return 1e9 / (ticks * TICK_FS)


def make_symbols(n: int, seeds: tuple[int, int, int]) -> list[tuple[model.Symbol, ...]]:
    """``n`` rows of three lane symbols for the ``n`` ``clk_pix`` edges after
    a release. Each lane has its own generator and its own burst lengths, so
    the three lanes are in different places in their active/blanking
    structure at almost every edge. Blanking draws its control token from a
    bag that holds all four tokens, so every lane carries all four DVI
    control tokens; ``data`` during blanking and ``ctrl`` during active video
    are don't-cares to the encoder and are driven randomly to show that.
    """
    rngs = [random.Random(seed) for seed in seeds]
    bags: list[list[int]] = [[] for _ in DATA_LANES]
    left = [0] * len(DATA_LANES)
    active = [True] * len(DATA_LANES)
    rows: list[tuple[model.Symbol, ...]] = []
    for _ in range(n):
        row: list[model.Symbol] = []
        for lane, rng in enumerate(rngs):
            if left[lane] == 0:
                active[lane] = not active[lane]
                left[lane] = rng.randint(1, 48) if active[lane] else rng.randint(1, 10)
            left[lane] -= 1
            data = rng.randrange(256)
            if active[lane]:
                row.append((1, rng.randrange(4), data))
            else:
                if not bags[lane]:
                    bags[lane] = [0, 1, 2, 3]
                    rng.shuffle(bags[lane])
                row.append((0, bags[lane].pop(), data))
        rows.append(tuple(row))
    return rows


def lane_symbols(symbols: list[tuple[model.Symbol, ...]], lane: int) -> list[model.Symbol]:
    return [row[lane] for row in symbols]


class Top:
    """Stimulus and observation around the DUT, shared by every test."""

    def __init__(self, dut) -> None:
        self.dut = dut
        self._bit = Clock(dut.clk_bit, T_BIT * TICK_FS, unit="fs")
        self._pix = Clock(dut.clk_pix, T_PIX * TICK_FS, unit="fs")

    def start_clocks(self) -> None:
        # Both go high at the same instant, so every clk_pix rising edge
        # coincides with a clk_bit rising edge: the 10:1, edge-aligned
        # relationship the top's contract assumes.
        if QUIET:
            self.dut.rst.value = 1
            self.drive(((0, 0, 0),) * len(DATA_LANES))
            cocotb.start_soon(self._start_after_quiet())
            return
        self._bit.start()
        self._pix.start()

    async def _start_after_quiet(self) -> None:
        await _wait(QUIET // 2)
        self.dut.clk_bit.value = 0
        self.dut.clk_pix.value = 0
        await _wait(QUIET - QUIET // 2)
        self._bit.start()
        self._pix.start()

    def stop_clocks(self) -> None:
        self._bit.stop()
        self._pix.stop()

    def ser(self, lane: str):
        return getattr(self.dut, f"ser_{lane}")

    def clk_half(self, lane: str):
        return getattr(self.dut, f"clk_half_{lane}")

    def drive(self, row: tuple[model.Symbol, ...]) -> None:
        for lane, (de, ctrl, data) in zip(DATA_LANES, row):
            getattr(self.dut, f"de_{lane}").value = de
            getattr(self.dut, f"ctrl_{lane}").value = ctrl
            getattr(self.dut, f"data_{lane}").value = data

    async def assert_reset(self) -> None:
        """Asynchronous assertion, with the pixel side idle."""
        self.dut.rst.value = 1
        self.drive(((0, 0, 0),) * len(DATA_LANES))
        await _wait(QUIET + SETTLE + CLK_LAG)

    async def release_reset(self) -> int:
        """Release per the contract and return the sim time of R0.

        Reset is held across four whole pixel periods, then released just
        after the fifth ``clk_pix`` rising edge (R0), a quarter bit period
        later -- after R0, before the next ``clk_bit`` edge. The encoders
        sample R0 with reset still asserted; the first ``clk_bit`` edge that
        sees reset released raises every lane's ``clk_half``.
        """
        for _ in range(4):
            await RisingEdge(self.dut.clk_pix)
        await RisingEdge(self.dut.clk_pix)
        t0 = _now()
        await _wait(RELEASE_DELAY)
        self.dut.rst.value = 0
        return t0

    def start_driver(self, symbols: list[tuple[model.Symbol, ...]]) -> None:
        cocotb.start_soon(self._drive(symbols))

    async def _drive(self, symbols: list[tuple[model.Symbol, ...]]) -> None:
        """Present symbol ``i`` half a pixel period after the ``i``-th
        ``clk_pix`` rising edge after release, so it is sampled by edge
        ``i + 1`` -- mid-cycle, far from the sampling edge."""
        for row in symbols:
            await FallingEdge(self.dut.clk_pix)
            self.drive(row)

    def start_mux_model(self, lane: str, need: int) -> list[model.Pair]:
        """Model the final 2:1 multiplexer on ``lane``: one ``(ser[0],
        ser[1])`` pair per ``clk_half`` cycle, each bit sampled in the middle
        of its half. Returns the list the samples land in."""
        samples: list[model.Pair] = []
        cocotb.start_soon(self._mux_model(lane, samples, need))
        return samples

    async def _mux_model(self, lane: str, samples: list[model.Pair], need: int) -> None:
        ser, clk = self.ser(lane), self.clk_half(lane)

        async def sample_cycle() -> None:
            await _wait(T_BIT // 2 + SAMPLE_DELAY)  # middle of the high half
            lo = int(ser.value) & 1
            await _wait(T_BIT)  # middle of the low half
            hi = (int(ser.value) >> 1) & 1
            samples.append((lo, hi))

        # One sampler per cycle: with +sample_delay the second sample of a
        # cycle can fall after the next rising edge.
        for _ in range(need):
            await RisingEdge(clk)
            cocotb.start_soon(sample_cycle())

    def start_edge_log(self, lane: str, n: int) -> list[tuple[int, int]]:
        """Record ``(time, level)`` of the next ``n`` changes of clk_half_x."""
        log: list[tuple[int, int]] = []
        cocotb.start_soon(self._edge_log(self.clk_half(lane), log, n))
        return log

    async def _edge_log(self, signal, log: list[tuple[int, int]], n: int) -> None:
        while len(log) < n:
            await signal.value_change
            log.append((_now(), int(signal.value)))


async def _first_rise(signal) -> int:
    """The time of the next rising edge of ``signal``."""
    await RisingEdge(signal)
    return _now()


async def _collect(samples: dict[str, list[model.Pair]], need: int) -> dict[str, list[model.Pair]]:
    """Wait until every lane's mux model has ``need`` pairs, bounded in time."""
    start = _now()
    budget = (2 * need + 40) * T_BIT
    while any(len(s) < need for s in samples.values()):
        if _now() - start > budget:
            raise AssertionError(
                "clk_half stopped or slowed: "
                + ", ".join(f"lane {lane} {len(s)}/{need}" for lane, s in samples.items())
            )
        await _wait(T_HALF)
    return {lane: list(s[:need]) for lane, s in samples.items()}


async def run_segment(top: Top, symbols: list[tuple[model.Symbol, ...]]):
    """Drive ``symbols`` after a release and return ``(pairs by lane, frames)``
    once every lane has been sampled through the last frame."""
    frames = model.FLUSH_FRAMES + len(symbols)
    need = model.STARTUP_PAIRS + model.PAIRS_PER_FRAME * frames
    samples = {lane: top.start_mux_model(lane, need) for lane in ALL_LANES}
    top.start_driver(symbols)
    pairs = await _collect(samples, need)
    return pairs, frames


def _fmt(word: int) -> str:
    return f"0b{word:010b} (0x{word:03x})"


def check_lane(
    lane: str,
    pairs: list[model.Pair],
    characters: list[int],
    symbols: list[model.Symbol] | None = None,
) -> None:
    """Assert ``pairs`` is exactly the handoff of ``characters`` after a
    reset release, pair by pair and bit by bit.

    Checked twice on the same samples, so a failure is reported where it is
    easiest to read: per frame, by reconstructing the 10-bit character from
    its five ordered pairs, and over the whole wire-order bit stream.
    """
    expected_pairs = model.pairs_for(characters)
    assert len(pairs) == len(expected_pairs), (
        f"lane {lane}: {len(pairs)} pairs captured, {len(expected_pairs)} expected"
    )

    startup = pairs[: model.STARTUP_PAIRS]
    assert startup == [(0, 0)] * model.STARTUP_PAIRS, (
        f"lane {lane}: the {model.STARTUP_PAIRS} half-rate cycles before the first "
        f"character must carry 00, got {startup}"
    )

    for j, expected in enumerate(characters):
        base = model.STARTUP_PAIRS + model.PAIRS_PER_FRAME * j
        frame_pairs = pairs[base : base + model.PAIRS_PER_FRAME]
        want_pairs = expected_pairs[base : base + model.PAIRS_PER_FRAME]
        got_word = model.word_of(frame_pairs)
        if got_word == expected:
            continue
        k = next(i for i in range(model.PAIRS_PER_FRAME) if frame_pairs[i] != want_pairs[i])
        t_from = model.pair_start(j, k, T_BIT)
        origin = ""
        if symbols is not None and j >= model.FLUSH_FRAMES:
            de, ctrl, data = symbols[j - model.FLUSH_FRAMES]
            kind = "active video" if de else f"blanking, ctrl={ctrl:#04b}"
            origin = f"; symbol sampled at clk_pix edge {j - model.FLUSH_FRAMES + 1}: {kind}, data=0x{data:02x}"
        raise AssertionError(
            f"lane {lane}, frame {j}{origin}\n"
            f"  expected character {_fmt(expected)}, pairs {want_pairs}\n"
            f"  reconstructed         {_fmt(got_word)}, pairs {frame_pairs}\n"
            f"  first differing pair {k} (bits {2 * k}, {2 * k + 1}): "
            f"got {frame_pairs[k]}, expected {want_pairs[k]}; "
            f"it is on ser from {_ps(t_from)} to {_ps(t_from + T_HALF)} after the release edge"
        )

    got_bits = model.serial_bits(pairs)
    expected_bits = model.serial_bits(expected_pairs)
    for i, (got, want) in enumerate(zip(got_bits, expected_bits)):
        assert got == want, (
            f"lane {lane}: wire bit {i} (frame {i // 10}, bit {i % 10} LSB first) is "
            f"{got}, expected {want}"
        )


def check_all_lanes(pairs: dict[str, list[model.Pair]], symbols: list[tuple[model.Symbol, ...]]):
    """Check the clock lane and the three data lanes against ``symbols``.

    Returns what the run covered, per data lane, so the caller can assert the
    stimulus really exercised blanking and active video.
    """
    frames = model.FLUSH_FRAMES + len(symbols)
    check_lane(CLOCK_LANE, pairs[CLOCK_LANE], model.clock_lane_characters(frames))

    coverage: dict[int, dict[str, object]] = {}
    for lane in DATA_LANES:
        mine = lane_symbols(symbols, lane)
        characters = model.DataLane().characters(mine)
        check_lane(str(lane), pairs[str(lane)], characters, mine)
        coverage[lane] = {
            "active": sum(1 for de, _, _ in mine if de),
            "blank": sum(1 for de, _, _ in mine if not de),
            "ctrl_tokens": {ctrl for de, ctrl, _ in mine if not de},
            "words": characters,
        }
    return coverage


@cocotb.test()
async def test_timebase_is_720p60(dut):
    """The clocks really run at 742.5 / 74.25 / 371.25 MHz, to 100 fs.

    (At the default ``+t_bit``; otherwise at the periods that follow from it.)

    The exactness of every other test's timing rests on two facts, and both
    are measured here rather than assumed: the simulator advances in steps
    of exactly 100 fs, and the driven clocks have exactly the periods the
    constants claim. One period of each is timed off the DUT's own pins.
    """
    before = _now()
    try:
        await _wait(1)
    except ValueError as exc:
        raise AssertionError(
            f"the simulator cannot wait 100 fs, so its precision is not 1 ns / 100 fs "
            f"(runner.py sets it): {exc}"
        ) from exc
    assert _now() - before == 1, (
        f"a 100 fs wait advanced {_now() - before} ticks -- the simulator precision is not "
        "1 ns / 100 fs; runner.py sets it"
    )

    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        for name, signal, period in (
            ("clk_bit", dut.clk_bit, T_BIT),
            ("clk_pix", dut.clk_pix, T_PIX),
        ):
            await RisingEdge(signal)
            first = _now()
            for _ in range(10):
                await RisingEdge(signal)
            tenth = _now()
            measured = (tenth - first) / 10
            assert measured == period, f"{name} period is {measured} ticks, expected {period}"
            dut._log.info(
                "%s: %d periods measured as %s (%.4f MHz).",
                name,
                10,
                _ps(period),
                _mhz(period),
            )
        dut._log.info(
            "Half-rate pair cadence: two clk_bit periods = %s (%.2f MHz).",
            _ps(T_HALF),
            _mhz(T_HALF),
        )
    finally:
        top.stop_clocks()


@cocotb.test()
async def test_reset_holds_the_handoff_quiescent(dut):
    """While reset is asserted nothing reaches the handoff, whatever the pixel side does.

    Inputs are deliberately non-idle (active video, random data on all three
    lanes, toggling every pixel period): reset has to win over them. Every
    output pair and every half-rate clock is read twice per bit period, a
    quarter and three quarters of the way in, across six pixel periods.
    """
    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        rng = random.Random(7)
        reads = 0
        for _ in range(6):
            top.drive(tuple((1, rng.randrange(4), rng.randrange(256)) for _ in DATA_LANES))
            for _ in range(10):
                await RisingEdge(dut.clk_bit)
                for quarter in (1, 3):
                    await _wait(SETTLE if quarter == 1 else T_BIT // 2)
                    for lane in ALL_LANES:
                        assert int(top.ser(lane).value) == 0, (
                            f"ser_{lane} = {top.ser(lane).value} while rst is asserted "
                            f"({_now()} ticks)"
                        )
                        assert int(top.clk_half(lane).value) == 0, (
                            f"clk_half_{lane} = {top.clk_half(lane).value} while rst is asserted "
                            f"({_now()} ticks)"
                        )
                    reads += 1
        dut._log.info(
            "Reset: %d reads per output over 60 bit periods, all ser_* = 00 and clk_half_* = 0.",
            reads,
        )
    finally:
        top.stop_clocks()


@cocotb.test()
async def test_four_lane_handoff_bit_exact(dut):
    """Three independent data lanes and the clock lane, reconstructed frame by frame.

    Every character is rebuilt from its five ordered pairs per pixel period
    and compared bit for bit, LSB first, over reset flush, blanking with all
    four control tokens, and active video. The wire-order bit stream each
    lane hands the final multiplexer is compared as well.
    """
    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        await top.release_reset()
        symbols = make_symbols(N_SYMBOLS, seeds=(0x11, 0x22, 0x33))
        pairs, frames = await run_segment(top, symbols)
        coverage = check_all_lanes(pairs, symbols)

        for lane, stat in coverage.items():
            assert stat["active"] >= 30 and stat["blank"] >= 30, (
                f"lane {lane} stimulus did not exercise both active video and blanking: {stat}"
            )
            assert stat["ctrl_tokens"] == {0, 1, 2, 3}, (
                f"lane {lane} did not carry all four control tokens: {stat['ctrl_tokens']}"
            )
        assert set(map(str, coverage)) == {"0", "1", "2"}
        identical = sum(1 for row in symbols if row[0] == row[1] == row[2])
        assert identical < len(symbols) // 10, (
            f"{identical} of {len(symbols)} edges drove the same symbol on all three lanes "
            "-- the lanes are not independently stimulated"
        )

        dut._log.info(
            "Handoff: %d frames per lane x 4 lanes = %d characters reconstructed from "
            "%d ordered pairs each and matched bit for bit, LSB first, after %d start-up pairs.",
            frames,
            4 * frames,
            model.PAIRS_PER_FRAME,
            model.STARTUP_PAIRS,
        )
        for lane, stat in coverage.items():
            dut._log.info(
                "Lane %s: %d active-video frames, %d blanking frames, control tokens %s.",
                lane,
                stat["active"],
                stat["blank"],
                sorted(stat["ctrl_tokens"]),
            )
        first_active = next(
            j
            for j in range(frames)
            if j >= model.FLUSH_FRAMES and symbols[j - model.FLUSH_FRAMES][0][0]
        )
        dut._log.info(
            "Lane 0 frame %d (first active video): character %s -> pairs %s -> wire bits %s.",
            first_active,
            _fmt(coverage[0]["words"][first_active]),
            model.pairs_of(coverage[0]["words"][first_active]),
            model.serial_bits(model.pairs_of(coverage[0]["words"][first_active])),
        )
    finally:
        top.stop_clocks()


@cocotb.test()
async def test_forwarded_clock_lane(dut):
    """The clock lane is a pixel-rate square wave, in phase with clk_pix.

    Through the modelled multiplexer the clock character's LSB-first bits
    are five 0s then five 1s, so the forwarded clock's edges are read off
    the sampled wire stream: a rising edge on every ``clk_pix`` rising edge,
    a falling edge half a pixel period later, 50 % duty, one pixel period
    per cycle -- and each of those edges is checked against the ``clk_pix``
    period measured off the DUT's own clock pin at the start of the run.
    The three data lanes run their own active/blanking stream meanwhile, to
    show the clock lane does not depend on what they carry.
    """
    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        await RisingEdge(dut.clk_pix)
        pix_first = _now()
        for _ in range(10):
            await RisingEdge(dut.clk_pix)
        pix_period = (_now() - pix_first) / 10
        assert pix_period == T_PIX, f"clk_pix period is {pix_period} ticks, expected {T_PIX}"

        t0 = await top.release_reset()
        symbols = make_symbols(N_SYMBOLS, seeds=(0x44, 0x55, 0x66))
        pairs, frames = await run_segment(top, symbols)
        check_lane(CLOCK_LANE, pairs[CLOCK_LANE], model.clock_lane_characters(frames))

        wave = model.serial_bits(pairs[CLOCK_LANE])[2 * model.STARTUP_PAIRS :]
        rises = [i for i in range(1, len(wave)) if wave[i - 1] == 0 and wave[i] == 1]
        falls = [i for i in range(1, len(wave)) if wave[i - 1] == 1 and wave[i] == 0]
        assert rises == [10 * j + 5 for j in range(frames)], f"rising edges at wire bits {rises}"
        assert falls == [10 * j for j in range(1, frames)], f"falling edges at wire bits {falls}"

        def wire_time(index: int) -> int:
            return t0 + (model.FIRST_PAIR_OFFSET + index) * T_BIT

        rise_times = [wire_time(i) for i in rises]
        fall_times = [wire_time(i) for i in falls]
        expected_rises = [t0 + (j + 1) * T_PIX for j in range(frames)]
        expected_falls = [t0 + (j + 1) * T_PIX + T_PIX // 2 for j in range(frames - 1)]
        assert rise_times == expected_rises, (
            f"forwarded rising edges {rise_times[:3]} vs clk_pix {expected_rises[:3]} ticks"
        )
        assert fall_times == expected_falls, (
            f"forwarded falling edges {fall_times[:3]} vs clk_pix {expected_falls[:3]} ticks"
        )

        highs = [f - r for r, f in zip(rise_times, fall_times)]
        lows = [r_next - f for r_next, f in zip(rise_times[1:], fall_times)]
        periods = [b - a for a, b in pairwise(rise_times)]
        assert set(highs) == {T_PIX // 2} and set(lows) == {T_PIX // 2}, "duty is not 50 %"
        assert set(periods) == {pix_period}, "forwarded period is not one clk_pix period"

        dut._log.info(
            "Forwarded clock: %d cycles, period %s (%.2f MHz), high %s, duty %.1f %%, "
            "rising edges on the clk_pix rising edges.",
            len(rise_times),
            _ps(periods[0]),
            _mhz(periods[0]),
            _ps(highs[0]),
            100 * highs[0] / (highs[0] + lows[0]),
        )
    finally:
        top.stop_clocks()


@cocotb.test()
async def test_half_rate_clock_on_every_lane(dut):
    """Each lane's clk_half is clk_bit divided by two, and all four agree.

    Read a quarter and three quarters of the way through each of 41 bit
    periods: every lane's ``clk_half`` is one value for the whole bit
    period, all four lanes carry the same value, and it alternates starting
    high on the first ``clk_bit`` edge after release. The edges of lane 0's
    ``clk_half`` are also logged and timed: the first one bit period after
    the release edge, every later one a bit period after the previous, so
    each lands on a ``clk_bit`` rising edge; high and low one bit period each.
    """
    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        half_edges = top.start_edge_log("0", 21)
        t0 = await top.release_reset()
        levels: list[int] = []
        await RisingEdge(dut.clk_bit)
        await _wait(SETTLE + CLK_LAG)
        for n in range(41):
            if n:
                await _wait(T_BIT - T_BIT // 2)
            early = {lane: int(top.clk_half(lane).value) for lane in ALL_LANES}
            await _wait(T_BIT // 2)
            late = {lane: int(top.clk_half(lane).value) for lane in ALL_LANES}
            assert early == late, f"clk_half changed within a bit period: {early} -> {late}"
            assert len(set(early.values())) == 1, f"lanes' clk_half disagree: {early}"
            levels.append(early["0"])
        assert levels == [(n + 1) % 2 for n in range(len(levels))], (
            f"clk_half is not a divide-by-two starting high: {levels}"
        )

        assert len(half_edges) == 21, f"only {len(half_edges)} clk_half edges logged"
        for n, (t, level) in enumerate(half_edges):
            ideal = t0 + (n + 1) * T_BIT
            assert ideal <= t <= ideal + CLK_LAG, (
                f"clk_half edge {n} at {t}, expected {ideal} to {ideal + CLK_LAG} "
                f"(one bit period after the release edge, then after each previous edge)"
            )
            assert level == (n + 1) % 2, f"clk_half edge {n} went to {level}"
        # Whatever the lag, rising edges and falling edges each repeat exactly.
        for n, ((a, _), (b, _)) in enumerate(zip(half_edges, half_edges[2:])):
            assert b - a == T_HALF, f"clk_half edges {n} and {n + 2} are {b - a} ticks apart"
        lags = [t - (t0 + (n + 1) * T_BIT) for n, (t, _) in enumerate(half_edges)]
        dut._log.info("clk_half_0 lag behind the ideal edge: %s to %s.", _ps(min(lags)), _ps(max(lags)))
        dut._log.info(
            "clk_half on all 4 lanes: period %s (%.2f MHz), high %s, low %s, first rise one bit "
            "period after the release edge, every change one bit period after the previous.",
            _ps(T_HALF),
            _mhz(T_HALF),
            _ps(T_BIT),
            _ps(T_BIT),
        )
    finally:
        top.stop_clocks()


@cocotb.test()
async def test_mid_stream_reset_and_recovery(dut):
    """Reset asserted mid-stream clears the handoff at once and the stream restarts exactly.

    The assertion lands a quarter period into a clk_half cycle, after at
    least one lane was seen carrying a non-zero pair. The pairs must clear
    with no clk_half edge in between (asynchronous datapath reset); the
    dividers clear on the next clk_bit edge. After a release per the
    contract the sampled stream is again the exact prediction, from the
    start-up pairs through the flush and into the new symbols.
    """
    top = Top(dut)
    top.start_clocks()
    try:
        await top.assert_reset()
        await top.release_reset()
        first = make_symbols(60, seeds=(0x71, 0x72, 0x73))
        pairs, _ = await run_segment(top, first)
        check_all_lanes(pairs, first)

        await RisingEdge(top.clk_half("0"))
        await _wait(SETTLE)
        t_assert = _now()
        before = {lane: int(top.ser(lane).value) for lane in ALL_LANES}
        assert any(before.values()), f"no lane carried a non-zero pair before reset: {before}"
        dut.rst.value = 1
        next_bit_edge = cocotb.start_soon(_first_rise(dut.clk_bit))
        await _wait(1)
        assert all(int(top.clk_half(lane).value) == 1 for lane in ALL_LANES), (
            "clk_half was not high a quarter period into its cycle -- the no-edge check is void"
        )
        # The next rising clk_half edge is 2 T_BIT - SETTLE away, so the read
        # below still precedes it.
        assert SETTLE + CLEAR_DELAY < T_HALF, f"+clear_delay={CLEAR_DELAY} is too long"
        if CLEAR_DELAY > 1:
            await _wait(CLEAR_DELAY - 1)
        after = {lane: int(top.ser(lane).value) for lane in ALL_LANES}
        assert all(value == 0 for value in after.values()), (
            f"pairs did not clear on reset assertion: {before} -> {after}"
        )

        edge = await next_bit_edge
        assert edge + SETTLE + CLK_LAG > _now(), "+clear_delay runs past the divider check"
        await _wait(edge + SETTLE + CLK_LAG - _now())
        dividers = {lane: int(top.clk_half(lane).value) for lane in ALL_LANES}
        assert all(value == 0 for value in dividers.values()), (
            f"dividers did not clear on the first clk_bit edge after reset: {dividers}"
        )
        for _ in range(5):
            top.drive(((1, 3, 0xFF), (1, 3, 0xFF), (1, 3, 0xFF)))
            await RisingEdge(dut.clk_pix)
        await _wait(SETTLE)
        held = {lane: int(top.ser(lane).value) for lane in ALL_LANES}
        assert all(value == 0 for value in held.values()), f"pairs left reset while held: {held}"

        second = make_symbols(60, seeds=(0x81, 0x82, 0x83))
        await top.release_reset()
        pairs, frames = await run_segment(top, second)
        check_all_lanes(pairs, second)
        dut._log.info(
            "Mid-stream reset at %s: pairs cleared without a clk_half edge, dividers "
            "cleared on the next clk_bit edge, and %d frames per lane matched exactly after "
            "the second release.",
            _ps(t_assert),
            frames,
        )
    finally:
        top.stop_clocks()
