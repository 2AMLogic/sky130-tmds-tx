"""Regression checks for the lane PVT requests and record generator."""

import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tmds_lane_pvt as lane


class PVTTests(unittest.TestCase):
    def test_physical_grid_from_original_batch_reports(self):
        bundle = lane.EXP_DIR / "corners" / "20261220-085405-dca4619"
        for state in lane.STATES:
            report = json.loads((bundle / state / "report.json").read_text())
            rows = lane._corner_values(report)
            self.assertEqual(lane.grid_errors(rows, state), [])
            rows[0] = rows[1]
            errors = lane.grid_errors(rows, state)
            self.assertTrue(any("duplicate" in e for e in errors))
            self.assertTrue(any("missing" in e for e in errors))
            rows[0] = {**rows[0], "params": {**rows[0]["params"], "avcc": 3.2}}
            self.assertTrue(any("unexpected" in e for e in lane.grid_errors(rows, state)))

    def test_worst_violation_at_either_bound(self):
        bounds = [{"name": "edge", "limits": {"min": 75, "max": 539}}]
        rows = [{"corner_id": str(v), "values": {"edge": v}} for v in (72.68, 68.03, 540)]
        self.assertEqual(max(lane.limit_violations(rows, bounds)["edge"])[1], 68.03)

    def test_disabled_window_includes_transitions_on_both_inputs(self):
        req = lane.build_request("disabled", lane.all_devices())
        selected = lane.bit_sequence()[:int(lane.DISABLED_STOP / lane.UI)]
        for stream in (selected[::2], selected[1::2]):
            self.assertTrue({(0, 1), (1, 0)}.issubset(zip(stream, stream[1:])))
        for m in req["measurements"]:
            if "stress" in m:
                self.assertEqual((m["stress"]["from"], m["stress"]["to"]), (0, lane.DISABLED_STOP))
        self.assertEqual(float(req["analysis"]["args"].split()[1]), lane.DISABLED_STOP)

    def test_launch_edge_matches_the_serializer_rtl(self):
        # The RTL updates ser[1:0] only on the rising clk_half edge ...
        rtl = (lane.REPO / "rtl" / "tmds_serializer.v").read_text()
        self.assertIn("always @(posedge clk_half or posedge rst)", rtl)
        self.assertNotIn("negedge clk_half", rtl)
        self.assertRegex(rtl, r"ser_q\s*<=\s*sh\[1:0\]")
        # ... so both lanes change a clk-to-q after a rising edge (even UI), never after a falling one.
        d0, d1 = lane.launch_changes()
        for name, seq in (("d0", d0), ("d1", d1)):
            for t, _ in seq:
                ui_index, offset = divmod(t, lane.UI)
                self.assertEqual(round(ui_index) % 2, 0, f"{name} launched after a falling edge at {t}")
                self.assertAlmostEqual(offset, lane.LAUNCH_DELAY_S, delta=1e-13)

    def test_committed_stimulus_is_the_generated_one(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = lane.write_stimulus(Path(tmp) / "stimulus.spice")
            self.assertEqual(out.read_text(), lane.STIMULUS.read_text())

    def test_render_lifecycle_and_submission_provenance(self):
        # Synthetic measurements exercise the renderer without a simulator.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch.object(lane, "EXP_DIR", root), patch.object(lane, "REPO", root):
                self.check_render(root)

    def check_render(self, root):
        devs = lane.all_devices()
        bundle = root / "corners" / "test"
        bundle.mkdir(parents=True)
        marker = bundle / lane.harness_report.INCOMPLETE_MARKER
        marker.touch()
        run = {"started_utc": "test", "author": "test", "pdk": {"version": "test"},
               "git": {"commit": "submitted-revision", "dirty": True}, "states": {}, "devices": devs}
        for state in lane.STATES:
            dest = bundle / state
            dest.mkdir()
            req = lane.build_request(state, devs)
            data = json.dumps(req).encode()
            (dest / "request.json").write_bytes(data)
            run["states"][state] = {"netlist_closure": [], "request_sha256": hashlib.sha256(data).hexdigest()}
            measures = [{"name": m["name"], "value": 1.0} for m in req["measurements"]]
            if state == "active":
                next(m for m in measures if m["name"] == "eye")["eye"] = {"width": 1e-9}
            corners = [{"process": p, "temperature_c": t, "params": params, "status": "fail",
                        "corner_id": f"{p}/{t}/{params}", "measurements": measures}
                       for p in lane.PROCESS for t in lane.TEMPERATURES_C
                       for params in (dict(zip(req["corners"]["params"], point))
                                      for point in zip(*req["corners"]["params"].values()))]
            report = {"environment": {"netlist_closure": []}, "corners": corners}
            (dest / "report.json").write_text(json.dumps(report))
        (bundle / "run.json").write_text(json.dumps(run))
        incomplete = {**report, "corners": corners[:-1]}
        disabled_report = bundle / "disabled" / "report.json"
        disabled_report.write_text(json.dumps(incomplete))
        self.assertEqual(lane.write_record("test"), 1)
        self.assertTrue(marker.exists())
        record = root / "records" / "test.md"
        self.assertFalse(record.exists())
        disabled_report.write_text(json.dumps(report))
        self.assertEqual(lane.write_record("test"), 1)  # complete grid with limit violations
        self.assertFalse(marker.exists())
        rendered = record.read_text()
        self.assertIn("**Status**: FAIL", rendered)
        self.assertIn("submission HEAD `submitted-revision`, dirty: `True`", rendered)
        swing_row = next(line for line in rendered.splitlines() if line.startswith("| `vdiff_pp`"))
        self.assertIn("pass, 45/45 (transient excursion screen only; settled swing open)", swing_row)
        self.assertIn("Settled differential and single-ended swing targets remain open on #3.", rendered)
        self.assertIn("whole-run differential minimum/maximum", rendered)
        self.assertIn("midpoint of its whole-run minimum and maximum", rendered)
        self.assertEqual(lane.write_record("test"), 1)
        self.assertEqual(record.read_text(), rendered)
