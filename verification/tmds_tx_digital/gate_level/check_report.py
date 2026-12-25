#!/usr/bin/env python3
"""Check that the committed gate-level reports still describe the committed inputs.

Stdlib only: no klt, no simulator, no PDK. CI runs this. It reads the two
`klt functional-verification` reports beside it, which runner.py records, and
fails when the as-built netlist, the request, the bench or the klt pin has
changed without a re-run. It simulates nothing, and it cannot check the PDK
cell models' bytes: `klt functional-verification request.json --check
report.json` does that on a host that has the PDK.

    python3 -I verification/tmds_tx_digital/gate_level/check_report.py

Exit codes: 0 pass, 1 a check failed, 2 an input cannot be read.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]

GATE_DIR = Path("verification/tmds_tx_digital/gate_level")
REQUEST = GATE_DIR / "request.json"
REPORT = GATE_DIR / "report.json"
CONTROL_REPORT = GATE_DIR / "negative_control.report.json"
BENCH_INPUTS = GATE_DIR / "bench_inputs.json"
#: The bench files the reports do not hash themselves.
BENCH_FILES = (
    "verification/tmds_tx_digital/test_tmds_tx_digital.py",
    "verification/tmds_tx_digital/handoff_model.py",
)
TEST_MODULE = BENCH_FILES[0]
#: Where runner.py writes the negative control's netlist (gitignored).
CONTROL_NETLIST = Path("verification/tmds_tx_digital/sim_build/gate_level/swapped.v")
#: The negative control must fail at least here.
CONTROL_MUST_FAIL = "test_four_lane_handoff_bit_exact"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def request_sha256(request: dict) -> str:
    """The digest klt records as provenance.request_sha256."""
    return sha256_bytes(json.dumps(request, sort_keys=True, separators=(",", ":")).encode())


def netlist_path(root: Path) -> Path:
    """The netlist under test. request.json is the one place that names it."""
    sources = json.loads((root / REQUEST).read_text())["sources"]
    if len(sources) != 1:
        raise ValueError(f"{REQUEST}: expected exactly one source, the netlist, got {sources}")
    return (root / GATE_DIR / sources[0]).resolve().relative_to(root.resolve())


def swap_lanes(netlist: str) -> str:
    """The negative control: lanes 0 and 1 trade serial outputs.

    Every `ser_0` identifier becomes `ser_1` and the reverse. Instance names
    such as `u_ser_0` are not matched.
    """
    swapped, count = re.subn(
        r"\bser_([01])\b", lambda m: f"ser_{1 - int(m.group(1))}", netlist
    )
    if not count:
        raise ValueError("the netlist has no ser_0 / ser_1 identifier to swap")
    return swapped


def control_request(request: dict) -> dict:
    """request.json with the netlist replaced by the negative control's."""
    derived = copy.deepcopy(request)
    derived["sources"] = [f"../sim_build/gate_level/{CONTROL_NETLIST.name}"]
    return derived


def bench_tests(root: Path) -> list[str]:
    """The @cocotb.test() function names of the top bench, in file order."""
    tree = ast.parse((root / TEST_MODULE).read_text())
    return [
        node.name
        for node in tree.body
        if isinstance(node, ast.AsyncFunctionDef)
        and any("cocotb.test" in ast.unparse(d) for d in node.decorator_list)
    ]


def bench_hashes(root: Path) -> dict[str, str]:
    return {name: sha256_bytes((root / name).read_bytes()) for name in BENCH_FILES}


def check(root: Path = REPO_ROOT) -> list[str]:
    """Return the failures; an empty list means the evidence is current."""
    failures: list[str] = []

    def load(path: Path) -> dict:
        return json.loads((root / path).read_text())

    def expect(ok: bool, message: str) -> None:
        if not ok:
            failures.append(message)

    request = load(REQUEST)
    pin = load(Path("layout/toolchain.json"))
    netlist = netlist_path(root)
    netlist_bytes = (root / netlist).read_bytes()

    lvs_dir = Path("flow")
    lvs_netlist = load(lvs_dir / "request-lvs-tmds_tx_digital.json")["reference"]["netlist"]
    expect(
        (root / lvs_dir / lvs_netlist).resolve() == (root / netlist).resolve(),
        f"{REQUEST} simulates {netlist}, which is not the netlist LVS compares ({lvs_netlist})",
    )
    pdk_version = load(Path("flow/reports/synthesize.json"))["provenance"]["pdk"]["version"]
    tests = bench_tests(root)
    expect(len(tests) == 6, f"{TEST_MODULE} declares {len(tests)} tests, expected 6")

    recorded_bench = load(BENCH_INPUTS)
    for name, digest in bench_hashes(root).items():
        expect(recorded_bench.get(name) == digest, f"{name} changed since the run: re-run")

    cases = (
        (REPORT, request, netlist.as_posix(), netlist_bytes),
        (
            CONTROL_REPORT,
            control_request(request),
            CONTROL_NETLIST.as_posix(),
            swap_lanes(netlist_bytes.decode()).encode(),
        ),
    )
    for path, wanted_request, source_path, source_bytes in cases:
        report = load(path)
        provenance = report["provenance"]
        expect(
            provenance["klt_git_commit"] == pin["klt_last_verified_commit"],
            f"{path}: taken by klt {provenance['klt_git_commit']}, not the pinned build",
        )
        expect(
            provenance["request_sha256"] == request_sha256(wanted_request),
            f"{path}: {REQUEST} changed since the run: re-run",
        )
        expect(
            provenance["pdk"]["version"] == pdk_version,
            f"{path}: cell models from {provenance['pdk']['version']}, "
            f"the netlist was synthesized with {pdk_version}",
        )
        expect(report["environment"]["sdf"] is None, f"{path}: this leg records no SDF run")
        # klt also lists the PDK's model files here, with a null path. The
        # netlist is the last source, after them.
        source = report["environment"]["sources"][-1]
        # The control's netlist is a gitignored scratch file, which klt
        # records without a path.
        expect(
            path == CONTROL_REPORT or source["path"] == source_path,
            f"{path}: the netlist entry is {source['path']}, not {source_path}",
        )
        digests = [source["sha256"]]
        expect(
            digests == [sha256_bytes(source_bytes)],
            f"{path}: recorded netlist sha256 {digests} does not match {source_path} "
            f"({sha256_bytes(source_bytes)}): re-run",
        )
        names = [t["name"] for t in report["tests"]]
        expect(names == tests, f"{path}: ran {names}, the bench declares {tests}")

        statuses = {t["name"]: t["status"] for t in report["tests"]}
        if path == REPORT:
            expect(
                report["status"] == "pass" and set(statuses.values()) == {"passed"},
                f"{path}: the as-built netlist did not pass every test: {statuses}",
            )
        else:
            expect(
                report["status"] == "fail" and statuses.get(CONTROL_MUST_FAIL) == "failed",
                f"{path}: the negative control did not fail {CONTROL_MUST_FAIL}: {statuses}",
            )
    return failures


def main() -> int:
    try:
        failures = check()
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"gate-level evidence: cannot read: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 2
    for message in failures:
        print(f"FAIL {message}")
    print("gate-level evidence:", "FAIL" if failures else "PASS")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
