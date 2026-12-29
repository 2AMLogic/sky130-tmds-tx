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
COMMIT = "a798840becfaaf58afc60767ee10e6721539611d"
OTHER_COMMIT = "af4268097dde4c1abbd3bc862dd3fa95b6c5e952"


def failing(checks: check_reports.Checks) -> list[str]:
    return [name for name, _ in checks.failures]


def par_generated_clocks() -> list[dict]:
    return [
        {
            "index": index,
            "name": f"klt_gen_clk_{index}",
            "source": "clk_bit",
            "pin": f"u_ser_{lane}/{check_reports.CLOCK_ROOT}/Q",
            "edges": [3, 5, 7],
            "period_ns": check_reports.HALF_RATE_PERIOD_NS,
            "clocked_registers": 14,
        }
        for index, lane in enumerate(("0", "1", "2", "clk"))
    ]


def par_loop_rows() -> list[dict]:
    """What klt reports when a generated clock's root net carries a load on a
    path back into the root register: a toggle loop closed through the
    clk_half register, as before spec/decision-records/0002."""
    return [
        {
            "clock": f"klt_gen_clk_{index}",
            "from_pin": f"u_ser_{lane}/{check_reports.CLOCK_ROOT}/Q",
            "to_pin": f"u_ser_{lane}/{check_reports.CLOCK_ROOT}/D",
            "off_tree_pins": [f"u_ser_{lane}/_39_/A"],
            "setup_slack_before_cts_ns": -0.2,
            "setup_slack_after_cts_ns": -0.03,
            "setup_slack_after_repair_ns": 0.01,
            "cts_changed_slack": True,
        }
        for index, lane in enumerate(("0", "1", "2", "clk"))
    ]


def par_request() -> dict:
    return json.loads(
        (REPO_ROOT / "flow" / "request-par.json").read_text(encoding="utf-8")
    )


def par_report() -> dict:
    return {
        "status": "ok",
        "stage_reached": "route",
        "generated_clocks": par_generated_clocks(),
        "stages": [
            {"name": "place"},
            {"name": "cts", "feedback_paths": []},
            {"name": "route"},
        ],
        "timing_coverage": {
            "unclocked_registers": 0,
            "corner_sweep_excludes_unclocked_registers": False,
        },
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
        "violating_endpoints": {
            "status": "ok",
            "setup_truncated": False,
            "hold_truncated": False,
            "setup": [entry(*item) for item in setup],
            "hold": [entry(*item) for item in hold],
        },
        "instance_paths": {
            **{
                f"u_ser_{lane}/{target}": {
                    "into": {
                        side: {
                            "status": "ok",
                            "check_type": side,
                            "startpoint": start,
                            "endpoint": f"u_ser_{lane}/{target}/D",
                            "slack_ns": slack,
                        }
                        for side, start, slack in (
                            ("setup", f"u_ser_{lane}/{check_reports.FEEDBACK}/Q", 0.6),
                            ("hold", "rst", 0.4),
                        )
                    },
                    "out_of": {
                        "setup": {"endpoint": f"u_ser_{lane}/{target}/D", "slack_ns": 0.5}
                    },
                }
                for lane in ("0", "1", "2", "clk")
                for target in (check_reports.FEEDBACK, check_reports.CLOCK_ROOT)
            },
            **{
                f"u_enc_{lane}/_47{bit}_": {
                    "out_of": {
                        side: {
                            "status": "ok",
                            "check_type": side,
                            "startpoint": f"u_enc_{lane}/_47{bit}_/Q",
                            "endpoint": f"u_ser_{lane}/{check_reports.SHIFT[bit]}/D",
                            "slack_ns": slack,
                        }
                        for side, slack in (("setup", 0.9), ("hold", 1.4))
                    }
                }
                for lane in ("0", "1", "2")
                for bit in range(10)
            },
        },
        "electrical_checks": {
            "max_transition": {"coverage": "checked", "violation_count": 0},
            "max_capacitance": {"coverage": "checked", "violation_count": 0},
            "min_pulse_width": {
                "coverage": "checked",
                "violation_count": 0,
                "worst_pin": None,
                "worst_slack_ns": None,
            },
            "min_period": {
                "coverage": "checked",
                "violation_count": 0,
                "worst_pin": None,
                "worst_slack_ns": None,
            },
        },
        "worst_paths_by_group": {
            "status": "ok",
            "reason": None,
            "setup": [
                {
                    "check_type": "setup",
                    "startpoint": "u_enc_0/_470_/Q",
                    "endpoint": "u_ser_0/_54_/D",
                    "slack_ns": 1.1,
                },
                {
                    "check_type": "output_setup",
                    "startpoint": "u_ser_0/_64_/Q",
                    "endpoint": "ser_0[0]",
                    "slack_ns": -1.4,
                },
            ],
            "hold": [],
        },
    }


SDC_UNCHECKED = [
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


def sta_report(template: dict | None = None) -> dict:
    """A six-corner report; every corner is ``template`` under its own name.

    sdc_drift mirrors the committed report: every clock, multicycle and I/O
    line compared, bus bits included; only the generated-clock declaration and
    the propagated-clock command outside the checked subset."""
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


def divider_input_report() -> dict:
    """The probe's two corners, one entry per path, `with` never the one read.
    A reset pin's entry also carries its removal check."""
    return {
        "sdc_drift": {
            "status": "drift",
            "mismatches": [
                {
                    "command": "set_multicycle_path",
                    "bound": bound,
                    key: start,
                    "to": endpoint,
                    "request_value": 1,
                    "sdc_value": None,
                }
                for key, start, endpoint in check_reports.DIVIDER_INPUT_PATHS
                for bound in ("setup", "hold")
            ],
            "unchecked": copy.deepcopy(SDC_UNCHECKED),
        },
        "clock_mode": "propagated",
        "corners": [
            {
                "corner": name,
                "multicycle_paths": [
                    {
                        "index": index,
                        key: start,
                        "to": endpoint,
                        "setup_slack_ns": {"with": 9.0, "without": 0.1},
                        "hold_slack_ns": {"with": 9.0, "without": 0.2},
                    }
                    for index, (key, start, endpoint) in enumerate(
                        check_reports.DIVIDER_INPUT_PATHS
                    )
                ],
            }
            for name in check_reports.DIVIDER_INPUT_CORNERS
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
            ("u_ser_0/_66_/Q", "u_ser_0/_66_/D", "setup", "divider_toggle"),
            ("u_ser_0/_66_/Q", "u_ser_0/_51_/D", "setup", "divider_toggle"),
            ("clk_pix", "u_ser_clk/_52_/D", "setup", "sampler_setup"),
            ("clk_pix", "u_ser_clk/_52_/D", "hold", "sampler_dont_care"),
            ("u_enc_1/_472_/Q", "u_ser_1/_56_/D", "setup", "pixel_to_half_rate"),
            ("rst", "u_ser_0/_66_/D", "setup", "reset_release"),
            ("rst", "u_ser_clk/_51_/D", "setup", "reset_release"),
            ("rst", "u_ser_2/_58_/RESET_B", "setup", "reset_release"),
            ("rst", "u_ser_2/_58_/RESET_B", "hold", "reset_removal_stopped_clock"),
            ("data_1[7]", "u_enc_1/_427_/D", "hold", "pixel_inputs"),
            ("u_enc_0/_433_/Q", "u_enc_0/_449_/D", "setup", "encoder"),
            ("u_ser_clk/_53_/Q", "u_ser_clk/_55_/D", "setup", "half_rate_reg"),
            ("u_ser_0/_64_/Q", "ser_0[1]", "setup", "ser_outputs"),
            ("u_ser_0/_51_/Q", "clk_half_0", "hold", "clk_half_outputs"),
            # a clk_half register feeding a divider pin is not the loop, and is
            # not silenced as one: the structure checks refuse the netlist
            ("u_ser_0/_51_/Q", "u_ser_0/_66_/D", "setup", "unclassified"),
            ("u_ser_0/_66_/Q", "u_ser_0/_53_/D", "setup", "half_rate_reg"),
            # the feedback register resets on RESET_B against clk_bit, which never
            # stops: its recovery and removal are real checks, both required
            ("rst", "u_ser_0/_66_/RESET_B", "setup", "reset_release"),
            ("rst", "u_ser_0/_66_/RESET_B", "hold", "reset_release"),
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

    def test_negative_control_build_without_generated_clock_support(self) -> None:
        # klt before klayout-tools#10034 reports neither field: the half-rate
        # domains then route with no clock tree and no timing repair
        report = par_report()
        report["generated_clocks"] = None
        report["timing_coverage"] = None
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/generated_clocks", failing(checks))
        self.assertIn("par/timing_coverage", failing(checks))

    def test_negative_control_generated_clock_wrong_phase_or_domain(self) -> None:
        for field, value in (
            ("edges", [2, 4, 6]),
            ("period_ns", check_reports.BIT_PERIOD_NS),
            ("clocked_registers", 0),
        ):
            with self.subTest(field=field):
                report = par_report()
                report["generated_clocks"][3][field] = value
                checks = check_reports.Checks()
                check_reports.check_place_and_route(report, par_request(), checks)
                self.assertIn("par/generated_clocks", failing(checks))

    def test_negative_control_a_divider_left_undeclared(self) -> None:
        report = par_report()
        del report["generated_clocks"][2]
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/generated_clocks", failing(checks))

    def test_negative_control_registers_no_clock_reaches(self) -> None:
        report = par_report()
        report["timing_coverage"] = {
            "unclocked_registers": 56,
            "corner_sweep_excludes_unclocked_registers": True,
        }
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertIn("par/timing_coverage", failing(checks))


    def test_negative_control_a_clock_root_back_inside_a_loop(self) -> None:
        # klt lists every load on a generated clock's root net that starts a
        # path back into the root register. The loop closes through the
        # feedback register here, so a routed design of this netlist lists
        # none; a row, or no list at all, is a clock tree inside a loop.
        no_field = par_report()
        del no_field["stages"][1]["feedback_paths"]
        listed = par_report()
        listed["stages"][1]["feedback_paths"] = par_loop_rows()
        one_lane = par_report()
        one_lane["stages"][1]["feedback_paths"] = par_loop_rows()[2:3]
        unmeasured = par_report()
        unmeasured["stages"][1]["feedback_paths"] = [
            dict(row, setup_slack_after_repair_ns=None) for row in par_loop_rows()
        ]
        for label, report in (
            ("no field", no_field),
            ("every root", listed),
            ("one lane", one_lane),
            ("unmeasured", unmeasured),
        ):
            with self.subTest(label):
                checks = check_reports.Checks()
                check_reports.check_place_and_route(report, par_request(), checks)
                self.assertEqual(failing(checks), ["par/clock_roots_off_the_loops"])

    def test_negative_control_generated_clock_on_the_feedback_register(self) -> None:
        # the tree must start at the register that drives clk_half, not at the
        # one the loop closes through
        report = par_report()
        for row, lane in zip(report["generated_clocks"], ("0", "1", "2", "clk")):
            row["pin"] = f"u_ser_{lane}/{check_reports.FEEDBACK}/Q"
        checks = check_reports.Checks()
        check_reports.check_place_and_route(report, par_request(), checks)
        self.assertEqual(failing(checks), ["par/generated_clocks"])


class DividerInputsGate(unittest.TestCase):
    def run_probe(self, report: dict) -> check_reports.Checks:
        checks = check_reports.Checks()
        check_reports.check_divider_inputs(report, checks)
        return checks

    def entry(self, report: dict, corner_index: int = 0, path: int = 5) -> dict:
        return report["corners"][corner_index]["multicycle_paths"][path]

    def test_passes_and_states_both_paths_into_every_divider(self) -> None:
        checks = self.run_probe(divider_input_report())
        self.assertEqual(failing(checks), [])
        text = "\n".join(detail for _, _, detail in checks.rows)
        for _, start, endpoint in check_reports.DIVIDER_INPUT_PATHS:
            self.assertEqual(text.count(f"{start} -> {endpoint} +0.100 ns"), 2)

    def test_negative_control_either_path_alone_fails_its_corner(self) -> None:
        # path 8 is lane 2's toggle loop, path 9 the reset release into the same pin
        for path in (8, 9):
            with self.subTest(path=path):
                report = divider_input_report()
                self.entry(report, 1, path)["setup_slack_ns"]["without"] = -0.001
                self.assertEqual(
                    failing(self.run_probe(report)),
                    ["divider_inputs/ss_100C_1v60/timing"],
                )

    def test_negative_control_a_negative_removal_fails_its_corner(self) -> None:
        # path 1 is the release of rst onto lane 0's feedback register; its
        # recovery passes while its removal does not
        report = divider_input_report()
        self.entry(report, 0, 1)["hold_slack_ns"]["without"] = -0.02
        self.assertEqual(
            failing(self.run_probe(report)), ["divider_inputs/ss_n40C_1v60/timing"]
        )
        text = "\n".join(detail for _, _, detail in self.run_probe(report).rows)
        self.assertIn("rst -> u_ser_0/_66_/RESET_B +0.100 ns, removal -0.020 ns", text)

    def test_negative_control_an_unmeasured_removal_is_not_a_pass(self) -> None:
        for value in (None, float("nan")):
            with self.subTest(value=value):
                report = divider_input_report()
                self.entry(report, 0, 1)["hold_slack_ns"]["without"] = value
                checks = self.run_probe(report)
                self.assertEqual(failing(checks), ["divider_inputs/measured"])

    def test_the_slack_read_is_the_one_without_the_exception(self) -> None:
        report = divider_input_report()
        self.entry(report)["setup_slack_ns"] = {"with": 5.0, "without": -0.2}
        self.assertEqual(
            failing(self.run_probe(report)), ["divider_inputs/ss_n40C_1v60/timing"]
        )

    def test_negative_control_an_unmeasured_path_is_not_a_pass(self) -> None:
        def unmeasured(value):
            return lambda report: self.entry(report)["setup_slack_ns"].update(without=value)

        def drop_corner(report):
            del report["corners"][1]

        def drop_entry(report):
            del report["corners"][0]["multicycle_paths"][3]

        def other_startpoint(report):
            self.entry(report)["from_port"] = "clk_pix"

        def reset_release_onto_a_data_pin(report):
            # rst does not reach the feedback register's D, only its RESET_B
            self.entry(report, 0, 1)["to"] = "u_ser_0/_66_/D"

        for label, edit in (
            ("null", unmeasured(None)),
            ("infinite", unmeasured(float("inf"))),
            ("corner", drop_corner),
            ("entry", drop_entry),
            ("startpoint", other_startpoint),
            ("reset release onto a data pin", reset_release_onto_a_data_pin),
        ):
            with self.subTest(label):
                report = divider_input_report()
                edit(report)
                checks = self.run_probe(report)
                self.assertEqual(failing(checks), ["divider_inputs/measured"])
                self.assertFalse(
                    [name for name, *_ in checks.rows if name.endswith("/timing")]
                )

    def test_negative_control_another_constraint_set(self) -> None:
        def ideal_clock(report):
            report["clock_mode"] = "ideal"

        def drifted_input_delay(report):
            report["sdc_drift"]["mismatches"].append(
                {"command": "set_input_delay", "bound": "max", "to": "rst"}
            )

        def two_cycle_selection(report):
            report["sdc_drift"]["mismatches"][0]["request_value"] = 2

        def io_line_unchecked(report):
            report["sdc_drift"]["unchecked"].append({"command": "set_input_delay"})

        for edit in (ideal_clock, drifted_input_delay, two_cycle_selection, io_line_unchecked):
            with self.subTest(edit.__name__):
                report = divider_input_report()
                edit(report)
                self.assertEqual(
                    failing(self.run_probe(report)), ["divider_inputs/sdc_of_record"]
                )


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

    def test_negative_control_failing_handoff_hold(self) -> None:
        # the verdict is the worst path out of a character bit register after parasitics
        for side in ("setup", "hold"):
            with self.subTest(side=side):
                template = corner(
                    hold=[("u_enc_0/_470_/Q", "u_ser_0/_54_/D", -0.05)]
                )
                template["instance_paths"]["u_enc_1/_473_"]["out_of"][side][
                    "slack_ns"
                ] = -0.05
                report = sta_report(template)
                checks, failures = self.run_sta(report)
                self.assertEqual(failures, list(check_reports.CORNERS))
                rows = dict((name, text) for name, _, text in checks.rows)
                self.assertIn(
                    f"{'setup' if side == 'setup' else 'hold'} -0.050 ns",
                    rows[f"sta/{check_reports.CORNERS[0]}/handoff_measured"],
                )
                self.assertIn("1 handoff endpoints in the violating list", str(rows))

    def test_negative_control_negative_handoff_slack_endpoint(self) -> None:
        report = sta_report(corner(setup=[("u_enc_0/_470_/Q", "u_ser_0/_54_/D", -0.1)]))
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))
        self.assertIn(f"sta/{check_reports.CORNERS[0]}/timing", failing(checks))

    def test_negative_control_failing_divider_input(self) -> None:
        # the verdict is the worst path into a divider's D after parasitics
        for side in ("setup", "hold"):
            with self.subTest(side=side):
                template = corner()
                template["instance_paths"]["u_ser_2/_51_"]["into"][side][
                    "slack_ns"
                ] = -0.02
                report = sta_report(template)
                checks, failures = self.run_sta(report)
                self.assertEqual(failures, list(check_reports.CORNERS))
                rows = dict((name, text) for name, _, text in checks.rows)
                self.assertIn(
                    f"{side} -0.020 ns",
                    rows[f"sta/{check_reports.CORNERS[0]}/divider_toggle"],
                )

    def test_the_feedback_registers_reset_recovery_is_a_divider_input(self) -> None:
        # klt's worst path into the feedback register can be the recovery of
        # its RESET_B: it is one of that register's inputs and is read like
        # the rest, while the clock register has no RESET_B to report
        template = corner()
        template["instance_paths"]["u_ser_0/_66_"]["into"]["setup"].update(
            endpoint="u_ser_0/_66_/RESET_B", startpoint="rst", slack_ns=0.3
        )
        checks, failures = self.run_sta(sta_report(template))
        self.assertEqual(failures, [])
        rows = {name: text for name, _, text in checks.rows}
        self.assertIn(
            "setup +0.300 ns (rst -> u_ser_0/_66_/RESET_B)",
            rows[f"sta/{check_reports.CORNERS[0]}/divider_toggle"],
        )
        template = corner()
        template["instance_paths"]["u_ser_0/_51_"]["into"]["setup"]["endpoint"] = (
            "u_ser_0/_51_/RESET_B"
        )
        checks, failures = self.run_sta(sta_report(template))
        self.assertEqual(failures, [])
        self.assertIn(f"sta/{check_reports.CORNERS[0]}/divider_toggle", failing(checks))

    def test_negative_control_loop_violation_not_seen_in_the_instance_paths(self) -> None:
        # the violating list is the other half of the evidence
        report = sta_report(corner(setup=[("u_ser_0/_66_/Q", "u_ser_0/_66_/D", -0.1)]))
        _, failures = self.run_sta(report)
        self.assertEqual(failures, list(check_reports.CORNERS))

    def test_negative_control_handoff_measurement_missing(self) -> None:
        # without the worst path out of every character bit register the
        # corner has no timing verdict: it is missing evidence, not a pass
        report = sta_report()
        del report["corners"][0]["instance_paths"]["u_enc_1/_473_"]
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, [])
        self.assertIn(
            f"sta/{check_reports.CORNERS[0]}/handoff_measured", failing(checks)
        )
        self.assertNotIn(f"sta/{check_reports.CORNERS[0]}/timing", [n for n, _, _ in checks.rows])

    def test_negative_control_divider_measurement_missing(self) -> None:
        report = sta_report()
        del report["corners"][0]["instance_paths"]["u_ser_clk/_51_"]
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, [])
        self.assertIn(
            f"sta/{check_reports.CORNERS[0]}/divider_toggle", failing(checks)
        )
        self.assertNotIn(f"sta/{check_reports.CORNERS[0]}/timing", [n for n, _, _ in checks.rows])

    def test_negative_control_failing_handoff_after_parasitics(self) -> None:
        # the verdict is the worst path out of a character bit register after
        # parasitics, setup and hold, with no timing exception to relax either
        for side, sign in (("setup", -0.02), ("hold", -0.05)):
            with self.subTest(side=side):
                template = corner()
                template["instance_paths"]["u_enc_2/_478_"]["out_of"][side][
                    "slack_ns"
                ] = sign
                report = sta_report(template)
                checks, failures = self.run_sta(report)
                self.assertEqual(failures, list(check_reports.CORNERS))
                rows = dict((name, text) for name, _, text in checks.rows)
                self.assertIn(
                    f"{side} {sign:+.3f} ns",
                    rows[f"sta/{check_reports.CORNERS[0]}/handoff_measured"],
                )
                self.assertIn(
                    f"handoff setup +0.900 ns, {side} {sign:+.3f} ns" if side == "hold" else f"handoff {side} {sign:+.3f} ns",
                    rows[f"sta/{check_reports.CORNERS[0]}/timing"],
                )

    def test_invalid_instance_path_withholds_corner_verdict(self) -> None:
        for instance, direction, row, wrong_destinations in (
            (
                "u_enc_1/_473_", "out_of", "handoff_measured",
                ("u_enc_1/_468_/D", "u_ser_1/_56_/D", "u_ser_0/_57_/D"),
            ),
            (
                "u_ser_1/_51_", "into", "divider_toggle",
                ("u_ser_2/_51_/D", "u_ser_1/_52_/D", "u_ser_1/_66_/D"),
            ),
            (
                "u_ser_1/_66_", "into", "divider_toggle",
                ("u_ser_2/_66_/D", "u_ser_1/_51_/D"),
            ),
        ):
            changes = [
                {"status": "no_paths", "slack_ns": None},
                {"status": "unavailable", "slack_ns": None},
                {"status": "inconsistent"},
                {"check_type": "output_setup"},
                {"startpoint": "u_ser_2/_66_/Q"},
                {"startpoint": "u_ser_1/_51_/Q"},
                *({"endpoint": pin} for pin in wrong_destinations),
                *({"slack_ns": value} for value in (None, float("nan"), float("inf"))),
            ]
            for side in ("setup", "hold"):
                for change in changes:
                    with self.subTest(instance=instance, side=side, change=change):
                        report = sta_report()
                        first = report["corners"][0]
                        first["instance_paths"][instance][direction][side].update(change)
                        checks, _ = self.run_sta(report)
                        tag = f"sta/{first['corner']}"
                        self.assertEqual(failing(checks), [f"{tag}/{row}"])
                        self.assertIn(f"{instance} {side}", checks.failures[0][1])
                        self.assertNotIn(f"{tag}/timing", [name for name, _, _ in checks.rows])

    def test_pulse_width_violation_is_named_as_not_met(self) -> None:
        row = f"sta/{check_reports.CORNERS[0]}/electrical"
        template = corner()
        checks, _ = self.run_sta(sta_report(template))
        self.assertNotIn("NOT MET", {name: text for name, _, text in checks.rows}[row])
        template["electrical_checks"]["min_pulse_width"].update(
            violation_count=1,
            worst_pin="u_ser_1/_66_/CLK",
            worst_slack_ns=-0.12,
            unit="ns",
        )
        checks, _ = self.run_sta(sta_report(template))
        detail = {name: text for name, _, text in checks.rows}[row]
        self.assertIn("NOT MET: spec row D6 requires min_pulse_width", detail)

    def test_a_pulse_width_miss_off_the_divider_is_not_attributed_to_d6(self) -> None:
        row = f"sta/{check_reports.CORNERS[0]}/electrical"
        template = corner()
        template["electrical_checks"]["min_pulse_width"].update(
            violation_count=1,
            worst_pin="u_ser_0/_54_/CLK",
            worst_slack_ns=-0.12,
            unit="ns",
        )
        checks, _ = self.run_sta(sta_report(template))
        detail = {name: text for name, _, text in checks.rows}[row]
        self.assertNotIn("NOT MET: spec row D6", detail)
        self.assertIn("whether spec row D6 is met is not established", detail)

    def test_electrical_checks_are_reported_and_never_gated(self) -> None:
        template = corner()
        for name, metric, value, unit in (
            ("max_transition", "worst_excess", 0.02, "ns"),
            ("max_capacitance", "worst_excess", 0.03, "pF"),
            ("min_pulse_width", "worst_slack_ns", -0.12, "ns"),
            ("min_period", "worst_slack_ns", -0.04, "ns"),
        ):
            template["electrical_checks"][name].update(
                violation_count=1, worst_pin="u_ser_1/_51_/CLK", unit=unit
            )
            template["electrical_checks"][name][metric] = value
        checks, _ = self.run_sta(sta_report(template))
        self.assertEqual(failing(checks), [])
        rows = {name: text for name, _, text in checks.rows}
        detail = rows[f"sta/{check_reports.CORNERS[0]}/electrical"]
        for name, measurement in (
            ("max_transition", "excess +0.020 ns"),
            ("max_capacitance", "excess +0.030 pF"),
            ("min_pulse_width", "slack -0.120 ns"),
            ("min_period", "slack -0.040 ns"),
        ):
            self.assertIn(f"{name} 1 (worst u_ser_1/_51_/CLK {measurement})", detail)

    def test_negative_control_electrical_check_not_run(self) -> None:
        report = sta_report()
        report["corners"][0]["electrical_checks"]["min_pulse_width"]["coverage"] = "unsupported"
        checks, failures = self.run_sta(report)
        self.assertEqual(failures, [])
        self.assertIn(f"sta/{check_reports.CORNERS[0]}/electrical", failing(checks))

    def test_required_classes_fail_the_corner(self) -> None:
        for start, end, side in (
            ("u_ser_0/_66_/Q", "u_ser_0/_66_/D", "setup"),
            ("u_ser_0/_66_/Q", "u_ser_0/_51_/D", "setup"),
            ("rst", "u_ser_0/_66_/D", "setup"),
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
                    ("u_ser_0/_64_/Q", "ser_0[0]", -0.4),
                    ("u_ser_0/_51_/Q", "clk_half_0", -0.1),
                ],
                hold=[
                    ("clk_pix", "u_ser_0/_52_/D", -0.5),
                    ("rst", "u_ser_0/_58_/RESET_B", -0.3),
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

    def test_negative_control_io_line_silently_unchecked(self) -> None:
        # "match" means nothing for a line the reader did not parse: on the
        # pinned klt no I/O line may be unchecked
        report = sta_report()
        report["sdc_drift"]["unchecked"].append(
            {
                "command": "set_input_delay",
                "line": 30,
                "reason": "unsupported option or argument form",
            }
        )
        checks, _ = self.run_sta(report)
        self.assertIn("sta/sdc_compared", failing(checks))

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
        self.assertIn("sta/sdc_compared", failing(checks))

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
            for stage in (
                "synthesize",
                "place_and_route",
                "sta",
                "sta_divider_inputs",
                "lvs",
                "drc",
                "erc",
            )
        }

    def test_passes(self) -> None:
        checks = check_reports.Checks()
        check_reports.check_toolchain(self.reports(), checks)
        self.assertEqual(failing(checks), [])

    def test_negative_control_report_from_another_build(self) -> None:
        reports = self.reports()
        reports["drc"]["provenance"]["klt_git_commit"] = OTHER_COMMIT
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
        ] + [
            name
            for name in check_reports.DIVIDER_INPUT_CORNERS
            if f"[FAIL] divider_inputs/{name}/timing:" in text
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
                        corner(setup=[("u_ser_0/_64_/Q", "ser_0[0]", -0.4)])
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

    def test_failing_or_unmeasured_divider_input_is_a_verdict_of_its_own(self) -> None:
        for value, enforced, integrity, verdict in (
            (-0.02, 1, 0, "FAILS the required classes at ss_n40C_1v60 (divider inputs)"),
            (None, 1, 1, "unavailable because the divider inputs were not measured"),
        ):
            for enforce_timing in (False, True):
                with self.subTest(value=value, enforce_timing=enforce_timing):
                    reports = check_reports.load_reports()
                    reports["sta"]["corners"] = sta_report()["corners"]
                    probe = divider_input_report()
                    probe["corners"][0]["multicycle_paths"][0]["setup_slack_ns"][
                        "without"
                    ] = value
                    reports["sta_divider_inputs"].update(probe)
                    with (
                        patch.object(check_reports, "load_reports", return_value=reports),
                        contextlib.redirect_stdout(io.StringIO()) as out,
                    ):
                        code = check_reports.run(enforce_timing)
                    self.assertEqual(
                        code, enforced if enforce_timing else integrity, out.getvalue()
                    )
                    self.assertIn(f"timing verdict: {verdict}", out.getvalue())

    def test_negative_divider_slack_changes_only_the_timing_verdict(self) -> None:
        report = sta_report()
        first = report["corners"][0]
        first["instance_paths"] = copy.deepcopy(first["instance_paths"])
        first["instance_paths"]["u_ser_0/_66_"]["into"]["setup"]["slack_ns"] = -0.02
        for enforce_timing in (False, True):
            with self.subTest(enforce_timing=enforce_timing):
                code, output = self.run_with_corners(report["corners"], enforce_timing)
                self.assertEqual(code, int(enforce_timing), output)
                self.assertIn(f"[PASS] sta/{first['corner']}/divider_toggle:", output)
                self.assertIn(f"[FAIL] sta/{first['corner']}/timing:", output)


if __name__ == "__main__":
    unittest.main()
