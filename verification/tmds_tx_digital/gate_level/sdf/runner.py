#!/usr/bin/env python3
"""SDF-annotated leg of the top bench: make the SDFs, run the bench, record it.

    python3 verification/tmds_tx_digital/gate_level/sdf/runner.py --pdk-root <root>

In order: `klt sta` (request-sta.json) times the committed DEF and SPEF and
writes one SDF per corner; then, per corner, the unmodified bench runs on the
as-built netlist with that SDF and timing checks (periods and sample points
from corners.json), and again with a too-fast clock, which must fail. One more
run takes the fastest of those clocks at zero delay, which must pass.

Needs iverilog 13 or newer, the PDK, openroad, and uvx (or KLT_SDF=<command>
naming the klt of toolchain.json with cocotb). Takes about half an hour with
--jobs 2. Every file it writes here is evidence: commit them all. Exits with
check_report.py's verdict.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import gzip
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import check_report as evidence  # noqa: E402

ROOT = evidence.REPO_ROOT
BUILD = ROOT / "verification/tmds_tx_digital/sim_build"


def klt_command() -> list[str]:
    if os.environ.get("KLT_SDF"):
        return shlex.split(os.environ["KLT_SDF"])
    pin = json.loads((HERE / "toolchain.json").read_text())["klt_install"]
    cocotb = (HERE.parents[2] / "requirements.txt").read_text().split()[-1]
    return ["uvx", "--python", "3.12", "--from", pin, "--with", cocotb, "klt"]


def klt(args: list[str], env: dict[str, str], report: Path, key: str) -> dict:
    """One klt run. Writes the report klt printed, pass or fail."""
    done = subprocess.run(
        [*klt_command(), *args, "--format", "json"],
        cwd=ROOT, env=env, capture_output=True, text=True, check=False,
    )  # fmt: skip
    try:
        result = json.loads(done.stdout)
        result[key]
    except (ValueError, KeyError):
        raise SystemExit(
            f"klt produced no report (exit {done.returncode}):\n{done.stdout}{done.stderr}"
        ) from None
    report.write_text(done.stdout)
    return result


def write_gz(path: Path, data: bytes) -> None:
    path.write_bytes(gzip.compress(data, compresslevel=9, mtime=0))


def make_sdfs(env: dict[str, str]) -> None:
    work = BUILD / "sdf"
    work.mkdir(parents=True, exist_ok=True)
    report = klt(
        ["sta", str(HERE / "request-sta.json"), "--work-dir", str(work)],
        env, HERE / "sta.json", "corners",
    )  # fmt: skip
    for corner in report["corners"]:
        name = corner["corner"]
        write_gz(HERE / f"{name}.sdf.gz", (work / f"tmds_tx_digital.{name}.sdf").read_bytes())


def interconnects(path: Path) -> list[str]:
    return [line.strip() for line in path.read_text().splitlines() if "(INTERCONNECT " in line]


def violation_summary(out: Path) -> dict:
    """Count every violation of a run by check. The klt report lists only 50."""
    log = (out / "klt_sdf_timing_checks.log").read_bytes()
    monitors = (out / "klt_sdf_timing_checks.v").read_text()
    names: dict[str, tuple[str, str]] = {}
    for block in re.split(r"^  // ", monitors, flags=re.M)[1:]:
        header = re.match(r"(\d+): (\w+) (\S+)", block)
        if header:
            names[header[1]] = (header[2], header[3].replace("\\", ""))
    by_check: collections.Counter = collections.Counter()
    setup: collections.Counter = collections.Counter()
    for line in log.decode().splitlines():
        if line.startswith("V "):
            kind, instance = names[line.split()[1]]
            by_check[kind] += 1
            if kind == "SETUP":
                setup[instance] += 1
    return {
        "log_sha256": "sha256:" + evidence.sha256(log),
        "by_check": dict(sorted(by_check.items())),
        "setup_by_instance": dict(sorted(setup.items())),
    }


def simulate(name: str, env: dict[str, str], pdk_root: str) -> None:
    request = evidence.requests(ROOT)[name]
    derived = BUILD / "sdf" / f"{name}.request.json"
    derived.write_text(json.dumps(request, indent=2) + "\n")
    out = BUILD / "sdf" / name
    shutil.rmtree(out, ignore_errors=True)
    result = klt(
        ["functional-verification", str(derived), "--base-dir", str(HERE),
         "-o", str(out), "--pdk-root", pdk_root],
        env, HERE / f"{name}.report.json", "tests",
    )  # fmt: skip
    print(f"{name}: {result['passed_count']} passed, {result['failed_count']} failed", flush=True)
    if name.endswith(".fast"):
        summary = json.dumps(violation_summary(out), indent=1) + "\n"
        (HERE / f"{name}.violations.json").write_text(summary)
    if name in evidence.corners(ROOT):
        write_gz(HERE / f"{name}.checks.log.gz", (out / "klt_sdf_timing_checks.log").read_bytes())
        # What klt removed before annotating: in the SDF, in neither file it
        # handed to $sdf_annotate.
        kept = set(interconnects(out / "klt_sdf_safe.sdf"))
        kept |= set(interconnects(out / "klt_sdf_deferred_bus_ports.sdf"))
        dropped = [
            line for line in interconnects(out / "klt_sdf_header_normalized.sdf") if line not in kept
        ]
        write_gz(HERE / f"{name}.dropped.txt.gz", ("\n".join(dropped) + "\n").encode())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdk-root", default=os.environ.get("PDK_ROOT"))
    parser.add_argument("--jobs", type=int, default=2, help="simulations at once")
    args = parser.parse_args()
    if not args.pdk_root:
        parser.error("needs --pdk-root or PDK_ROOT")
    iverilog = shutil.which("iverilog")
    if not iverilog:
        parser.error("iverilog is not on PATH")
    env = dict(os.environ, PDK="sky130A", PDK_ROOT=str(Path(args.pdk_root).expanduser()))

    make_sdfs(env)
    for name in evidence.corners(ROOT):
        data = gzip.decompress((HERE / f"{name}.sdf.gz").read_bytes())
        (BUILD / "sdf" / f"tmds_tx_digital.{name}.sdf").write_bytes(data)
    env["KLT_REAL_IVERILOG"] = iverilog
    env["PATH"] = f"{HERE / 'shim'}{os.pathsep}{env['PATH']}"
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(lambda n: simulate(n, env, env["PDK_ROOT"]), evidence.requests(ROOT)))
    (HERE / "inputs.json").write_text(json.dumps(evidence.input_hashes(ROOT), indent=2) + "\n")
    return evidence.main()


if __name__ == "__main__":
    sys.exit(main())
