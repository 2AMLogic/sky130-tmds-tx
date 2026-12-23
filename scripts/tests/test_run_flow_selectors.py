"""Tests for flow/run_flow.py's clock and selector checks.

klt resolves the STA request's instance-name selectors against the loaded
design, so a re-synthesis that renumbers cells would not fail on its own: it
would constrain whichever registers inherited the names. verify_sta_selectors
refuses that. verify_clock_declarations refuses a P&R request that declares
other clocks than the STA request signs off, so no domain is routed without
the tree it is later timed under. verify_divider_inputs_request refuses a
divider-input probe that is not the STA request plus its eight path selections.
These tests pin all three to the committed requests and netlist, and give them
netlists and requests that have drifted in each way they must catch. Stdlib
only; no klt is run.
"""

from __future__ import annotations

import contextlib
import io
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "flow"))
import run_flow  # (import after a sys.path insert, on purpose)

NETLIST = REPO_ROOT / "layout" / "tmds_tx_digital.synth.v"
REQUEST = REPO_ROOT / "flow" / "request-sta-tmds_tx_digital.json"
PAR_REQUEST = REPO_ROOT / "flow" / "request-par.json"
PROBE_REQUEST = REPO_ROOT / "flow" / "request-sta-divider-inputs.json"


def check(request: dict, netlist: Path) -> None:
    with contextlib.redirect_stdout(io.StringIO()):
        run_flow.verify_sta_selectors(request, netlist)


def declare(par_request: dict, sta_request: dict) -> None:
    with contextlib.redirect_stdout(io.StringIO()):
        run_flow.verify_clock_declarations(par_request, sta_request)


class CommittedSelectors(unittest.TestCase):
    def test_committed_request_matches_the_committed_netlist(self) -> None:
        check(json.loads(REQUEST.read_text(encoding="utf-8")), NETLIST)

    def test_roles_are_the_ones_the_request_documentation_claims(self) -> None:
        roles = run_flow.register_roles(NETLIST)
        encoder = roles["tmds_encoder"]
        serializer = roles["tmds_serializer"]
        self.assertEqual(sorted(encoder["tmds[0]"]), ["_470_"])
        self.assertEqual(sorted(encoder["tmds[9]"]), ["_479_"])
        self.assertEqual(serializer["div_q"], ["_47_"])
        self.assertEqual(serializer["pix_d"], ["_48_"])
        self.assertEqual(sorted(serializer["sh[0]"]), ["_50_"])
        self.assertEqual(sorted(serializer["sh[9]"]), ["_59_"])
        self.assertIn("_47_", serializer["<clk_bit>"])
        self.assertNotIn("_48_", serializer["<clk_bit>"])


class Scratch(unittest.TestCase):
    def scratch(self) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        return tmp


class DriftedNetlist(Scratch):
    """Negative controls: the request is unchanged, the netlist was renumbered."""

    def renumbered(self, old: str, new: str) -> Path:
        text = NETLIST.read_text(encoding="utf-8")
        pattern = re.compile(
            r"(sky130_fd_sc_hd__df\w+ )" + re.escape(old) + r"( \(\n\s*\.CLK)"
        )
        self.assertTrue(pattern.search(text), f"{old} is not a register in the netlist")
        tmp = self.scratch() / "renumbered.v"
        tmp.write_text(
            pattern.sub(lambda m: m.group(1) + new + m.group(2), text), encoding="utf-8"
        )
        return tmp

    def test_negative_control_renumbered_character_bit_register(self) -> None:
        netlist = self.renumbered("_472_", "_482_")
        with self.assertRaisesRegex(run_flow.StageError, "tmds_encoder.*_47\\?_"):
            check(json.loads(REQUEST.read_text(encoding="utf-8")), netlist)

    def test_negative_control_renumbered_shift_register(self) -> None:
        netlist = self.renumbered("_53_", "_63_")
        with self.assertRaisesRegex(
            run_flow.StageError, "tmds_serializer.*shift registers"
        ):
            check(json.loads(REQUEST.read_text(encoding="utf-8")), netlist)

    def test_negative_control_divider_no_longer_under_the_generated_clock_pin(
        self,
    ) -> None:
        netlist = self.renumbered("_47_", "_46_")
        with self.assertRaises(run_flow.StageError):
            check(json.loads(REQUEST.read_text(encoding="utf-8")), netlist)

    def test_negative_control_netlist_without_the_expected_registers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            empty = Path(tmp) / "empty.v"
            empty.write_text("module tmds_tx_digital(); endmodule\n", encoding="utf-8")
            with self.assertRaisesRegex(run_flow.StageError, "no tmds_encoder"):
                check(json.loads(REQUEST.read_text(encoding="utf-8")), empty)


class DriftedRequest(Scratch):
    """Negative controls: the netlist is unchanged, the request names other pins."""

    def request(self) -> dict:
        return json.loads(REQUEST.read_text(encoding="utf-8"))

    def test_negative_control_generated_clock_on_the_sampler(self) -> None:
        request = self.request()
        request["constraints"]["generated_clocks"][1]["pin"] = "u_ser_1/_48_/Q"
        with self.assertRaisesRegex(run_flow.StageError, "generated_clocks pins"):
            check(request, NETLIST)

    def test_negative_control_report_instances_naming_shift_registers(self) -> None:
        request = self.request()
        request["constraints"]["report_instances"] = ["u_ser_0/_50_"]
        with self.assertRaisesRegex(run_flow.StageError, "report_instances"):
            check(request, NETLIST)

    def test_negative_control_any_multicycle_entry(self) -> None:
        # a hold multiplier on the handoff or the divider loop would relax the
        # very checks report_instances is there to measure
        for entry in (
            {"from": "u_enc_*/_47?_", "to": "u_ser_*/_5?_", "setup": 1, "hold": 1},
            {"from": "u_ser_*/_47_", "to": "u_ser_*/_47_", "setup": 2, "hold": 0},
        ):
            with self.subTest(entry=entry):
                request = self.request()
                request["constraints"]["multicycle_paths"] = [entry]
                with self.assertRaisesRegex(run_flow.StageError, "multicycle_paths"):
                    check(request, NETLIST)

    def test_negative_control_handoff_registers_left_out_of_report_instances(self) -> None:
        request = self.request()
        request["constraints"]["report_instances"].remove("u_enc_1/_473_")
        with self.assertRaisesRegex(run_flow.StageError, "report_instances"):
            check(request, NETLIST)

    def test_negative_control_divider_clocked_by_clk_pix(self) -> None:
        text = NETLIST.read_text(encoding="utf-8")
        head, _, tail = text.partition("module tmds_serializer")
        self.assertIn(".CLK(clk_bit)", tail)
        tmp = self.scratch() / "reclocked.v"
        tmp.write_text(
            head
            + "module tmds_serializer"
            + tail.replace(".CLK(clk_bit)", ".CLK(clk_pix)"),
            encoding="utf-8",
        )
        with self.assertRaisesRegex(run_flow.StageError, "not clocked by clk_bit"):
            check(self.request(), tmp)


class ClockDeclarations(unittest.TestCase):
    """The P&R request declares the clocks the STA request signs off."""

    def committed(self) -> tuple[dict, dict]:
        return (
            json.loads(PAR_REQUEST.read_text(encoding="utf-8")),
            json.loads(REQUEST.read_text(encoding="utf-8")),
        )

    def test_committed_requests_declare_the_same_clocks(self) -> None:
        par_request, sta_request = self.committed()
        declare(par_request, sta_request)
        self.assertEqual(len(par_request["constraints"]["generated_clocks"]), 4)

    def test_the_order_of_the_generated_clock_entries_does_not_matter(self) -> None:
        par_request, sta_request = self.committed()
        par_request["constraints"]["generated_clocks"].reverse()
        declare(par_request, sta_request)

    def test_negative_control_a_divider_missing_from_the_par_request(self) -> None:
        par_request, sta_request = self.committed()
        del par_request["constraints"]["generated_clocks"][2]
        with self.assertRaisesRegex(run_flow.StageError, "generated_clocks"):
            declare(par_request, sta_request)

    def test_negative_control_no_generated_clock_declared(self) -> None:
        par_request, sta_request = self.committed()
        par_request["constraints"]["generated_clocks"] = []
        with self.assertRaisesRegex(run_flow.StageError, "no generated clocks"):
            declare(par_request, sta_request)

    def test_negative_control_another_phase(self) -> None:
        par_request, sta_request = self.committed()
        par_request["constraints"]["generated_clocks"][0]["edges"] = [2, 4, 6]
        with self.assertRaisesRegex(run_flow.StageError, "generated_clocks"):
            declare(par_request, sta_request)

    def test_negative_control_generated_clock_on_the_sampler(self) -> None:
        par_request, sta_request = self.committed()
        par_request["constraints"]["generated_clocks"][1]["pin"] = "u_ser_1/_48_/Q"
        with self.assertRaisesRegex(run_flow.StageError, "generated_clocks"):
            declare(par_request, sta_request)

    def test_negative_control_another_root_period(self) -> None:
        par_request, sta_request = self.committed()
        par_request["constraints"]["clocks"][0]["period_ns"] = 2.69
        with self.assertRaisesRegex(run_flow.StageError, "root clocks"):
            declare(par_request, sta_request)

    def test_negative_control_reset_routed_untimed_or_against_another_clock(self) -> None:
        def untimed(constraints):
            del constraints["input_delay_ns"]

        def another_budget(constraints):
            constraints["input_delay_ns"] = 0.0

        def another_primary_clock(constraints):
            constraints["clocks"].reverse()

        for edit, message in (
            (untimed, "input_delay_ns None"),
            (another_budget, "input_delay_ns 0.0"),
            (another_primary_clock, "primary clock clk_bit"),
        ):
            with self.subTest(edit.__name__):
                par_request, sta_request = self.committed()
                edit(par_request["constraints"])
                with self.assertRaisesRegex(run_flow.StageError, message):
                    declare(par_request, sta_request)


class DividerInputsProbe(unittest.TestCase):
    """The probe times the STA request's own design, at the slow corners."""

    def committed(self) -> tuple[dict, dict]:
        return (
            json.loads(PROBE_REQUEST.read_text(encoding="utf-8")),
            json.loads(REQUEST.read_text(encoding="utf-8")),
        )

    def test_committed_probe_is_the_sta_request_plus_its_selections(self) -> None:
        run_flow.verify_divider_inputs_request(*self.committed())

    def test_negative_control_each_way_the_probe_can_drift(self) -> None:
        def relax_rst(probe):
            probe["constraints"]["input_delays"]["rst"]["max_ns"] = 0.0

        def slow_clock(probe):
            probe["constraints"]["clocks"][1]["period_ns"] = 2.0

        def other_phase(probe):
            probe["constraints"]["generated_clocks"][0]["edges"] = [2, 4, 6]

        def no_parasitics(probe):
            del probe["spef"]

        def other_corners(probe):
            probe["pdk"]["corners"] = ["tt_025C_1v80"]

        def two_cycles(probe):
            probe["constraints"]["multicycle_paths"][0]["setup"] = 2

        def missing_divider(probe):
            del probe["constraints"]["multicycle_paths"][7]

        def extra_exception(probe):
            probe["constraints"]["false_path_from"] = ["rst"]

        for edit, message in (
            (relax_rst, "input_delays"),
            (slow_clock, "clocks"),
            (other_phase, "generated_clocks"),
            (no_parasitics, "spef is not"),
            (other_corners, "pdk"),
            (two_cycles, "multicycle_paths"),
            (missing_divider, "multicycle_paths"),
            (extra_exception, "false_path_from"),
        ):
            with self.subTest(edit.__name__):
                probe, sta_request = self.committed()
                edit(probe)
                with self.assertRaisesRegex(run_flow.StageError, message):
                    run_flow.verify_divider_inputs_request(probe, sta_request)


if __name__ == "__main__":
    unittest.main()
