"""The gate-level evidence check passes as committed and fails on drift."""

from __future__ import annotations

import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "check_report", ROOT / "verification/tmds_tx_digital/gate_level/check_report.py"
)
gate = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(gate)

NETLIST = Path("layout/tmds_tx_digital.asbuilt.v")


class GateEvidenceTests(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        files = [
            NETLIST,
            gate.REQUEST,
            gate.REPORT,
            gate.CONTROL_REPORT,
            gate.BENCH_INPUTS,
            *map(Path, gate.BENCH_FILES),
            Path("layout/toolchain.json"),
            Path("flow/request-lvs-tmds_tx_digital.json"),
            Path("flow/reports/synthesize.json"),
        ]
        for name in files:
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, self.root / name)

    def edit_report(self, path: Path, change) -> None:
        report = json.loads((self.root / path).read_text())
        change(report)
        (self.root / path).write_text(json.dumps(report))

    def assert_fails(self, fragment: str) -> None:
        failures = gate.check(self.root)
        self.assertTrue(any(fragment in f for f in failures), failures)

    def test_committed_evidence_passes(self) -> None:
        self.assertEqual(gate.check(self.root), [])

    def test_changed_netlist_fails(self) -> None:
        with (self.root / NETLIST).open("a") as netlist:
            netlist.write("// rerouted\n")
        self.assert_fails("recorded netlist sha256")

    def test_changed_bench_fails(self) -> None:
        with (self.root / gate.TEST_MODULE).open("a") as module:
            module.write("# edited\n")
        self.assert_fails("changed since the run")

    def test_changed_request_fails(self) -> None:
        request = json.loads((self.root / gate.REQUEST).read_text())
        request["options"]["build_args"] = ["-g2009"]
        (self.root / gate.REQUEST).write_text(json.dumps(request))
        self.assert_fails("request.json changed since the run")

    def test_failing_netlist_report_fails(self) -> None:
        def fail_one(report):
            report["tests"][2]["status"] = "failed"

        self.edit_report(gate.REPORT, fail_one)
        self.assert_fails("did not pass every test")

    def test_skipped_test_fails(self) -> None:
        def skip_one(report):
            report["tests"][0]["status"] = "skipped"

        self.edit_report(gate.REPORT, skip_one)
        self.assert_fails("did not pass every test")

    def test_passing_negative_control_fails(self) -> None:
        def pass_all(report):
            report["status"] = "pass"
            for test in report["tests"]:
                test["status"] = "passed"

        self.edit_report(gate.CONTROL_REPORT, pass_all)
        self.assert_fails("negative control did not fail")

    def test_swap_leaves_instance_names_alone(self) -> None:
        self.assertEqual(
            gate.swap_lanes(r"ser_0 ser_1[1] \u_ser_0/_47_ ser_2"),
            r"ser_1 ser_0[1] \u_ser_0/_47_ ser_2",
        )


if __name__ == "__main__":
    unittest.main()
