#!/usr/bin/env python3
"""Check the committed SDF-annotated gate-level evidence against its inputs.

Stdlib only: no klt, no simulator, no PDK. CI runs this. It reads what
runner.py recorded and fails when the netlist, DEF, SPEF, bench, settings or
klt pin changed without a re-run, or when the record does not show what
README.md claims. It simulates nothing.

    python3 -I verification/tmds_tx_digital/gate_level/sdf/check_report.py

Exit codes: 0 pass, 1 a check failed, 2 an input cannot be read.
"""

from __future__ import annotations

import gzip
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[4]
SDF_DIR = Path("verification/tmds_tx_digital/gate_level/sdf")
ZERO_DELAY_FAST = "zero_delay_fast"
#: STA classes flow/README.md explains, plus the ones that are budgets this
#: repository assumed for its outputs. No other violation may appear.
ALLOWED_STA_CLASSES = {
    "sampler_dont_care",
    "reset_removal_stopped_clock",
    "ser_outputs",
    "clk_half_outputs",
}
HASHED = (
    "layout/tmds_tx_digital.asbuilt.v",
    "layout/tmds_tx_digital.def",
    "layout/tmds_tx_digital.spef",
    "verification/tmds_tx_digital/test_tmds_tx_digital.py",
    "verification/tmds_tx_digital/handoff_model.py",
    f"{SDF_DIR}/corners.json",
    f"{SDF_DIR}/request-sta.json",
    f"{SDF_DIR}/shim/iverilog",
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load(root: Path, path: str | Path) -> dict:
    return json.loads((root / path).read_text())


def corners(root: Path) -> dict[str, dict[str, int]]:
    return load(root, SDF_DIR / "corners.json")["corners"]


def input_hashes(root: Path) -> dict[str, str]:
    return {name: sha256((root / name).read_bytes()) for name in HASHED}


def request(plusargs: list[str], sdf: str | None) -> dict:
    options: dict = {"timescale": ["1ns", "100fs"], "build_args": ["-g2012"]}
    if sdf:
        options["sdf"] = {
            "file": f"../../sim_build/sdf/tmds_tx_digital.{sdf}.sdf",
            "corner": "typ",
            "timing_checks": True,
        }
    return {
        "sources": ["../../../../layout/tmds_tx_digital.asbuilt.v"],
        "hdl_toplevel": "tmds_tx_digital",
        "pdk": {"variant": "sky130A", "cell_library": "sky130_fd_sc_hd"},
        "testbench": {
            "module": "test_tmds_tx_digital",
            "search_path": "../..",
            "plusargs": plusargs,
        },
        "options": options,
    }


def requests(root: Path) -> dict[str, dict]:
    """Run name -> klt functional-verification request."""
    config = load(root, SDF_DIR / "corners.json")
    out: dict[str, dict] = {}
    for name, c in config["corners"].items():
        allow = [f"+{k}={c[k]}" for k in ("sample_delay", "clk_lag", "clear_delay")]
        allow.append(f"+quiet={config['quiet']}")
        out[name] = request([f"+t_bit={c['t_bit']}", *allow], name)
        # The same settings at a clock below the STA minimum; clear_delay
        # shrinks only as far as the bench needs to stay well-formed.
        fast = [a for a in allow if not a.startswith("+clear_delay=")]
        fast.append(f"+clear_delay={c['fast_t_bit']}")
        out[f"{name}.fast"] = request([f"+t_bit={c['fast_t_bit']}", *fast], name)
    fastest = min(c["fast_t_bit"] for c in config["corners"].values())
    out[ZERO_DELAY_FAST] = request([f"+t_bit={fastest}"], None)
    return out


def request_sha256(doc: dict) -> str:
    return sha256(json.dumps(doc, sort_keys=True, separators=(",", ":")).encode())


def classifier(root: Path):
    spec = importlib.util.spec_from_file_location("check_reports", root / "flow/check_reports.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def check_sta(root: Path, expect, commit: str) -> None:
    sta = load(root, SDF_DIR / "sta.json")
    wanted = load(root, SDF_DIR / "request-sta.json")
    flow = classifier(root)
    expect(sta["provenance"]["klt_git_commit"] == commit, "sta.json: not the SDF leg's klt")
    expect(
        sta["provenance"]["request_sha256"] == request_sha256(wanted),
        "sta.json: request-sta.json changed since the run",
    )
    by_name = {c["corner"]: c for c in sta["corners"]}
    expect(set(by_name) == set(corners(root)), f"sta.json: corners {sorted(by_name)}")
    periods = {c["port"]: c["period_ns"] for c in wanted["constraints"]["clocks"]}
    for name, settings in corners(root).items():
        corner = by_name[name]
        bit_ns = settings["t_bit"] / 10000
        expect(
            abs(periods["clk_bit"][name] - bit_ns) < 1e-5
            and abs(periods["clk_pix"][name] - 10 * bit_ns) < 1e-4,
            f"{name}: the bench's period is not the one STA timed",
        )
        expect(corner["timing_status"] == "constrained", f"{name}: STA is not constrained")
        for side in ("setup", "hold"):
            listed = corner["violating_endpoints"][side]
            expect(
                len(listed) == corner[f"{side}_violation_count"],
                f"{name}: STA {side} endpoint list is incomplete",
            )
        bad = {
            kind: rows
            for by_class in flow.timing_classes(corner).values()
            for kind, rows in by_class.items()
            if kind not in ALLOWED_STA_CLASSES
        }
        expect(not bad, f"{name}: STA fails required paths at this period: {bad}")


def check(root: Path = REPO_ROOT) -> list[str]:
    """Return the failures; an empty list means the evidence is current."""
    failures: list[str] = []

    def expect(ok: bool, message: str) -> None:
        if not ok:
            failures.append(message)

    commit = load(root, SDF_DIR / "toolchain.json")["klt_git_commit"]
    recorded = load(root, SDF_DIR / "inputs.json")
    for name, digest in input_hashes(root).items():
        expect(recorded.get(name) == digest, f"{name} changed since the run: re-run")
    check_sta(root, expect, commit)

    netlist = sha256((root / "layout/tmds_tx_digital.asbuilt.v").read_bytes())
    pdk = load(root, "flow/reports/synthesize.json")["provenance"]["pdk"]["version"]
    sta_sdf = {
        c["corner"]: c["sdf"]["content_hash"] for c in load(root, SDF_DIR / "sta.json")["corners"]
    }
    for run, wanted in requests(root).items():
        report = load(root, SDF_DIR / f"{run}.report.json")
        env, provenance = report["environment"], report["provenance"]
        expect(provenance["klt_git_commit"] == commit, f"{run}: not the SDF leg's klt")
        expect(provenance["request_sha256"] == request_sha256(wanted), f"{run}: request changed")
        expect(provenance["pdk"]["version"] == pdk, f"{run}: another PDK's cell models")
        expect(env["sources"][-1]["sha256"].removeprefix("sha256:") == netlist, f"{run}: netlist")
        expect(env["plusargs"] == wanted["testbench"]["plusargs"], f"{run}: plusargs")
        statuses = {t["name"]: t["status"] for t in report["tests"]}
        bench = {k: v for k, v in statuses.items() if k != "sdf_timing_checks"}
        expect(len(bench) == 6, f"{run}: ran {len(bench)} bench tests, expected 6")

        if run == ZERO_DELAY_FAST:
            expect(env["sdf"] is None, f"{run}: must be zero delay")
            expect(set(bench.values()) == {"passed"}, f"{run}: {bench}")
            continue

        corner = run.removesuffix(".fast")
        sdf = env["sdf"]
        data = gzip.decompress((root / SDF_DIR / f"{corner}.sdf.gz").read_bytes())
        digest = f"sha256:{sha256(data)}"
        expect(
            sdf["file"]["sha256"] == digest == sta_sdf[corner],
            f"{run}: the SDF annotated, the committed one and the one STA wrote differ",
        )
        expect(sdf["annotated"] is True, f"{run}: not annotated")
        checks = sdf["timing_checks"]
        if run.endswith(".fast"):
            summary = load(root, SDF_DIR / f"{run}.violations.json")
            expect(
                summary["log_sha256"] == checks["log"]["sha256"]
                and sum(summary["by_check"].values()) == checks["violation_count"],
                f"{run}: the violation summary is not the run's",
            )
            expect(
                report["status"] == "fail" and summary["by_check"].get("SETUP", 0) > 0,
                f"{run}: the too-fast clock did not fail on setup checks",
            )
            continue

        expect(
            report["status"] == "pass" and set(statuses.values()) == {"passed"},
            f"{run}: did not pass: {statuses}",
        )
        declared = sum(
            data.count(f"({kind} ".encode())
            for kind in ("SETUP", "HOLD", "RECOVERY", "REMOVAL", "WIDTH")
        )
        expect(
            declared > 0
            and checks["declared"] == declared
            and checks["evaluated"] == declared
            and checks["violation_count"] == 0
            and not checks["unevaluated"],
            f"{run}: {declared} checks in the SDF; report {checks['declared']} declared, "
            f"{checks['evaluated']} evaluated, {checks['violation_count']} violations",
        )
        log = gzip.decompress((root / SDF_DIR / f"{run}.checks.log.gz").read_bytes())
        expect(
            checks["log"]["sha256"] == f"sha256:{sha256(log)}",
            f"{run}: the committed monitor log is not the run's",
        )
        ids = {line.split()[1] for line in log.decode().splitlines() if line[0] == "E"}
        expect(len(ids) == declared, f"{run}: the log evaluates {len(ids)} distinct checks")
        dropped = gzip.decompress((root / SDF_DIR / f"{run}.dropped.txt.gz").read_bytes())
        lines = dropped.decode().split("\n")[:-1]
        counted = sum(
            v["count"] for k, v in sdf["dropped"].items() if k.endswith("interconnect")
        )
        expect(len(lines) == counted, f"{run}: {len(lines)} listed drops, {counted} reported")
        expect(
            all(line.endswith("(0.000:0.000:0.000))") for line in lines),
            f"{run}: a dropped INTERCONNECT entry carries a delay",
        )
        expect(
            data.count(b"(INTERCONNECT ") - counted == sdf["interconnect_delays"]["total"] > 0,
            f"{run}: annotated INTERCONNECT count does not add up",
        )
        expect(data.count(b"(IOPATH ") > 0, f"{run}: no cell delays")
    return failures


def main() -> int:
    try:
        failures = check()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"SDF gate-level evidence: cannot read: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    for message in failures:
        print(f"FAIL {message}")
    print("SDF gate-level evidence:", "FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
