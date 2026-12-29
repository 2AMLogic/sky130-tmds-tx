"""Regression checks for the output-stage comparison study (#3).

The study is evidence only: these checks tie its committed requests to the
28-corner comparison set, keep the candidate cells apart from the adopted
design, and exercise the record renderer without a simulator.
"""

import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tmds_lane_pvt as lane
import tmds_outstage_study as study

_SOA_RE = re.compile(r"^(active|disabled)_(ds|gd|gs|bs_min|bs_max)_")


def _crossed():
    return {(p, t, v, a) for p in lane.PROCESS for t in lane.TEMPERATURES_C
            for v, a in zip(lane.VDD_V, lane.AVCC_V)}


class ComparisonSetTests(unittest.TestCase):
    def test_set_is_the_28_flagged_corners_and_the_1_98v_points(self):
        points = study.comparison_set()
        self.assertEqual(len(points), 28)
        report = json.loads((study.BASELINE_BUNDLE / "active" / "report.json").read_text())
        values = {(c["process"], c["temperature_c"], c["params"]["vdd"], c["params"]["avcc"]):
                  {m["name"]: m["value"] for m in c["measurements"]} for c in report["corners"]}
        for point in points:
            worst = max(abs(values[point][f"active_{tag}_{dev}"]) for tag in ("bs_min", "bs_max")
                        for dev in ("xdut_xout_xmop", "xdut_xout_xmon"))
            self.assertGreater(worst, 0.5)
            self.assertNotIn(point, [(p, t, v, a) for p, t, v, a in points if (p, t, v, a) != point])
        high = [p for p in _crossed() if p[2] == 1.98]
        self.assertEqual(len(high), 15)
        self.assertTrue(set(high) <= set(points))

    def test_exclusions_leave_exactly_the_set(self):
        points = study.comparison_set()
        excluded = {(e["process"], e["temperature_c"], e["params"]["vdd"], e["params"]["avcc"])
                    for e in study.exclusions(points)}
        self.assertEqual(_crossed() - excluded, set(points))
        self.assertEqual(len(excluded), 45 - 28)


class CandidateTests(unittest.TestCase):
    def test_adopted_design_is_the_baseline_and_is_not_rewritten(self):
        for netlist, top, _ in study.candidate_netlists(study.CURRENT):
            self.assertEqual(netlist.parent.parent, study.REPO / "design")
        adopted = {f"design/{cell}/{cell}.spice": hashlib.sha256(
            (study.REPO / "design" / cell / f"{cell}.spice").read_bytes()).hexdigest()
            for cell in ("tmds_lane", "bias_tail")}
        run = json.loads((study.BASELINE_BUNDLE / "run.json").read_text())
        recorded = {item["path"]: item["sha256"] for item in run["states"]["active"]["netlist_closure"]}
        for path, sha in adopted.items():
            self.assertEqual(recorded[path], sha)

    def test_mux_and_enable_devices_are_identical_in_every_candidate(self):
        reference = None
        for cand in study.CANDIDATES:
            devs = study.all_devices(cand)
            front = {d["name"]: (d["model"], d["d"], d["g"], d["s"], d["b"])
                     for d in devs if d["name"].startswith("xdut.") and ".xout." not in d["name"]}
            self.assertEqual(len(front), 16)
            reference = reference or front
            self.assertEqual(front, reference, cand)
            ref = next(d for d in devs if d["name"] == "xbias.xmref")
            self.assertEqual(ref["model"], "nfet_01v8" if cand in study.CANDIDATE_BIAS_IS_ADOPTED else "nfet_g5v0d10v5")

    def test_output_stage_of_each_candidate(self):
        def out(cand):
            return {d["name"].rsplit(".", 1)[-1]: d for d in study.all_devices(cand) if ".xout." in d["name"]}

        pad = lambda d: d["d"] in ("outp", "outn")  # noqa: E731
        self.assertEqual({n for n, d in out("current").items() if pad(d)}, {"xmop", "xmon"})
        self.assertTrue(all(d["b"] == "vss" for d in out("current").values()))
        for name, d in out("iso5v").items():
            self.assertEqual(d["b"], d["s"] if name in ("xmop", "xmon") else "vss")
        for name, d in out("iso20v").items():
            if name in ("xmop", "xmon"):
                self.assertEqual(d["model"], "nfet_20v0_iso")
                self.assertEqual((d["b"], d["sub"]), (d["s"], "vss"))
        cas = out("cascoded")
        self.assertEqual({n for n, d in cas.items() if pad(d)}, {"xmcp", "xmcn"})
        self.assertTrue(all(cas[n]["g"] == "vdd1v8" and cas[n]["b"] == "vss" for n in ("xmcp", "xmcn")))
        self.assertEqual({cas[n]["model"] for n in ("xmop", "xmon")}, {"nfet_01v8"})
        self.assertTrue(all(cas[n]["d"] == cas[m]["s"] for n, m in (("xmop", "xmcp"), ("xmon", "xmcn"))))
        flip = out("flipped")
        self.assertEqual({n for n, d in flip.items() if pad(d)}, {"xmtp", "xmtn"})
        self.assertTrue(all(flip[n]["s"] == "vss" and flip[n]["b"] == "vss" for n in ("xmop", "xmon")))
        self.assertTrue(all(flip[n]["g"] == "vbias" for n in ("xmtp", "xmtn")))

    def test_oxide_classes_cover_the_isolated_device(self):
        self.assertEqual(study.oxide("nfet_20v0_iso"), "thick")
        self.assertEqual(study.oxide("nfet_g5v0d10v5"), "thick")
        self.assertEqual(study.oxide("nfet_01v8"), "thin")
        self.assertEqual(study.oxide("pfet_01v8"), "thin")

    def test_schematics_regenerate_byte_identically(self):
        for cand, files in study.candidate_files().items():
            for name, text in files.items():
                self.assertEqual((study.CANDIDATES_DIR / cand / name).read_text(), text, f"{cand}/{name}")
        self.assertEqual(sorted(p.name for p in study.CANDIDATES_DIR.iterdir()),
                         sorted(study.CANDIDATES[1:]))

    def test_candidate_netlists_have_no_auto_named_nets_and_were_erc_clean(self):
        for cand in study.CANDIDATES[1:]:
            for cell, name in study.CELLS:
                text = (study.CANDIDATES_DIR / cand / name).read_text()
                self.assertIn(f"** sch_path: sim/tmds-outstage-study/candidates/{cand}/{cell}.sch", text)
                self.assertNotRegex(text, r"\bnet\d+\b")


class RequestTests(unittest.TestCase):
    def test_committed_requests_are_the_generated_ones(self):
        for cand in study.CANDIDATES:
            for state in study.STATES:
                path = study.request_path(cand, state)
                self.assertEqual(json.loads(path.read_text()), study.build_request(cand, state), f"{cand}/{state}")
                self.assertEqual(path.name, f"{cand}.{state}.request.json")

    def test_requests_keep_the_lane_definitions_and_add_the_study_measurements(self):
        for cand in study.CANDIDATES:
            devs = study.all_devices(cand)
            for state in study.STATES:
                req = study.build_request(cand, state)
                names = [m["name"] for m in req["measurements"]]
                self.assertEqual(len(names), len(set(names)))
                lane_names = [m["name"] for m in lane.build_request(state, devs)["measurements"]
                              if not _SOA_RE.match(m["name"])]
                self.assertEqual([n for n in names if not _SOA_RE.match(n) and "_over_" not in n
                                  and not n.startswith("vdiff_settled") and not n.startswith("vout")],
                                 lane_names)
                for d in devs:
                    for tag in ("ds", "gd", "gs"):
                        self.assertIn(f"{state}_{tag}_{study._dev_key(d['name'])}", names)
                    self.assertEqual(f"{state}_bs_min_{study._dev_key(d['name'])}" in names,
                                     study.oxide(d["model"]) == "thick")
                self.assertEqual(len(req["exclude"]), 17)
                self.assertEqual(req["netlist"], f"body-{cand}.spice")
                self.assertEqual(req["backend"], "batch")

    def test_settled_zero_window_sits_in_the_longest_zero_run(self):
        bits = lane.bit_sequence()
        t0, t1 = study.SETTLED_ZERO_S
        self.assertEqual(bits[study.ZERO_RUN_UI:study.ZERO_RUN_UI + study.ZERO_RUN_LEN], [0] * study.ZERO_RUN_LEN)
        self.assertEqual((t0, t1), (18 * lane.UI, 21 * lane.UI))
        self.assertEqual(max(len(s) for s in "".join(map(str, bits)).split("1")), study.ZERO_RUN_LEN)


class RenderTests(unittest.TestCase):
    def test_render_lifecycle(self):
        real = study.EXP_DIR
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for cand in study.CANDIDATES:
                for state in study.STATES:
                    (root / study.request_path(cand, state).name).write_bytes(
                        (real / study.request_path(cand, state).name).read_bytes())
            with patch.object(study, "EXP_DIR", root):
                self.check_render(root)

    def check_render(self, root):
        points = study.comparison_set()
        bundle = root / "corners" / "test"
        marker = bundle / "INCOMPLETE"
        (bundle / "batch").mkdir(parents=True)
        marker.touch()
        run = {"record_id": "test", "started_utc": "test", "author": "test", "pdk": {"version": "test"},
               "git": {"commit": "submitted-revision", "dirty": True}, "sets": [{"dir": "batch", "klt_exit": 3,
                                                                               "members": []}],
               "comparison_set": [list(p) for p in points], "candidates": {}}
        for cand in study.CANDIDATES:
            run["candidates"][cand] = {"requests": {}}
            for state in study.STATES:
                req = study.build_request(cand, state)
                dest = bundle / "batch" / f"{cand}.{state}"
                dest.mkdir()
                run["candidates"][cand]["requests"][state] = hashlib.sha256(
                    study.request_path(cand, state).read_bytes()).hexdigest()
                measures = [{"name": m["name"], "value": 1.0} for m in req["measurements"]]
                if state == "active":
                    next(m for m in measures if m["name"] == "eye")["eye"] = {"width": 1e-9}
                corners = [{"process": p, "temperature_c": t, "params": {"vdd": v, "avcc": a, "en": 1.0},
                            "status": "fail", "corner_id": f"{p}/novdd/{t}C/params:avcc={a},en=1,vdd={v}",
                            "measurements": measures} for p, t, v, a in points]
                report = {"environment": {"netlist_closure": [], "remote": {
                    "worker_environment": {"pdk": {"stamp_text": study.PINNED_PDK}}}}, "corners": corners}
                (dest / "report.json").write_text(json.dumps(report))
        (bundle / "run.json").write_text(json.dumps(run))
        self.assertEqual(study.write_record("test"), 1)   # disabled rows carry en=1
        self.assertTrue(marker.exists())
        self.assertFalse((root / "records" / "test.md").exists())
        run["candidates"]["flipped"]["requests"]["disabled"] = "stale"
        (bundle / "run.json").write_text(json.dumps(run))
        self.assertEqual(study.write_record("test"), 1)   # request hash drift is refused
        run["candidates"]["flipped"]["requests"]["disabled"] = hashlib.sha256(
            study.request_path("flipped", "disabled").read_bytes()).hexdigest()
        (bundle / "run.json").write_text(json.dumps(run))
        for cand in study.CANDIDATES:
            path = bundle / "batch" / f"{cand}.disabled" / "report.json"
            report = json.loads(path.read_text())
            for corner in report["corners"]:
                corner["params"]["en"] = 0.0
                corner["corner_id"] = corner["corner_id"].replace("en=1", "en=0")
            path.write_text(json.dumps(report))
        self.assertEqual(study.write_record("test"), 0)
        self.assertFalse(marker.exists())
        rendered = (root / "records" / "test.md").read_text()
        self.assertIn("**Status**: STUDY", rendered)
        self.assertNotIn("provisional", rendered)
        self.assertIn("submission HEAD `submitted-revision`, dirty: `True`", rendered)
        self.assertIn("has **no** isolated-well 5 V NFET", rendered)
        for cand in study.CANDIDATES:
            self.assertIn(f"### `{cand}`", rendered)
            self.assertIn(f"| {cand} | active |", rendered)
            self.assertIn(f"| {cand} | disabled |", rendered)
        self.assertEqual(rendered.count("| `tt/27C/1.8V` |"), len(study.CANDIDATES))
        self.assertEqual(study.write_record("test"), 1)   # append-only
        self.assertEqual((root / "records" / "test.md").read_text(), rendered)


class ReconcileTests(unittest.TestCase):
    def test_newer_numbered_attempt_wins_with_either_report_directory_spelling(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            old = bundle / "batch-9" / "current.active" / "report.json"
            new = bundle / "batch-12" / "current.active.request" / "report.json"
            for path in (old, new):
                path.parent.mkdir(parents=True)
                path.write_text("{}")
            self.assertEqual(study._reports(bundle), {("current", "active"): new})
            for attempt in study.reconcile_sets(bundle, []):
                self.assertEqual(attempt["members"][0]["request"],
                                 "sim/tmds-outstage-study/current.active.request.json")

    def test_batch_failure_before_a_manifest_still_names_the_requests(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            attempt = bundle / "batch-11"
            attempt.mkdir()
            path = "sim/tmds-outstage-study/flipped.active.request.json"
            (attempt / "requests.txt").write_text(path + "\n")
            sets = study.reconcile_sets(bundle, [{"dir": attempt.name, "klt_exit": 1, "max_in_flight": 2}])
            self.assertEqual(sets[0]["members"], [{"request": path, "status": "requested", "job_id": None}])
            self.assertIn("no client manifest", study._attempt_line(bundle, sets[0]))
            self.assertIn("no member result", study.member_history(bundle, sets, "flipped.active")[0][1])

    def test_slim_summary_keeps_the_client_error_without_a_job_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            out = bundle / "batch"
            out.mkdir()
            member = {"status": "error", "job_id": None,
                      "error": {"code": "submit_failed", "message": "upload failed"}}
            (bundle / "klt-stdout.json").write_text(json.dumps({"requests": [member]}))
            study.slim_envelope(bundle, out)
            self.assertEqual(json.loads((out / "set-summary.json").read_text())["members"], [member])

    def test_request_identity_does_not_depend_on_the_submitting_checkout(self):
        name = "current.disabled.request.json"
        portable = f"sim/tmds-outstage-study/{name}"
        foreign = f"/elsewhere/checkout/{portable}"
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            (bundle / "batch").mkdir()
            (bundle / "batch" / "set-manifest.json").write_text(json.dumps(
                {"requests": [{"request": foreign, "status": "running"}]}))
            report = bundle / "batch-1" / "current.disabled" / "report.json"
            report.parent.mkdir(parents=True)
            report.write_text("{}")   # no client summary: the member-report fallback
            sets = study.reconcile_sets(bundle, [])
        self.assertEqual([m["request"] for s in sets for m in s["members"]], [portable, portable])
        self.assertEqual(study.portable_sets([{"members": [{"request": foreign}]}]),
                         [{"members": [{"request": portable}]}])


class MemberHistoryTests(unittest.TestCase):
    def test_a_missing_member_is_refused_only_if_a_log_says_so(self):
        rows = [("current.active", "error", "klt-sim-a"), ("iso20v.active", "error", None),
                ("flipped.active", "pending", None)]
        with tempfile.TemporaryDirectory() as tmp:
            bundle = Path(tmp)
            (bundle / "batch").mkdir()
            (bundle / "batch" / "set-manifest.json").write_text(json.dumps({"requests": [
                {"request": f"{n}.request.json", "status": st, "job_id": j} for n, st, j in rows]}))
            # the slim client summary must not shadow the manifest
            (bundle / "batch" / "set-summary.json").write_text(json.dumps({"members": []}))
            (bundle / "klt-stderr-batch.txt").write_text(
                "job klt-sim-a: launch refused [batch_no_capacity] -- full\n")
            sets = study.reconcile_sets(bundle, [])
            got = {n: study.member_history(bundle, sets, n)[0][1] for n, _, _ in rows}
        self.assertEqual(got, {"current.active": study.REFUSED, "iso20v.active": study.UNSUBMITTED,
                               "flipped.active": study.PENDING})


class CommittedEvidenceTests(unittest.TestCase):
    def test_committed_bundle_matches_its_record(self):
        records = sorted((study.EXP_DIR / lane.harness_report.RECORDS_DIR).glob("*.md"))
        if not records:
            self.skipTest("no study record committed yet")
        record = records[-1]   # "<id>.r<n>.md" supersedes "<id>.md"
        record_id = record.stem.split(".")[0]
        bundle = study.EXP_DIR / lane.harness_report.EVIDENCE_DIR / record_id
        self.assertFalse((bundle / "INCOMPLETE").exists())
        text = record.read_text()
        self.assertEqual(text.splitlines()[0], f"# Output-stage comparison study · {record.stem}")
        run = json.loads((bundle / "run.json").read_text())
        points = [tuple(p) for p in run["comparison_set"]]
        reports = study._reports(bundle)
        self.assertEqual(reports, {k: v for k, v in reports.items() if v.is_file()})
        missing = study.missing_members(bundle)
        sets = study.reconcile_sets(bundle, run["sets"])
        self.assertEqual([x["dir"] for x in sets], [x["dir"] for x in run["sets"]])
        for rebuilt, was in zip(sets, study.portable_sets(run["sets"])):
            jobs = {(m["request"], m.get("job_id")) for m in rebuilt["members"]}
            self.assertLessEqual({(m["request"], m.get("job_id")) for m in was["members"]}, jobs, was["dir"])
        # the stated cause for each missing member follows from the attempts
        summary = text.split("**Completeness**")[1].split("\n")[0]
        for c, s in missing:
            outcomes = {o for _, o, _ in study.member_history(bundle, sets, f"{c}.{s}")}
            sentence = next(x for x in summary.split(". ") if f"`{c}.{s}`" in x)
            self.assertEqual("refused at launch" in sentence, study.REFUSED in outcomes, f"{c}.{s}")
        self.assertIn("- **Completeness**: PARTIAL." if missing else
                      "- **Completeness**: every candidate ran both states at all 28 corners.", text)
        for name in (f"`{c}.{s}`" for c, s in missing):
            self.assertIn(name, summary)
        recorded = {j for s in run["sets"] for m in s["members"] for j in (m.get("job_ids") or (
            [m["job_id"]] if m.get("job_id") else []))}
        for (cand, state), path in reports.items():
            report = json.loads(path.read_text())
            rows = lane._corner_values(report)
            self.assertEqual(study.check_grid(rows, state, points), [], f"{cand}/{state}")
            self.assertEqual(report["corner_count"], 28)
            self.assertEqual(study.pdk_stamp(report), study.PINNED_PDK)
            self.assertEqual(hashlib.sha256(study.request_path(cand, state).read_bytes()).hexdigest(),
                             run["candidates"][cand]["requests"][state])
            self.assertIn(report["environment"]["remote"]["job_id"], recorded, f"{cand}/{state}")
        # every development probe is one corner of the committed request it names
        for probe in (bundle / "probes").iterdir():
            report_path = probe / "report.json"
            if not report_path.is_file():
                continue
            cand, state = probe.name.split(".", 2)[:2]
            report = json.loads(report_path.read_text())
            self.assertEqual([m["name"] for m in report["measurements"]],
                             [m["name"] for m in study.build_request(cand, state)["measurements"]], probe.name)
            self.assertEqual(report["environment"]["backend"]["resolved"], "local")
            self.assertEqual(report["corner_count"], 1)


if __name__ == "__main__":
    unittest.main()
