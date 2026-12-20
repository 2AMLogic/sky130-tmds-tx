"""Tests for flow/check_reports.py, the gate over the committed klt reports.

Stdlib only, no klt and no PDK: every rule is driven with small fixture
reports, and each rule gets a negative control whose only difference is the
one field the rule reads, so a gate that has stopped gating fails here. The
last class reads the committed evidence itself.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "flow"))
import check_reports  # (import after a sys.path insert, on purpose)

TOP = check_reports.TOP
COMMIT = "fb14bda6818d15ea2d2237a94af8dc85ed298500"


def failing(checks: check_reports.Checks) -> list[str]:
    return [name for name, _ in checks.failures]


def par_request() -> dict:
    return json.loads(
        (REPO_ROOT / "flow" / "request-par.json").read_text(encoding="utf-8")
    )


def par_report() -> dict:
    return {
        "status": "ok",
        "stage_reached": "route",
        "power": {
            "pdn": True,
            "global_connect": True,
            "tapcell_master": "sky130_fd_sc_hd__tapvpwrvgnd_1",
            "tapcell_distance_um": 14,
            "placed": {
                "status": "complete",
                "missing": [],
                "tapcells": 270,
                "fillers": 1861,
                "special_nets": [
                    {
                        "name": "VDD",
                        "use": "POWER",
                        "stripe_layers": ["met5", "met4", "met1"],
                        "vias": 475,
                    },
                    {
                        "name": "VSS",
                        "use": "GROUND",
                        "stripe_layers": ["met5", "met4", "met1"],
                        "vias": 576,
                    },
                ],
            },
        },
        "route_drc_violation_count": 0,
        "antenna_violation_count": 0,
        "corners": [{"name": name} for name in check_reports.CORNERS],
        "spef_sta": {"annotation_complete": True, "annotation_warning": None},
    }


def corner(name="tt_025C_1v80", setup=(), hold=()) -> dict:
    def entry(start, end, slack):
        return {"startpoint": start, "endpoint": end, "slack_ns": slack}

    return {
        "corner": name,
        "timing_status": "constrained",
        "worst_slack_ns": 0.5,
        "worst_hold_slack_ns": 0.2,
        "setup_violation_count": len(setup),
        "hold_violation_count": len(hold),
        "constraint_completeness": {
            "status": "complete",
            "unconstrained_endpoints": {"count": 0, "sample": []},
            "unclocked_registers": {"count": 0, "sample": []},
        },
        "generated_clocks": [
            {
                "name": f"klt_gen_clk_{i}",
                "edges": [3, 5, 7],
                "period_ns": check_reports.HALF_RATE_PERIOD_NS,
                "clocked_registers": 14,
            }
            for i in range(4)
        ],
        "multicycle_paths": [
            {
                "index": 0,
                "matched_endpoints": check_reports.HANDOFF_ENDPOINTS,
                "setup_slack_ns": {"with": 0.8, "without": 0.8},
                "hold_slack_ns": {"with": 14.9, "without": 1.5},
            },
            {
                "index": 1,
                "matched_endpoints": 4,
                "setup_slack_ns": {"with": 0.5, "without": 0.5},
                "hold_slack_ns": {"with": 1.9, "without": 0.4},
            },
        ],
        "violating_endpoints": {
            "status": "ok",
            "setup_truncated": False,
            "hold_truncated": False,
            "setup": [entry(*item) for item in setup],
            "hold": [entry(*item) for item in hold],
        },
        "instance_paths": {
            f"u_ser_{lane}/_47_": {
                "out_of": {
                    "setup": {"endpoint": f"u_ser_{lane}/_47_/D", "slack_ns": 0.5}
                }
            }
            for lane in ("0", "1", "2", "clk")
        },
    }


SDC_UNCHECKED = (
    [
        {
            "command": "create_generated_clock",
            "line": 7,
            "reason": "command not in the checked subset",
        },
        {
            "command": "set_propagated_clock",
            "line": 12,
            "reason": "command not in the checked subset",
        },
    ]
    + [
        {
            "command": "set_input_delay",
            "line": 20 + i,
            "reason": "unsupported option or argument form",
        }
        for i in range(60)
    ]
    + [
        {
            "command": "set_output_delay",
            "line": 90 + i,
            "reason": "unsupported option or argument form",
        }
        for i in range(16)
    ]
)


def sta_report(template: dict | None = None) -> dict:
    """A six-corner report; every corner is ``template`` under its own name.

    sdc_drift mirrors the committed report: clocks, multicycle and the
    scalar-port I/O lines compared; the 76 bus-bit lines unchecked."""
    return {
        "sdc_drift": {
            "status": "match",
            "mismatches": [],
            "unchecked": copy.deepcopy(SDC_UNCHECKED),
        },
        "clock_mode": "propagated",
        "clock_uncertainty": {"applied": False},
        "timing_derate": {"applied": False},
        "clock_transition": {"applied": False},
        "corners": [
            dict(template or corner(), corner=name) for name in check_reports.CORNERS
        ],
    }


def lvs_report() -> dict:
    return {
        "status": "match",
        "error_count": 0,
        "mismatches": [
            {"severity": "warning", "category": "topology.power_only_pruned"}
        ],
        "layout": {"path": f"layout/{TOP}.gds", "scope": "repo"},
        "reference": {"path": f"layout/{TOP}.asbuilt.v", "scope": "repo"},
        "reference_conversion": {"form": "gate-level-verilog"},
        "power_connectivity": {
            "status": "match",
            "finding_count": 0,
            "expected_nets": {"VGND": "VSS", "VPWR": "VDD"},
            "unchecked_expected_pins": [],
            "unmatched_domains": [],
        },
    }


def erc_spec() -> dict:
    return {
        "stackup": [
            {"name": n} for n in ("poly", "li1", "met1", "met2", "met3", "met4", "met5")
        ],
        "nets": [{"name": "VDD", "kind": "supply"}, {"name": "VSS", "kind": "supply"}],
    }


def erc_report() -> dict:
    return {
        "status": "clean_partial",
        "erc_status": "clean",
        "erc_finding_count": 0,
        "nets": [
            {"name": "VDD", "matched_islands": 1, "expected_islands": 1},
            {"name": "VSS", "matched_islands": 1, "expected_islands": 1},
        ],
        "erc_findings": [],
        "erc_coverage": {
            "checked": [
                'erc.net_connectivity:["VDD"]',
                'erc.net_connectivity:["VSS"]',
                'erc.missing_tie:["nwell_tap"]',
            ],
            "missing_tie_checked": True,
            "skipped": [],
            "inapplicable": [],
        },
    }


class Classify(unittest.TestCase):
    def test_every_class_is_named_from_the_pin_names(self) -> None:
        cases = [
            ("u_ser_0/_47_/Q", "u_ser_0/_47_/D", "setup", "divider_toggle"),
            ("clk_pix", "u_ser_clk/_48_/D", "setup", "sampler_setup"),
            ("clk_pix", "u_ser_clk/_48_/D", "hold", "sampler_dont_care"),
            ("u_enc_1/_472_/Q", "u_ser_1/_52_/D", "setup", "pixel_to_half_rate"),
            ("rst", "u_ser_0/_47_/D", "setup", "reset_release"),
            ("rst", "u_ser_2/_57_/RESET_B", "setup", "reset_release"),
            ("rst", "u_ser_2/_57_/RESET_B", "hold", "reset_removal_stopped_clock"),
            ("data_1[7]", "u_enc_1/_427_/D", "hold", "pixel_inputs"),
            ("u_enc_0/_433_/Q", "u_enc_0/_449_/D", "setup", "encoder"),
            ("u_ser_clk/_49_/Q", "u_ser_clk/_50_/D", "setup", "half_rate_reg"),
            ("u_ser_0/_61_/Q", "ser_0[1]", "setup", "ser_outputs"),
            ("u_ser_0/_47_/Q", "clk_half_0", "hold", "clk_half_outputs"),
        ]
        for start, end, side, kind in cases:
            with self.subTest(start=start, end=end, side=side):
                self.assertEqual(check_reports.classify(start, end, side), kind)

    def test_negative_control_unknown_paths_are_not_silenced(self) -> None:
        self.assertEqual(check_reports.classify("foo", "bar", "setup"), "unclassified")
        self.assertIn("unclassified", check_reports.GATED_CLASSES)

    def test_documented_and_reported_classes_are_never_gated(self) -> None:
        gated = set(check_reports.GATED_CLASSES)
        self.assertFalse(gated & set(check_reports.DOCUMENTED_CLASSES))
        self.assertFalse(gated & set(check_reports.REPORTED_CLASSES))


class PlaceAndRouteGate(unittest.TestCase):
    def test_passing_report(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_place_and_route(par_report(), par_request(), checks)
        self.assertEqual(failing(checks), [])

    def test_negative_control_no_pdn(self) -> None:
        report = par_report()
        report["power"]["pdn"] = False
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/pdn", failing(checks))

    def test_negative_control_no_tapcell_master(self) -> None:
        report = par_report()
        report["power"]["tapcell_master"] = None
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/tapcell_master", failing(checks))

    def test_negative_control_strap_layer_missing_from_the_special_nets(self) -> None:
        report = par_report()
        for net in report["power"]["placed"]["special_nets"]:
            net["stripe_layers"].remove("met4")
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/special_nets", failing(checks))

    def test_negative_control_route_drc_or_antenna_violations(self) -> None:
        for key in ("route_drc_violation_count", "antenna_violation_count"):
            report = par_report()
            report[key] = 3
            checks = check_reports.Checks()
            check_reports.check_place_and_route(report, par_request(), checks)
            self.assertIn(
                f"par/{'route_drc' if key.startswith('route') else 'antenna'}",
                failing(checks),
            )

    def test_negative_control_unfinished_route(self) -> None:
        report = par_report()
        report["stage_reached"] = "cts"
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/status", failing(checks))


class StaGate(unittest.TestCase):
    def run_sta(self, report):
        checks = check_reports.Checks()
        with contextlib.redirect_stdout(io.StringIO()):
            check_reports.check_sta(report, checks)
        failed = failing(checks)
        failing_corners = [
            name for name in check_reports.CORNERS if f"sta/{name}/timing" in failed
        ]
        return checks, failing_corners

    def test_passing_corner(self) -> None:
        checks, failures = self.run_sta(sta_report())
        self.assertEqual(failures, [])
        self.assertEqual(failing(checks), [])

    def test_margin_settings_are_reported_with_their_values(self) -> None:
        report = sta_report()
        report["clock_uncertainty"] = {"applied": True, "setup_ns": 0.15}
        checks, _ = self.run_sta(report)
        rows = {name: (ok, detail) for name, ok, detail in checks.rows}
        for name in ("clock_uncertainty", "timing_derate", "clock_transition"):
            ok, detail = rows[f"sta/{name}"]
            self.assertTrue(ok)
            self.assertEqual(json.loads(detail), report[name])

    def test_negative_control_invalid_margin_settings(self) -> None:
        for name in ("clock_uncertainty", "timing_derate", "clock_transition"):
            with self.subTest(name=name):
                report = sta_report()
                report[name]["applied"] = "false"
                checks, _ = self.run_sta(report)
                self.assertIn(f"sta/{name}", failing(checks))

    def test_negative_control_failing_handoff(self) -> None:
        report = sta_report()
        report["corners"][0]["multicycle_paths"][0]["setup_slack_ns"]["with"] = -0.05
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, [check_reports.CORNERS[0]])
        self.assertIn(
            f"sta/{check_reports.CORNERS[0]}/handoff_measured", failing(checks)
        )

    def test_negative_control_probe_that_changes_setup(self) -> None:
        # The entry must not become a real multicycle: setup with == without
        report = sta_report()
        report["corners"][0]["multicycle_paths"][0]["setup_slack_ns"]["with"] = 5.35
        checks, _ = self.run_sta(report)
        self.assertIn(
            f"sta/{check_reports.CORNERS[0]}/handoff_measured", failing(checks)
        )

    def test_negative_control_failing_handoff_hold(self) -> None:
        template = corner()
        template["multicycle_paths"][0]["hold_slack_ns"] = {
            "with": 14.9,
            "without": -0.05,
        }
        report = sta_report(template)
        _, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))

    def test_negative_control_probe_that_tightens_hold(self) -> None:
        # a probe may only relax: "with" below "without" means the entry is not
        # the documented one
        template = corner()
        template["multicycle_paths"][0]["hold_slack_ns"] = {"with": 0.5, "without": 1.5}
        report = sta_report(template)
        checks, _ = self.run_sta(report)
        # an evidence defect (caught by the integrity check), not a timing verdict
        self.assertIn(
            f"sta/{check_reports.CORNERS[0]}/handoff_measured", failing(checks)
        )

    def test_negative_control_negative_handoff_slack_endpoint(self) -> None:
        report = sta_report(corner(setup=[("u_enc_0/_470_/Q", "u_ser_0/_50_/D", -0.1)]))
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))
        self.assertIn(f"sta/{check_reports.CORNERS[0]}/timing", failing(checks))

    def test_negative_control_failing_divider_toggle(self) -> None:
        for side in ("setup_slack_ns", "hold_slack_ns"):
            with self.subTest(side=side):
                template = corner()
                slack = template["multicycle_paths"][1][side]
                slack["without"] = -0.02
                if side == "setup_slack_ns":
                    slack["with"] = -0.02
                report = sta_report(template)
                checks, failures = self.run_sta(report)
                self.assertEqual(failures, list(check_reports.CORNERS))
                self.assertNotIn(
                    f"sta/{check_reports.CORNERS[0]}/divider_toggle", failing(checks)
                )

    def test_negative_control_divider_toggle_hold_read_from_the_relaxed_number(
        self,
    ) -> None:
        # only the "without" hold is the check of record; a relaxed "with" must not pass
        template = corner()
        template["multicycle_paths"][1]["hold_slack_ns"] = {
            "with": 1.9,
            "without": -0.3,
        }
        report = sta_report(template)
        _, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))

    def test_negative_control_toggle_probe_that_changes_setup(self) -> None:
        template = corner()
        template["multicycle_paths"][1]["setup_slack_ns"]["with"] = 1.85
        report = sta_report(template)
        _, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))

    def test_negative_control_divider_measurement_missing(self) -> None:
        template = corner()
        del template["multicycle_paths"][1]
        report = sta_report(template)
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))
        self.assertIn(f"sta/{check_reports.CORNERS[0]}/divider_toggle", failing(checks))

    def test_required_classes_fail_the_corner(self) -> None:
        for start, end, side in (
            ("u_ser_0/_47_/Q", "u_ser_0/_47_/D", "setup"),
            ("u_ser_0/_49_/Q", "u_ser_0/_50_/D", "setup"),
            ("rst", "u_ser_0/_47_/D", "setup"),
            ("data_1[7]", "u_enc_1/_427_/D", "hold"),
            ("foo", "bar", "setup"),
        ):
            with self.subTest(start=start):
                report = sta_report(corner(**{side: [(start, end, -0.01)]}))
                _, failures = self.run_sta(report)
                self.assertEqual(failures, list(check_reports.CORNERS))

    def test_documented_and_budgeted_classes_do_not_fail_the_corner(self) -> None:
        report = sta_report(
            corner(
                setup=[
                    ("u_ser_0/_60_/Q", "ser_0[0]", -0.4),
                    ("u_ser_0/_47_/Q", "clk_half_0", -0.1),
                ],
                hold=[
                    ("clk_pix", "u_ser_0/_48_/D", -0.5),
                    ("rst", "u_ser_0/_57_/RESET_B", -0.3),
                ],
            )
        )
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, [])
        self.assertEqual(failing(checks), [])

    def test_negative_control_unconstrained_or_unclocked(self) -> None:
        for key in ("unconstrained_endpoints", "unclocked_registers"):
            report = sta_report()
            report["corners"][0]["constraint_completeness"][key]["count"] = 4
            checks, _ = self.run_sta(report)
            self.assertIn(
                f"sta/{check_reports.CORNERS[0]}/no_{'unconstrained_endpoints' if key.startswith('uncon') else 'unclocked_registers'}",
                failing(checks),
            )

    def test_negative_control_wrong_generated_clock_phase_or_period(self) -> None:
        for field, value in (
            ("edges", [2, 4, 6]),
            ("period_ns", 1.3468013468),
            ("clocked_registers", 12),
        ):
            report = sta_report()
            report["corners"][0]["generated_clocks"][2][field] = value
            checks, _ = self.run_sta(report)
            self.assertIn(
                f"sta/{check_reports.CORNERS[0]}/generated_clocks", failing(checks)
            )

    def test_negative_control_sdc_drift(self) -> None:
        report = sta_report()
        report["sdc_drift"] = {
            "status": "drift",
            "mismatches": [{"command": "create_clock"}],
            "unchecked": SDC_UNCHECKED,
        }
        checks, _ = self.run_sta(report)
        self.assertIn("sta/sdc_of_record", failing(checks))

    def test_negative_control_scalar_port_silently_unchecked(self) -> None:
        # "match" means nothing for a line the reader did not parse: one more
        # unchecked I/O line than the SDC has bus bits must be caught
        report = sta_report()
        report["sdc_drift"]["unchecked"].append(
            {
                "command": "set_input_delay",
                "line": 30,
                "reason": "unsupported option or argument form",
            }
        )
        checks, _ = self.run_sta(report)
        self.assertIn("sta/sdc_compared_except_bus_bits", failing(checks))

    def test_negative_control_other_command_unchecked(self) -> None:
        report = sta_report()
        report["sdc_drift"]["unchecked"].append(
            {
                "command": "set_clock_groups",
                "line": 3,
                "reason": "command not in the checked subset",
            }
        )
        checks, _ = self.run_sta(report)
        self.assertIn("sta/sdc_compared_except_bus_bits", failing(checks))

    def test_negative_control_ideal_clock(self) -> None:
        report = sta_report()
        report["clock_mode"] = "ideal"
        checks, _ = self.run_sta(report)
        self.assertIn("sta/clock_mode", failing(checks))

    def test_negative_control_missing_corner(self) -> None:
        report = sta_report()
        del report["corners"][-1]
        checks, _ = self.run_sta(report)
        self.assertIn("sta/corners", failing(checks))


class PhysicalGates(unittest.TestCase):
    def test_lvs_passes(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_lvs(lvs_report(), checks)
        self.assertEqual(failing(checks), [])

    def test_negative_control_lvs_power_mismatch(self) -> None:
        report = lvs_report()
        report["power_connectivity"]["status"] = "mismatch"
        checks = check_reports.Checks()
        check_reports.check_lvs(report, checks)
        self.assertIn("lvs/power_connectivity", failing(checks))

    def test_negative_control_lvs_signal_mismatch(self) -> None:
        report = lvs_report()
        report["status"] = "mismatch"
        checks = check_reports.Checks()
        check_reports.check_lvs(report, checks)
        self.assertIn("lvs/status", failing(checks))

    def test_negative_control_lvs_unchecked_expectation(self) -> None:
        report = lvs_report()
        report["power_connectivity"]["unchecked_expected_pins"] = ["VNB"]
        checks = check_reports.Checks()
        check_reports.check_lvs(report, checks)
        self.assertIn("lvs/nothing_unchecked", failing(checks))

    def test_negative_control_lvs_schematic_reference(self) -> None:
        report = lvs_report()
        report["reference_conversion"]["form"] = "plain-element"
        checks = check_reports.Checks()
        check_reports.check_lvs(report, checks)
        self.assertIn("lvs/gate_level_reference", failing(checks))

    def test_drc_passes(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_drc(
            {"status": "clean", "violation_count": 0, "deck": "sky130"}, checks
        )
        self.assertEqual(failing(checks), [])

    def test_negative_control_drc_violations(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_drc(
            {"status": "violations", "violation_count": 7, "deck": "sky130"}, checks
        )
        self.assertIn("drc/status", failing(checks))

    def test_erc_passes(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_erc(erc_report(), erc_spec(), par_request(), checks)
        self.assertEqual(failing(checks), [])

    def test_negative_control_erc_two_islands(self) -> None:
        report = erc_report()
        report["nets"][0]["matched_islands"] = 2
        checks = check_reports.Checks()
        check_reports.check_erc(report, erc_spec(), par_request(), checks)
        self.assertIn("erc/island_VDD", failing(checks))

    def test_negative_control_erc_finding(self) -> None:
        report = erc_report()
        report["erc_status"] = "violations"
        report["erc_finding_count"] = 1
        report["erc_findings"] = [{"rule": "erc.missing_tie"}]
        checks = check_reports.Checks()
        check_reports.check_erc(report, erc_spec(), par_request(), checks)
        self.assertIn("erc/erc_status", failing(checks))
        self.assertIn("erc/missing_tie", failing(checks))

    def test_negative_control_erc_tie_never_checked(self) -> None:
        report = erc_report()
        report["erc_coverage"]["checked"] = [
            c for c in report["erc_coverage"]["checked"] if "missing_tie" not in c
        ]
        report["erc_coverage"]["missing_tie_checked"] = False
        checks = check_reports.Checks()
        check_reports.check_erc(report, erc_spec(), par_request(), checks)
        self.assertIn("erc/missing_tie", failing(checks))

    def test_negative_control_erc_spec_misses_a_strap_layer(self) -> None:
        spec = erc_spec()
        spec["stackup"] = [
            entry for entry in spec["stackup"] if entry["name"] not in ("met4", "met5")
        ]
        checks = check_reports.Checks()
        check_reports.check_erc(erc_report(), spec, par_request(), checks)
        self.assertIn("erc/strap_layers", failing(checks))

    def test_negative_control_erc_skipped_work(self) -> None:
        report = erc_report()
        report["erc_coverage"]["inapplicable"] = [
            {"id": "erc.missing_tie:[]", "reason": "no_ties_declared"}
        ]
        checks = check_reports.Checks()
        check_reports.check_erc(report, erc_spec(), par_request(), checks)
        self.assertIn("erc/nothing_skipped", failing(checks))

    def test_negative_control_erc_supply_not_declclared(self) -> None:
        spec = erc_spec()
        spec["nets"] = [{"name": "VDD", "kind": "supply"}]
        checks = check_reports.Checks()
        check_reports.check_erc(erc_report(), spec, par_request(), checks)
        self.assertIn("erc/declared_VSS", failing(checks))


class Toolchain(unittest.TestCase):
    def reports(self):
        return {
            stage: {"provenance": {"klt_git_commit": COMMIT}}
            for stage in ("synthesize", "place_and_route", "sta", "lvs", "drc", "erc")
        }

    def test_passes(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_toolchain(self.reports(), checks)
        self.assertEqual(failing(checks), [])

    def test_negative_control_report_from_another_build(self) -> None:
        reports = self.reports()
        reports["drc"]["provenance"]["klt_git_commit"] = (
            "942cc2b43dd75289c63ba651ad06ab2d9f22eae0"
        )
        checks = check_reports.Checks()
        check_reports.check_toolchain(reports, checks)
        self.assertEqual(failing(checks), ["toolchain/drc"])


class CommittedEvidence(unittest.TestCase):
    """The evidence under flow/reports/ itself: intact, and its verdict stated."""

    def test_committed_evidence_is_intact(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check_reports.run(enforce_timing=False)
        self.assertEqual(code, 0, out.getvalue())

    def test_missing_report_is_a_read_error_not_a_pass(self) -> None:
        original = check_reports.load_json
        try:
            check_reports.load_json = lambda path: (_ for _ in ()).throw(
                check_reports.ReportError("missing")
            )
            with (
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                code = check_reports.run(enforce_timing=False)
        finally:
            check_reports.load_json = original
        self.assertEqual(code, 2)

    def test_gate_mode_agrees_with_the_required_classes_in_the_report(self) -> None:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check_reports.run(enforce_timing=True)
        text = out.getvalue()
        failing_corners = [
            name
            for name in check_reports.CORNERS
            if f"[FAIL] sta/{name}/timing:" in text
        ]
        self.assertEqual(code, 1 if failing_corners else 0)
        if failing_corners:
            self.assertIn("timing verdict: FAILS", text)
        else:
            self.assertIn("timing verdict: every required class is nonnegative", text)

    def run_with_corners(self, corners, enforce_timing):
        reports = check_reports.load_reports()
        reports["sta"]["corners"] = corners
        with (
            patch.object(check_reports, "load_reports", return_value=reports),
            contextlib.redirect_stdout(io.StringIO()) as out,
        ):
            code = check_reports.run(enforce_timing)
        return code, out.getvalue()

    def test_incomplete_endpoint_list_has_no_timing_verdict_in_either_mode(
        self,
    ) -> None:
        for field, value in (
            ("setup_truncated", True),
            ("hold_truncated", True),
            ("status", "inconsistent"),
            ("setup_truncated", 0),
            ("hold_truncated", None),
            ("setup", []),
        ):
            for enforce_timing in (False, True):
                with self.subTest(
                    field=field, value=value, enforce_timing=enforce_timing
                ):
                    report = sta_report(
                        corner(setup=[("u_ser_0/_60_/Q", "ser_0[0]", -0.4)])
                    )
                    first = report["corners"][0]
                    first["violating_endpoints"] = dict(
                        first["violating_endpoints"], **{field: value}
                    )
                    code, output = self.run_with_corners(
                        report["corners"], enforce_timing
                    )
                    self.assertEqual(code, 1, output)
                    self.assertIn(
                        f"[FAIL] sta/{first['corner']}/violating_endpoints_complete:",
                        output,
                    )
                    self.assertIn("timing verdict: unavailable", output)
                    self.assertNotIn(f"sta/{first['corner']}/timing:", output)

    def test_negative_divider_slack_changes_only_the_timing_verdict(self) -> None:
        report = sta_report()
        first = report["corners"][0]
        first["multicycle_paths"] = copy.deepcopy(first["multicycle_paths"])
        first["multicycle_paths"][1]["setup_slack_ns"] = {
            "with": -0.02,
            "without": -0.02,
        }
        for enforce_timing in (False, True):
            with self.subTest(enforce_timing=enforce_timing):
                code, output = self.run_with_corners(report["corners"], enforce_timing)
                self.assertEqual(code, int(enforce_timing), output)
                self.assertIn(f"[PASS] sta/{first['corner']}/divider_toggle:", output)
                self.assertIn(f"[FAIL] sta/{first['corner']}/timing:", output)


if __name__ == "__main__":
    unittest.main()
