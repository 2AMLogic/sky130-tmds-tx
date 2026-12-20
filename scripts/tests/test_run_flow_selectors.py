"""Tests for flow/run_flow.py's STA selector check.

klt resolves the STA request's instance-name selectors against the loaded
design, so a re-synthesis that renumbers cells would not fail on its own: it
would constrain whichever registers inherited the names. verify_sta_selectors
refuses that. These tests pin it to the committed netlist and request, and
give it netlists and requests that have drifted in each way it must catch.
Stdlib only; no klt is run.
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


def check(request: dict, netlist: Path) -> None:
    with contextlib.redirect_stdout(io.StringIO()):
        run_flow.verify_sta_selectors(request, netlist)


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

    def test_negative_control_probe_turned_into_a_real_multicycle(self) -> None:
        request = self.request()
        request["constraints"]["multicycle_paths"][0]["setup"] = 2
        with self.assertRaisesRegex(run_flow.StageError, "multicycle_paths"):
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


if __name__ == "__main__":
    unittest.main()
