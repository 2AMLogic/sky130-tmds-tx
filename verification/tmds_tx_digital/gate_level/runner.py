#!/usr/bin/env python3
"""Gate-level leg of the top bench: run it on the as-built netlist and record it.

Runs the unmodified test_tmds_tx_digital.py through `klt
functional-verification` (request.json) on the netlist the route wrote, with
the PDK's sky130_fd_sc_hd models at zero delay, and then on a copy with two
lanes' serial outputs swapped, which must fail. Function only, not timing:
see ../../README.md.

    python3 verification/tmds_tx_digital/gate_level/runner.py --pdk-root <root>

Needs iverilog, the PDK, and uvx (or KLT=<command> naming the pinned klt with
cocotb). Writes report.json, negative_control.report.json and
bench_inputs.json here; commit all three. Exits non-zero unless the netlist
passes and the control fails, or check_report.py rejects what was written.

`--unit-delay '#0.050'` is a diagnostic instead: it records nothing, gives
every flop that delay (in ns) and runs the bench through cocotb directly (so
it needs cocotb importable). README.md says what to expect.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_report as evidence  # noqa: E402

ROOT = evidence.REPO_ROOT
BUILD = ROOT / evidence.CONTROL_NETLIST.parent


def klt_command() -> list[str]:
    if os.environ.get("KLT"):
        return shlex.split(os.environ["KLT"])
    pin = json.loads((ROOT / "layout" / "toolchain.json").read_text())["klt_install"]
    cocotb = (HERE.parent.parent / "requirements.txt").read_text().split()[-1]
    return ["uvx", "--from", pin, "--with", cocotb, "klt"]


def simulate(request: Path, report: Path, name: str, pdk_root: str | None) -> dict:
    """One klt run. Writes the report klt printed, pass or fail."""
    command = [
        *klt_command(), "functional-verification", str(request),
        "--base-dir", str(HERE), "-o", str(BUILD / name), "--format", "json",
    ]  # fmt: skip
    if pdk_root:
        command += ["--pdk-root", str(Path(pdk_root).expanduser())]
    done = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    try:
        result = json.loads(done.stdout)
        result["tests"]
    except (ValueError, KeyError):
        raise SystemExit(
            f"klt produced no report (exit {done.returncode}):\n{done.stdout}{done.stderr}"
        ) from None
    report.write_text(done.stdout)
    print(f"{name}: {result['passed_count']} passed, {result['failed_count']} failed")
    for test in result["tests"]:
        print(f"  {test['status']:>7}  {test['name']}")
    return result


def unit_delay(delay: str, pdk_root: str) -> int:
    """Run the bench with a clock-to-Q delay on every flop (not evidence)."""
    from cocotb_tools.runner import get_results, get_runner

    cells = Path(pdk_root).expanduser() / "sky130A/libs.ref/sky130_fd_sc_hd/verilog"
    out = BUILD / "unit_delay"
    out.mkdir(parents=True, exist_ok=True)
    define = out / "unit_delay.v"
    define.write_text(f"`define UNIT_DELAY {delay}\n")
    runner = get_runner("icarus")
    runner.build(
        # The define must be compiled before the models that use it.
        sources=[
            define,
            cells / "primitives.v",
            cells / "sky130_fd_sc_hd.v",
            ROOT / evidence.netlist_path(ROOT),
        ],
        hdl_toplevel="tmds_tx_digital",
        build_dir=out,
        always=True,
        build_args=["-g2012"],
        defines={"FUNCTIONAL": 1},
        timescale=("1ns", "100fs"),
    )
    results = runner.test(
        test_module="test_tmds_tx_digital",
        hdl_toplevel="tmds_tx_digital",
        build_dir=out,
        test_dir=HERE.parent,
        results_xml=str(out / "results.xml"),
    )
    total, failed = get_results(results)
    print(f"UNIT_DELAY {delay}: {total} test(s), {failed} failed (diagnostic, nothing recorded)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdk-root", default=os.environ.get("PDK_ROOT"))
    parser.add_argument("--unit-delay", metavar="DELAY")
    args = parser.parse_args()
    if args.unit_delay:
        if not args.pdk_root:
            parser.error("--unit-delay needs --pdk-root or PDK_ROOT")
        return unit_delay(args.unit_delay, args.pdk_root)

    BUILD.mkdir(parents=True, exist_ok=True)
    netlist = (ROOT / evidence.netlist_path(ROOT)).read_text()
    (ROOT / evidence.CONTROL_NETLIST).write_text(evidence.swap_lanes(netlist))
    request = json.loads((ROOT / evidence.REQUEST).read_text())
    derived = BUILD / "negative_control.request.json"
    derived.write_text(json.dumps(evidence.control_request(request), indent=2) + "\n")

    simulate(ROOT / evidence.REQUEST, ROOT / evidence.REPORT, "as_built", args.pdk_root)
    simulate(derived, ROOT / evidence.CONTROL_REPORT, "negative_control", args.pdk_root)
    (ROOT / evidence.BENCH_INPUTS).write_text(
        json.dumps(evidence.bench_hashes(ROOT), indent=2) + "\n"
    )
    return evidence.main()


if __name__ == "__main__":
    sys.exit(main())
