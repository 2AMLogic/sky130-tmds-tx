#!/usr/bin/env python3
"""Cold-start test runner for the TMDS serializer verification bench.

Builds and simulates the DUT under Icarus Verilog via cocotb's Python runner
API, and enforces the three-leg verification plan documented in
verification/README.md (orchestration delegated to the shared skeleton in
`verification/_bench_runner.py`):

  - Leg 1 + Leg 2 (`--good-only` or default): `rtl/tmds_serializer.v`, wired
    to the real `rtl/tmds_encoder.v` by the bench fixture `tmds_tx_chain.v`,
    must pass every test in test_tmds_serializer.py with zero failures.
  - Leg 3 (`--broken-only` or default): the *same* test module, run against
    negative_control/tmds_serializer_broken.v, must FAIL -- a bench that has
    never failed is not known to be able to.

The toplevel elaborated in both legs is `tmds_tx_chain`, not the serializer
alone: the reduction is checked against `tmds_encoder`'s own output, which
needs both modules in one elaboration. The encoder source is identical in
both legs; only the serializer source differs.

Exit status is 0 only if both legs behave as expected; this is what CI gates
on (see .github/workflows/ci.yml).

Cold-start invocation (from a clean checkout):

    python3 -m venv .venv && source .venv/bin/activate   # optional
    pip install -r ../requirements.txt
    python3 verification/tmds_serializer/runner.py

See verification/README.md for the pinned toolchain and prerequisites.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# The shared three-leg skeleton lives at the verification/ root, one level up.
sys.path.insert(0, str(HERE.parent))

from _bench_runner import Leg, run_three_leg_bench  # noqa: E402
from cocotb_tools.runner import get_results, get_runner  # noqa: E402

RTL_DIR = HERE.parent.parent / "rtl"
ENCODER = RTL_DIR / "tmds_encoder.v"
CHAIN = HERE / "tmds_tx_chain.v"
GOOD_DUT = RTL_DIR / "tmds_serializer.v"
BROKEN_DUT = HERE / "negative_control" / "tmds_serializer_broken.v"
TEST_MODULE = "test_tmds_serializer"
TOPLEVEL = "tmds_tx_chain"


def run_leg(serializer_source: Path, build_subdir: str) -> tuple[int, int]:
    """Build + run the bench with `serializer_source` as the serializer."""
    build_dir = HERE / "sim_build" / build_subdir
    runner = get_runner("icarus")
    runner.build(
        verilog_sources=[ENCODER, serializer_source, CHAIN],
        hdl_toplevel=TOPLEVEL,
        build_dir=build_dir,
        always=True,
        build_args=["-g2005"],  # Verilog-2005, no vendor extensions
        timescale=("1ns", "1ps"),
    )
    results_xml = runner.test(
        test_module=TEST_MODULE,
        hdl_toplevel=TOPLEVEL,
        build_dir=build_dir,
        test_dir=HERE,
    )
    return get_results(results_xml)


def main() -> int:
    return run_three_leg_bench(
        description=__doc__,
        test_module=TEST_MODULE,
        good_dut=GOOD_DUT,
        broken_dut=BROKEN_DUT,
        run_leg=run_leg,
        good_legs=[Leg(build_subdir="good")],
        broken_leg=Leg(build_subdir="broken"),
    )


if __name__ == "__main__":
    sys.exit(main())
