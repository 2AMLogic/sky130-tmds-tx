#!/usr/bin/env python3
"""Check the committed klt JSON reports under flow/reports/ against issue #5's gates.

Stdlib only: reads the reports and the committed artifacts they name, runs
no klt, needs no PDK. Two modes:

    python3 flow/check_reports.py               # evidence integrity (CI)
    python3 flow/check_reports.py --timing-gate # integrity + the timing verdict

Integrity is what makes the committed evidence usable at all: every report
parses, was produced by the pinned klt build (layout/toolchain.json), names
committed artifacts whose bytes still hash to what the report recorded, and
carries the structural gates:

  P&R    power.pdn true, a named tapcell master, routing and antenna clean,
         the four generated half-rate clocks reported with 14 registers
         each and no register that no declared clock reaches in flow
         (klayout-tools#10034), and each divider's own feedback load kept off
         the clock tree it drives (klayout-tools#10098)
  LVS    status and power_connectivity.status both "match", nothing unchecked
  DRC    status "clean", zero violations
  ERC    erc_status "clean", one island per supply, missing_tie checked, and a
         supply spec that declares both supplies over every P&R strap layer

Both modes require complete setup and hold endpoint lists and report the
recorded clock uncertainty, timing derate and clock transition settings. The
request carries no timing exception, and the verdict reads what klt measured
after read_spef: the violating endpoint lists, and the per-instance paths
that measure the handoff (out of the thirty character bit registers) and the
divider input (into each divide-by-two register). The worst path into a
divider hides the other one that ends there, so the toggle loop and the reset
release into each divider are both read from a second report,
flow/reports/sta-divider-inputs.json: the same constraints on the same DEF and
SPEF at the two slow corners, with one selection per path. Its rows count in
the timing verdict.
The timing verdict is reported in both modes and enforced only in
--timing-gate. Every violating endpoint is classified by the startpoint and
endpoint klt names, and only classes the RTL or the clocks themselves
require count against the verdict:

  gated      divider_toggle (clk_bit, 1 T)   encoder (clk_pix, 10 T)
             half_rate_reg (clk_half, 2 T)  pixel_to_half_rate (the handoff)
             sampler_setup                 reset_release   pixel_inputs
             and anything unclassified
  reported   ser_outputs, clk_half_outputs: budgets this flow assumed for the
             final multiplexer of issue #3, not ratified requirements
  documented sampler hold (one clk_half sample per pixel period coincides
             with clk_pix's falling edge: a functional don't-care that this
             record does not except) and reset removal on RESET_B (checked against a
             clk_half edge the stopped divider cannot produce). Both are
             spelled out in flow/README.md; neither is a waiver of a path
             the design relies on.

Exit codes: 0 pass, 1 a check failed, 2 the reports cannot be read at all.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
REPORTS = REPO_ROOT / "flow" / "reports"
LAYOUT = REPO_ROOT / "layout"
PIN = LAYOUT / "toolchain.json"

TOP = "tmds_tx_digital"
CORNERS = (
    "ss_n40C_1v60",
    "ss_100C_1v60",
    "tt_025C_1v80",
    "tt_100C_1v80",
    "ff_n40C_1v95",
    "ff_100C_1v95",
)
#: 742.5 Mb/s: one bit period T, clk_half = 2 T. Ratio-exact, as the requests state them.
BIT_PERIOD_NS = 1.3468013468
HALF_RATE_PERIOD_NS = 2 * BIT_PERIOD_NS

REPORT_FILES = {
    "synthesize": "synthesize.json",
    "place_and_route": "place-and-route.json",
    "sta": "sta.json",
    "sta_divider_inputs": "sta-divider-inputs.json",
    "drc": "drc.json",
    "erc_spec": "erc-supply-spec.json",
}

_SER = r"u_ser_(?:0|1|2|clk)/"
_LANE = r"(?:0|1|2|clk)"
LANES = ("0", "1", "2", "clk")

#: Instance names in layout/tmds_tx_digital.synth.v. ABC numbers each module's
#: cells in its own order, so a change to the serializer's logic renumbers
#: them all; flow/run_flow.py refuses a netlist in which these names no longer
#: carry the nets they are read as here (verify_sta_selectors).
CLOCK_ROOT = "_51_"  # div_q: its Q is clk_half, the generated clock's source
FEEDBACK = "_66_"  # div_fb_q: the register the toggle loop closes through
SAMPLER = "_52_"  # pix_d: the clk_pix sampler
SHIFT = tuple(f"_{54 + bit}_" for bit in range(10))  # sh[0] .. sh[9]
#: The 14 registers of each clk_half domain: the sampler, its pipeline stage,
#: the shift register, the output register -- and, separately, the two
#: registers of the divider itself, which are on clk_bit.
HALF_RATE = tuple(f"_{number}_" for number in range(52, 66))
#: What flow/request-sta-divider-inputs.json measures: the required check of
#: every path that ends at an input of a divide-by-two register, at the corners
#: where one can be the worse one and hide the other. Each lane has two such
#: registers: the toggle loop closes through FEEDBACK, and CLOCK_ROOT takes
#: FEEDBACK's value for clk_half. Four paths per lane: the loop, the release of
#: `rst` onto FEEDBACK's RESET_B (it has no other reset input, and its clock
#: never stops, so that recovery check is real), FEEDBACK into CLOCK_ROOT's D,
#: and the release of `rst` into that D.
DIVIDER_INPUT_CORNERS = ("ss_n40C_1v60", "ss_100C_1v60")
DIVIDER_INPUT_PATHS = tuple(
    (key, start, f"u_ser_{lane}/{target}")
    for lane in LANES
    for key, start, target in (
        ("from", f"u_ser_{lane}/{FEEDBACK}", f"{FEEDBACK}/D"),
        ("from_port", "rst", f"{FEEDBACK}/RESET_B"),
        ("from", f"u_ser_{lane}/{FEEDBACK}", f"{CLOCK_ROOT}/D"),
        ("from_port", "rst", f"{CLOCK_ROOT}/D"),
    )
)


class ReportError(RuntimeError):
    """A report cannot be read at all."""


def classify(startpoint: str, endpoint: str, side: str) -> str:
    """Name the timing class of one violating endpoint, from klt's own pin names."""
    if re.fullmatch(_SER + FEEDBACK + r"/Q", startpoint) and re.fullmatch(
        _SER + rf"(?:{FEEDBACK}|{CLOCK_ROOT})/D", endpoint
    ):
        return "divider_toggle"
    if startpoint == "clk_pix" and re.fullmatch(_SER + SAMPLER + r"/D", endpoint):
        return "sampler_dont_care" if side == "hold" else "sampler_setup"
    if re.fullmatch(r"u_enc_(?:0|1|2)/_47\d_/Q", startpoint) and endpoint in {
        f"u_ser_{lane}/{name}/D" for lane in ("0", "1", "2") for name in SHIFT
    }:
        return "pixel_to_half_rate"
    if startpoint == "rst":
        # The removal check on a half-rate register is timed against a
        # clk_half edge that sits just after the release in STA's periodic,
        # latency-less clock model. The divider holds clk_half low while rst
        # is asserted, so no such edge exists; the recovery check on the same
        # pin (side "setup") is real. The feedback register is on clk_bit,
        # which never stops: both of its reset checks are real.
        stopped_clock = not re.match(_SER + FEEDBACK + r"/", endpoint)
        if side == "hold" and endpoint.endswith("/RESET_B") and stopped_clock:
            return "reset_removal_stopped_clock"
        return "reset_release"
    if re.match(r"(?:data|ctrl|de)_", startpoint):
        return "pixel_inputs"
    if startpoint.startswith("u_enc_") and endpoint.startswith("u_enc_"):
        return "encoder"
    if startpoint.startswith("u_ser_") and re.fullmatch(
        _SER + rf"(?:{'|'.join(HALF_RATE)})/D", endpoint
    ):
        return "half_rate_reg"
    if re.match(rf"ser_{_LANE}\[", endpoint):
        return "ser_outputs"
    if re.match(rf"clk_half_{_LANE}$", endpoint):
        return "clk_half_outputs"
    return "unclassified"


GATED_CLASSES = (
    "divider_toggle",
    "encoder",
    "half_rate_reg",
    "pixel_to_half_rate",
    "sampler_setup",
    "reset_release",
    "pixel_inputs",
    "unclassified",
)
REPORTED_CLASSES = ("ser_outputs", "clk_half_outputs")
DOCUMENTED_CLASSES = ("sampler_dont_care", "reset_removal_stopped_clock")


def load_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ReportError(f"{path.relative_to(REPO_ROOT)} is missing") from exc
    except ValueError as exc:
        raise ReportError(
            f"{path.relative_to(REPO_ROOT)} is not valid JSON: {exc}"
        ) from exc


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def field(obj, *path, default=...):
    """Walk nested dicts/lists; raise ReportError naming the missing field."""
    node = obj
    walked = []
    for key in path:
        walked.append(key)
        if (
            isinstance(node, dict)
            and key in node
            or isinstance(node, list)
            and isinstance(key, int)
            and -len(node) <= key < len(node)
        ):
            node = node[key]
        elif default is not ...:
            return default
        else:
            raise ReportError(
                ".".join(map(str, walked)) + " is missing from the report"
            )
    return node


class Checks:
    """Collects named pass/fail results and prints them as one table."""

    def __init__(self) -> None:
        self.rows: list[tuple[str, bool, str]] = []

    def add(self, name: str, ok: bool, detail: str) -> bool:
        self.rows.append((name, bool(ok), detail))
        return bool(ok)

    def expect(self, name: str, ok: bool, detail: str) -> None:
        self.add(name, ok, detail)

    @property
    def failures(self) -> list[tuple[str, str]]:
        return [(name, detail) for name, ok, detail in self.rows if not ok]

    def print(self) -> None:
        for name, ok, detail in self.rows:
            print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")


def check_toolchain(reports: dict, checks: Checks) -> dict:
    pin = load_json(PIN)
    commit = field(pin, "klt_last_verified_commit")
    for stage in (
        "synthesize",
        "place_and_route",
        "sta",
        "sta_divider_inputs",
        "lvs",
        "drc",
        "erc",
    ):
        found = field(reports[stage], "provenance", "klt_git_commit")
        checks.expect(
            f"toolchain/{stage}",
            found == commit,
            f"klt {str(found)[:12]} {'==' if found == commit else '!='} pin {commit[:12]}",
        )
    return pin


def check_synthesize(rep: dict, checks: Checks) -> None:
    netlist = LAYOUT / f"{TOP}.synth.v"
    if not netlist.is_file():
        checks.expect(
            "synthesize/netlist", False, f"{netlist.relative_to(REPO_ROOT)} is missing"
        )
        return
    recorded = field(rep, "netlist_sha256")
    found = sha256_file(netlist)
    checks.expect(
        "synthesize/netlist", recorded == found, f"{TOP}.synth.v sha256 {found[:12]}"
    )
    checks.expect(
        "synthesize/status",
        field(rep, "status") == "ok",
        f"status {field(rep, 'status')}",
    )
    for key, label in (
        ("latches", "latches"),
        ("comb_loops", "combinational loops"),
        ("multi_driven", "multi-driven nets"),
    ):
        count = field(rep, "structural", key)
        checks.expect(f"synthesize/{label}", count == 0, f"{count} {label}")
    check_divider_registers("synthesize", netlist, checks)


#: Register cells of sky130_fd_sc_hd by name: every flop and latch of the
#: library begins with one of these.
_REGISTER_PREFIXES = (
    "sky130_fd_sc_hd__df",
    "sky130_fd_sc_hd__dl",
    "sky130_fd_sc_hd__edf",
    "sky130_fd_sc_hd__sdf",
)
_INSTANCE = re.compile(r"(sky130_fd_sc_hd__\w+)\s+(\\\S+|\S+)\s*\((.*?)\);", re.DOTALL)
#: Pins a cell drives its net from; every other pin is a load.
_DRIVER_PINS = ("Q", "Q_N", "X", "Y", "SUM", "COUT", "COUT_N", "GCLK")


def is_register(cell: str) -> bool:
    # dlygate*/dlymetal* are delay buffers, not latches.
    return cell.startswith(_REGISTER_PREFIXES) and not cell.startswith(
        "sky130_fd_sc_hd__dly"
    )


def serializer_instances(text: str) -> dict[str, tuple[str, dict[str, str]]]:
    """The four serializers' cells by full instance name: cell, pin -> net.

    layout/<top>.synth.v keeps the hierarchy (tmds_serializer instantiated as
    u_ser_0, u_ser_1, u_ser_2 and u_ser_clk) and the RTL wire names;
    layout/<top>.asbuilt.v is flat, with escaped hierarchical instance names
    and nets renamed. Both are therefore read by connectivity, not by name.
    """
    bodies = {
        module: body
        for module, _, body in re.findall(
            r"^module\s+(\w+)\s*\((.*?)\)\s*;(.*?)^endmodule",
            text,
            re.DOTALL | re.MULTILINE,
        )
    }
    cells = _INSTANCE.findall(bodies.get("tmds_serializer", text))
    lanes = re.findall(r"\btmds_serializer\s+(u_ser_\w+)\s*\(", text) or [""]

    def pins(connections: str) -> dict[str, str]:
        return dict(re.findall(r"\.(\w+)\(\s*([^)]+?)\s*\)", connections))

    return {
        (f"{lane}/{name}" if lane else name.lstrip("\\")): (cell, pins(connections))
        for lane in lanes
        for cell, name, connections in cells
    }


def _logic_cone(instances: dict, net: str | None) -> set[str]:
    """Nets that enter the combinational logic driving `net`, directly or
    through more logic; a register output or a port is where it stops."""
    drivers: dict[str, dict[str, str]] = {}
    for cell, pins in instances.values():
        if not is_register(cell) and any(pin in pins for pin in ("X", "Y")):
            for pin in ("X", "Y"):
                if pin in pins:
                    drivers.setdefault(pins[pin], pins)
    inputs: set[str] = set()
    seen: set[str] = set()
    stack = [net]
    while stack:
        current = stack.pop()
        if current in seen or current is None:
            continue
        seen.add(current)
        for pin, upstream in drivers.get(current, {}).items():
            if pin not in _DRIVER_PINS and not pin.startswith("V"):
                inputs.add(upstream)
                stack.append(upstream)
    return inputs


def serializer_wiring(text: str) -> tuple[set[str], dict[str, list[str]]]:
    """The output port names and the `assign` edges (source net -> driven nets)
    of the scope serializer_instances reads."""
    bodies = dict(
        re.findall(r"^module\s+(\w+)\b(.*?)^endmodule", text, re.DOTALL | re.MULTILINE)
    )
    body = bodies.get("tmds_serializer", text)
    outputs = set(
        re.findall(r"^\s*output\s+(?:\[[^\]]*\]\s*)?(\w+)\s*;", body, re.MULTILINE)
    )
    assigns: dict[str, list[str]] = {}
    for target, source in re.findall(
        r"^\s*assign\s+([^=;]+?)\s*=\s*([^;]+?)\s*;", body, re.MULTILINE
    ):
        for net in re.split(r"[{},\s]+", source):
            if net:
                assigns.setdefault(net, []).append(target)
    return outputs, assigns


def _fanout(instances: dict, assigns: dict, net: str) -> tuple[set[str], set[str]]:
    """Every net `net` reaches through `assign`s and combinational cells (clock
    buffers included), and every register pin it reaches, as instance/pin."""
    loads: dict[str, list[tuple[str, str]]] = {}
    for name, (_, pins) in instances.items():
        for pin, loaded in pins.items():
            if pin not in _DRIVER_PINS:
                loads.setdefault(loaded, []).append((name, pin))
    nets: set[str] = set()
    register_pins: set[str] = set()
    stack = [net]
    while stack:
        current = stack.pop()
        if current in nets:
            continue
        nets.add(current)
        stack.extend(assigns.get(current, []))
        for name, pin in loads.get(current, []):
            cell, pins = instances[name]
            if is_register(cell):
                register_pins.add(f"{name}/{pin}")
            else:
                stack.extend(pins[out] for out in _DRIVER_PINS if out in pins)
    return nets, register_pins


def _port_source(instances: dict, assigns: dict, port: str) -> str:
    """The net an output port is driven from, looking back through `assign`s and
    one-input cells (buffers and inverters)."""
    drivers: dict[str, str] = {}
    for source, targets in assigns.items():
        for target in targets:
            drivers[target] = source
    for cell, pins in instances.values():
        inputs = [
            net
            for pin, net in pins.items()
            if pin not in _DRIVER_PINS and not pin.startswith("V")
        ]
        if not is_register(cell) and len(inputs) == 1:
            for out in _DRIVER_PINS:
                if out in pins:
                    drivers[pins[out]] = inputs[0]
    seen: set[str] = set()
    while port in drivers and port not in seen:
        seen.add(port)
        port = drivers[port]
    return port


def divider_structure(
    instances: dict, lane: str, wiring: tuple[set[str], dict[str, list[str]]]
) -> tuple[list[str], str]:
    """What is wrong with one lane's divide-by-two, and what was read."""
    root = instances.get(f"u_ser_{lane}/{CLOCK_ROOT}")
    feedback = instances.get(f"u_ser_{lane}/{FEEDBACK}")
    if not root or not feedback:
        return [
            f"u_ser_{lane}: {CLOCK_ROOT} (the clk_half register) and {FEEDBACK} (the "
            "feedback register) are not both in the netlist"
        ], ""
    (root_cell, root_pins), (feedback_cell, feedback_pins) = root, feedback
    root_q, feedback_q = root_pins.get("Q"), feedback_pins.get("Q")
    loads = sorted(
        f"{name.split('/')[-1]}.{pin}"
        for name, (_, pins) in instances.items()
        if name.startswith(f"u_ser_{lane}/")
        for pin, net in pins.items()
        if net == feedback_q and pin not in _DRIVER_PINS
    )
    detail = (
        f"u_ser_{lane}: {CLOCK_ROOT} ({root_cell.removeprefix('sky130_fd_sc_hd__')}) is "
        f"clk_half and {FEEDBACK} ({feedback_cell.removeprefix('sky130_fd_sc_hd__')}) "
        f"closes the loop; both on {root_pins.get('CLK')}; "
        f"{FEEDBACK}/Q loads {', '.join(loads) or 'nothing'}"
    )
    problems = []
    if not is_register(root_cell) or not is_register(feedback_cell):
        problems.append(f"u_ser_{lane}: {CLOCK_ROOT} or {FEEDBACK} is not a register")
    if not root_q or root_q == feedback_q:
        problems.append(f"u_ser_{lane}: the two divider registers share a Q net")
    # The routed netlist names each clock-tree leaf net by its buffer, so the
    # two registers are compared by the clock the leaf net descends from.
    def clock_key(net: str | None) -> str:
        return (net or "").split("__leaf_")[-1]

    if (
        not root_pins.get("CLK")
        or clock_key(root_pins["CLK"]) != clock_key(feedback_pins.get("CLK"))
    ):
        problems.append(f"u_ser_{lane}: {CLOCK_ROOT} and {FEEDBACK} are not on one clock")
    for name, pins in ((CLOCK_ROOT, root_pins), (FEEDBACK, feedback_pins)):
        cone = _logic_cone(instances, pins.get("D"))
        if feedback_q not in cone:
            problems.append(f"u_ser_{lane}/{name}/D is not reached from {FEEDBACK}/Q")
        if root_q in cone:
            problems.append(
                f"u_ser_{lane}/{name}/D is reached from {CLOCK_ROOT}/Q: the clk_half "
                "root is back inside the toggle loop"
            )
    outputs, assigns = wiring
    # A flat netlist has one clk_half port per lane; a hierarchical one has the
    # serializer's own, and repeats its net names in every lane.
    port = f"clk_half_{lane}"
    scope = instances
    if port not in outputs:
        port = "clk_half"
        scope = {k: v for k, v in instances.items() if k.startswith(f"u_ser_{lane}/")}
    nets, register_pins = _fanout(scope, assigns, feedback_q)
    allowed = {f"u_ser_{lane}/{name}/D" for name in (CLOCK_ROOT, FEEDBACK)}
    if register_pins - allowed:
        problems.append(
            f"u_ser_{lane}: {FEEDBACK}/Q drives a register pin outside the divider's "
            f"D inputs ({', '.join(sorted(register_pins - allowed))})"
        )
    reached = sorted({net.split("[")[0] for net in nets} & outputs)
    if reached:
        problems.append(
            f"u_ser_{lane}: {FEEDBACK}/Q reaches an output port ({', '.join(reached)})"
        )
    if port not in outputs or _port_source(scope, assigns, port) != root_q:
        problems.append(f"u_ser_{lane}: output {port} is not driven from {CLOCK_ROOT}/Q")
    return problems, detail


def check_divider_registers(tag: str, netlist: Path, checks: Checks) -> None:
    """Both registers of every divider are in the netlist, and clk_half's
    register is outside the toggle loop (spec/decision-records/0002)."""
    name = f"{tag}/divider_registers"
    if not netlist.is_file():
        checks.expect(name, False, f"{netlist.relative_to(REPO_ROOT)} is missing")
        return
    text = netlist.read_text(encoding="utf-8")
    instances = serializer_instances(text)
    wiring = serializer_wiring(text)
    results = [divider_structure(instances, lane, wiring) for lane in LANES]
    problems = [problem for found, _ in results for problem in found]
    details = [detail for _, detail in results]
    checks.expect(name, not problems, "; ".join(details) if not problems else "; ".join(problems))


def check_place_and_route(rep: dict, request: dict, checks: Checks) -> None:
    checks.expect(
        "par/status",
        field(rep, "status") == "ok" and field(rep, "stage_reached") == "route",
        f"status {field(rep, 'status')}, stage_reached {field(rep, 'stage_reached')}",
    )
    power = field(rep, "power")
    checks.expect("par/pdn", power["pdn"] is True, f"power.pdn {power['pdn']}")
    checks.expect(
        "par/global_connect",
        power["global_connect"] is True,
        f"global_connect {power['global_connect']}",
    )
    master = power.get("tapcell_master")
    checks.expect(
        "par/tapcell_master",
        isinstance(master, str) and master,
        f"tapcell_master {master}",
    )
    checks.expect(
        "par/tapcell_distance",
        power.get("tapcell_distance_um") is not None,
        f"tapcell_distance_um {power.get('tapcell_distance_um')}",
    )
    placed = field(power, "placed")
    checks.expect(
        "par/power_placed",
        placed["status"] == "complete" and placed["missing"] == [],
        f"placed {placed['status']}, {placed['tapcells']} tapcells, {placed['fillers']} fillers",
    )
    straps = [strap["layer"] for strap in field(request, "power", "straps")]
    want_nets = {
        field(request, "power", "power_net"),
        field(request, "power", "ground_net"),
    }
    special = {net["name"]: net for net in placed["special_nets"]}
    ok = want_nets <= set(special) and all(
        set(straps) <= set(special[net]["stripe_layers"]) and special[net]["vias"] > 0
        for net in want_nets
    )
    checks.expect(
        "par/special_nets",
        ok,
        f"{sorted(want_nets)} strapped on {straps}: "
        + ", ".join(
            f"{name} {len(special.get(name, {}).get('stripe_layers', []))} layers"
            for name in sorted(want_nets)
        ),
    )
    for key, label in (
        ("route_drc_violation_count", "route_drc"),
        ("antenna_violation_count", "antenna"),
    ):
        count = field(rep, key)
        checks.expect(f"par/{label}", count == 0, f"{key} {count}")
    swept = {corner["name"] for corner in field(rep, "corners")}
    checks.expect(
        "par/sweep_corners",
        set(CORNERS) <= swept,
        f"swept {len(swept)} corners",
    )
    spef = field(rep, "spef_sta", default=None)
    checks.expect(
        "par/spef_annotation",
        bool(spef) and spef.get("annotation_complete") is True,
        "post-route SPEF annotated every design net"
        if spef and spef.get("annotation_complete")
        else f"post-route SPEF annotation {spef and spef.get('annotation_warning')}",
    )
    generated = field(rep, "generated_clocks", default=None)
    # The P&R response reports the period to four decimals (2.6936).
    ok = bool(generated) and sorted(row.get("pin") for row in generated) == [
        f"u_ser_{lane}/{CLOCK_ROOT}/Q" for lane in LANES
    ] and all(
        row.get("edges") == [3, 5, 7]
        and abs(row.get("period_ns", 0.0) - HALF_RATE_PERIOD_NS) < 1e-4
        and row.get("clocked_registers") == 14
        for row in generated
    )
    checks.expect(
        "par/generated_clocks",
        ok,
        "; ".join(
            f"{row.get('pin')} {row.get('period_ns', float('nan')):.6f} ns "
            f"x{row.get('clocked_registers')}"
            for row in generated or []
        )
        or "none reported: a klt build without klayout-tools#10034 leaves the field null",
    )
    cts = [stage for stage in field(rep, "stages") if stage.get("name") == "cts"]
    feedback = cts[0].get("feedback_paths") if cts else None
    # klt lists, per generated clock, the loads on the clock's root net that
    # start a timed path back into the root register's own pins
    # (klayout-tools#10098). Each clk_half root only repeats the toggle flop's
    # value here, so the list of the routed design is empty: a row would mean
    # the tree again carries a load inside a divide-by-two loop.
    checks.expect(
        "par/clock_roots_off_the_loops",
        feedback == [],
        "no generated clock root has a load on a path back into its own register"
        if feedback == []
        else "; ".join(
            f"{row.get('clock')}: {row.get('from_pin')} -> {row.get('to_pin')}, kept "
            f"{row.get('off_tree_pins')} off the tree, in-flow setup "
            f"{row.get('setup_slack_after_repair_ns')} after repair"
            for row in feedback or []
        )
        or "not reported: a klt build without klayout-tools#10098 has no such field",
    )
    coverage = field(rep, "timing_coverage", default=None) or {}
    unclocked = coverage.get("unclocked_registers")
    excludes = coverage.get("corner_sweep_excludes_unclocked_registers")
    checks.expect(
        "par/timing_coverage",
        unclocked == 0 and excludes is False,
        f"{unclocked} registers no declared clock reaches, "
        f"sweep excludes them: {excludes}",
    )


def timing_classes(corner: dict) -> dict[str, dict[str, list[tuple[str, str, float]]]]:
    """violations[side][class] -> [(startpoint, endpoint, slack)] for one corner."""
    violations: dict[str, dict[str, list[tuple[str, str, float]]]] = {}
    for side in ("setup", "hold"):
        by_class: dict[str, list[tuple[str, str, float]]] = {}
        for entry in field(corner, "violating_endpoints", side):
            kind = classify(entry["startpoint"], entry["endpoint"], side)
            by_class.setdefault(kind, []).append(
                (entry["startpoint"], entry["endpoint"], float(entry["slack_ns"]))
            )
        violations[side] = by_class
    return violations


# The routed netlist loads each character bit into the same lane and bit of sh.
HANDOFF_ENDPOINTS = {
    f"u_enc_{lane}/_47{bit}_": f"u_ser_{lane}/{SHIFT[bit]}/D"
    for lane in ("0", "1", "2")
    for bit in range(10)
}
#: instance -> [(endpoint, startpoint)]: the paths whose worst member is the
#: verdict on that register. Into the clock register only D is timed; the
#: feedback register also has RESET_B, whose recovery check `rst` drives.
DIVIDER_ENDPOINTS = {
    f"u_ser_{lane}/{CLOCK_ROOT}": [
        (f"u_ser_{lane}/{CLOCK_ROOT}/D", f"u_ser_{lane}/{FEEDBACK}/Q"),
        (f"u_ser_{lane}/{CLOCK_ROOT}/D", "rst"),
    ]
    for lane in LANES
} | {
    f"u_ser_{lane}/{FEEDBACK}": [
        (f"u_ser_{lane}/{FEEDBACK}/D", f"u_ser_{lane}/{FEEDBACK}/Q"),
        (f"u_ser_{lane}/{FEEDBACK}/D", "rst"),
        (f"u_ser_{lane}/{FEEDBACK}/RESET_B", "rst"),
    ]
    for lane in LANES
}


def worst_instance_paths(
    corner: dict, direction: str, endpoints: dict, checks: Checks, row: str
) -> tuple[dict, dict] | None:
    """Read setup and hold minima only when every expected path was measured."""
    paths = {"setup": [], "hold": []}
    errors = []
    for instance, endpoint in endpoints.items():
        # out of a register: the worst path from its Q to one given endpoint;
        # into one: the worst of a list of (endpoint, startpoint) pairs
        wanted = (
            [(endpoint, f"{instance}/Q")] if direction == "out_of" else list(endpoint)
        )
        for side, records in paths.items():
            record = field(corner, "instance_paths", instance, direction, side, default=None)
            slack = record.get("slack_ns") if isinstance(record, dict) else None
            # klt names a reset pin's checks recovery and removal; they are
            # the setup and hold of that pin.
            types = {
                "setup": ("setup", "recovery"),
                "hold": ("hold", "removal"),
            }[side]
            if (
                not isinstance(record, dict)
                or record.get("status") != "ok"
                or record.get("check_type") not in types
                or (record.get("endpoint"), record.get("startpoint")) not in wanted
                or type(slack) not in (int, float)
                or not math.isfinite(slack)
            ):
                shown = " or ".join(f"{start} -> {end}" for end, start in wanted)
                got = (
                    f"{record.get('startpoint')} -> {record.get('endpoint')} "
                    f"(status={record.get('status')}, check_type={record.get('check_type')}, "
                    f"slack_ns={slack!r})"
                    if isinstance(record, dict)
                    else "missing record"
                )
                errors.append(f"{instance} {side}: expected {shown}, got {got}")
            else:
                records.append(record)
    if errors:
        checks.expect(row, False, "; ".join(errors))
        return None
    worst_setup = min(paths["setup"], key=lambda path: path["slack_ns"])
    worst_hold = min(paths["hold"], key=lambda path: path["slack_ns"])
    return worst_setup, worst_hold


def electrical_detail(name: str, finding: dict) -> str:
    detail = f"{name} {finding['violation_count']}"
    if finding["violation_count"] and finding.get("worst_pin"):
        if name in ("max_transition", "max_capacitance"):
            measurement = f"excess {finding['worst_excess']:+.3f} {finding['unit']}"
        else:
            measurement = f"slack {finding['worst_slack_ns']:+.3f} ns"
        detail += f" (worst {finding['worst_pin']} {measurement})"
    return detail


def electrical_exemption(electrical: dict) -> str:
    """What the electrical row's PASS does not say when pulse width is violated."""
    if not field(electrical, "min_pulse_width", "violation_count", default=None):
        return ""
    # The report names only the worst pin, and D6 covers the divider clock pins.
    worst = field(electrical, "min_pulse_width", "worst_pin", default=None)
    if worst not in {
        f"u_ser_{lane}/{name}/CLK" for lane in LANES for name in (CLOCK_ROOT, FEEDBACK)
    }:
        return (
            "; NOT MET: min_pulse_width, which this row and the timing gate do not "
            "enforce (#27); the worst pin is not a divider clock pin and the other "
            "violating pins are not reported, so whether spec row D6 is met is not "
            "established; PASS here means coverage was checked"
        )
    return (
        "; NOT MET: spec row D6 requires min_pulse_width, which this row and the "
        "timing gate do not enforce (#27); PASS here means coverage was checked"
    )


def check_sta(rep: dict, checks: Checks) -> None:
    for name in ("clock_uncertainty", "timing_derate", "clock_transition"):
        setting = field(rep, name, default=None)
        checks.expect(
            f"sta/{name}",
            type(field(setting, "applied", default=None)) is bool,
            json.dumps(setting, sort_keys=True),
        )
    checks.expect(
        "sta/sdc_of_record",
        field(rep, "sdc_drift", "status") == "match"
        and field(rep, "sdc_drift", "mismatches") == [],
        "request and flow/tmds_tx_digital.sdc agree",
    )
    # "match" only covers what the reader parsed. On the pinned klt every
    # clock and I/O line is compared, bus bits included; only the
    # generated-clock and propagated-clock commands are outside the checked
    # subset, and an I/O line left unchecked is a reader failure, not agreement.
    unchecked = field(rep, "sdc_drift", "unchecked")
    unchecked_io = [
        u for u in unchecked if u["command"] in ("set_input_delay", "set_output_delay")
    ]
    other = sorted({u["command"] for u in unchecked if u not in unchecked_io})
    checks.expect(
        "sta/sdc_compared",
        not unchecked_io and set(other) <= {"create_generated_clock", "set_propagated_clock"},
        f"{len(unchecked_io)} I/O lines unchecked, "
        f"{other} outside the checked subset, everything else compared",
    )
    checks.expect(
        "sta/clock_mode",
        field(rep, "clock_mode") == "propagated",
        f"clock_mode {field(rep, 'clock_mode')}",
    )
    corners = field(rep, "corners")
    checks.expect(
        "sta/corners",
        tuple(corner["corner"] for corner in corners) == CORNERS,
        f"{len(corners)} corners: {', '.join(corner['corner'] for corner in corners)}",
    )
    for corner in corners:
        name = corner["corner"]
        tag = f"sta/{name}"
        checks.expect(
            f"{tag}/constrained",
            corner["timing_status"] == "constrained",
            f"timing_status {corner['timing_status']}",
        )
        completeness = field(corner, "constraint_completeness")
        unclocked = completeness["unclocked_registers"]["count"]
        unconstrained = completeness["unconstrained_endpoints"]["count"]
        checks.expect(
            f"{tag}/no_unclocked_registers",
            unclocked == 0,
            f"{unclocked} unclocked registers",
        )
        checks.expect(
            f"{tag}/no_unconstrained_endpoints",
            unconstrained == 0,
            f"{unconstrained} unconstrained endpoints"
            + (
                f" {completeness['unconstrained_endpoints']['sample']}"
                if unconstrained
                else ""
            ),
        )
        generated = field(corner, "generated_clocks")
        ok = len(generated) == 4 and all(
            entry["edges"] == [3, 5, 7]
            and abs(entry["period_ns"] - HALF_RATE_PERIOD_NS) < 1e-6
            and entry["clocked_registers"] == 14
            for entry in generated
        )
        checks.expect(
            f"{tag}/generated_clocks",
            ok,
            f"{len(generated)} half-rate clocks, "
            + ", ".join(
                f"{entry['period_ns']:.6f} ns x{entry['clocked_registers']}"
                for entry in generated
            ),
        )
        # The library's electrical limits, reported and not gated: the issue's
        # criteria gate setup and hold slack. A count here is a finding for
        # the record (flow/README.md), so it is printed at every run.
        electrical = field(corner, "electrical_checks")
        checks.expect(
            f"{tag}/electrical",
            all(
                field(electrical, name, "coverage", default=None) == "checked"
                for name in ("max_transition", "max_capacitance", "min_pulse_width", "min_period")
            ),
            "; ".join(
                electrical_detail(name, electrical[name])
                for name in ("max_transition", "max_capacitance", "min_pulse_width", "min_period")
            )
            + " against the library limits"
            + electrical_exemption(electrical),
        )
        # The request carries no timing exception, so every check klt reports
        # is at its default relationship. (The previous record selected these
        # paths with two multicycle entries instead; klt measured those before
        # read_spef, klayout-tools#10097, and their hold multiplier relaxed
        # the very checks they were meant to report.)
        endpoints = field(corner, "violating_endpoints", default=None)
        status = field(endpoints, "status", default=None)
        setup_truncated = field(endpoints, "setup_truncated", default=None)
        hold_truncated = field(endpoints, "hold_truncated", default=None)
        setup_endpoints = field(endpoints, "setup", default=None)
        hold_endpoints = field(endpoints, "hold", default=None)
        setup_rows = len(setup_endpoints) if isinstance(setup_endpoints, list) else None
        hold_rows = len(hold_endpoints) if isinstance(hold_endpoints, list) else None
        setup_count = field(corner, "setup_violation_count", default=None)
        hold_count = field(corner, "hold_violation_count", default=None)
        if not checks.add(
            f"{tag}/violating_endpoints_complete",
            status == "ok"
            and setup_truncated is False
            and hold_truncated is False
            and type(setup_count) is int
            and setup_rows == setup_count
            and type(hold_count) is int
            and hold_rows == hold_count,
            f"status={status!r}, setup_truncated={setup_truncated!r}, "
            f"hold_truncated={hold_truncated!r}, "
            f"setup rows {setup_rows}/{setup_count}, hold rows {hold_rows}/{hold_count}",
        ):
            continue
        violations = timing_classes(corner)
        gated = [
            (side, kind, entry)
            for side in ("setup", "hold")
            for kind, entries in violations[side].items()
            if kind in GATED_CLASSES
            for entry in entries
        ]
        documented = [
            (side, kind, entry)
            for side in ("setup", "hold")
            for kind, entries in violations[side].items()
            if kind in DOCUMENTED_CLASSES
            for entry in entries
        ]
        reported = [
            (side, kind, entry)
            for side in ("setup", "hold")
            for kind, entries in violations[side].items()
            if kind in REPORTED_CLASSES
            for entry in entries
        ]
        handoff = worst_instance_paths(
            corner, "out_of", HANDOFF_ENDPOINTS, checks, f"{tag}/handoff_measured"
        )
        dividers = worst_instance_paths(
            corner, "into", DIVIDER_ENDPOINTS, checks, f"{tag}/divider_toggle"
        )
        handoff_bad = [
            *violations["setup"].get("pixel_to_half_rate", []),
            *violations["hold"].get("pixel_to_half_rate", []),
        ]
        loops_bad = [
            *violations["setup"].get("divider_toggle", []),
            *violations["hold"].get("divider_toggle", []),
        ]
        if handoff is not None:
            handoff_setup, handoff_hold = handoff
            checks.expect(
                f"{tag}/handoff_measured",
                True,
                f"worst path out of the 30 character bit registers after parasitics: "
                f"setup {handoff_setup['slack_ns']:+.3f} ns "
                f"({handoff_setup['startpoint']} -> {handoff_setup['endpoint']}), "
                f"hold {handoff_hold['slack_ns']:+.3f} ns "
                f"({handoff_hold['startpoint']} -> {handoff_hold['endpoint']}); "
                f"{len(handoff_bad)} handoff endpoints in the violating list",
            )
        if dividers is not None:
            divider_setup, divider_hold = dividers
            checks.expect(
                f"{tag}/divider_toggle",
                True,
                f"worst path into a divider's D after parasitics: "
                f"setup {divider_setup['slack_ns']:+.3f} ns "
                f"({divider_setup['startpoint']} -> {divider_setup['endpoint']}), "
                f"hold {divider_hold['slack_ns']:+.3f} ns; {len(loops_bad)} loops violating",
            )
        if handoff is None or dividers is None:
            continue
        summary = (
            f"{len(gated)} required-class violations (of {setup_count} setup and "
            f"{hold_count} hold in the envelope); handoff setup "
            f"{handoff_setup['slack_ns']:+.3f} ns, hold {handoff_hold['slack_ns']:+.3f} ns; "
            f"divider input setup {divider_setup['slack_ns']:+.3f} ns, "
            f"hold {divider_hold['slack_ns']:+.3f} ns"
        )
        checks.add(
            f"{tag}/timing",
            not gated
            and handoff_setup["slack_ns"] >= 0
            and handoff_hold["slack_ns"] >= 0
            and divider_setup["slack_ns"] >= 0
            and divider_hold["slack_ns"] >= 0,
            summary,
        )
        for side, kind, (start, end, slack) in sorted(
            gated, key=lambda item: item[2][2]
        ):
            print(
                f"         required  {side:<5} {kind:<20} {slack:+.3f} ns  {start} -> {end}"
            )
        for side, kind, (start, end, slack) in sorted(
            documented, key=lambda item: item[2][2]
        ):
            print(
                f"         dont-care {side:<5} {kind:<20} {slack:+.3f} ns  {start} -> {end}"
            )
        for side, kind, (start, end, slack) in sorted(
            reported, key=lambda item: item[2][2]
        )[:4]:
            print(
                f"         budgeted  {side:<5} {kind:<20} {slack:+.3f} ns  {start} -> {end}"
            )


def removal(entry: dict) -> float:
    """The removal slack of one probed reset pin; NaN when it was not measured."""
    slack = field(entry, "hold_slack_ns", "without", default=None)
    return float("nan") if slack is None else slack


def divider_input_rows(rep: dict) -> list[tuple]:
    """(corner, selector key, startpoint, endpoint, setup slack, removal) of
    every probed path.

    The slacks are the `without` ones: klt measures them after read_spef in a
    session where that entry's exception was never applied, so they are the
    path at its default single-cycle relationship. The last element is the
    removal check of a reset pin and None for every other path.
    """
    return [
        (
            corner["corner"],
            key,
            entry[key],
            entry.get("to"),
            field(entry, "setup_slack_ns", "without", default=None),
            removal(entry)
            if entry.get("to", "").endswith("/RESET_B")
            else None,
        )
        for corner in field(rep, "corners")
        for entry in field(corner, "multicycle_paths")
        for key in ("from", "from_port")
        if entry.get(key) is not None
    ]


def check_divider_inputs(rep: dict, checks: Checks) -> None:
    """Setup of both paths into each divider, neither hidden behind the other."""
    # The path selections are the one thing this request adds to the SDC of
    # record, so they are the only difference sdc_check may find: a clock or
    # I/O line that drifts is a probe of another design.
    drift = field(rep, "sdc_drift")
    drifted = sorted(
        (
            row.get("command"),
            row.get("bound"),
            row.get("from") or row.get("from_port"),
            row.get("to"),
            row.get("request_value"),
            row.get("sdc_value"),
        )
        for row in field(drift, "mismatches")
    )
    selections = sorted(
        ("set_multicycle_path", bound, start, endpoint, 1, None)
        for _, start, endpoint in DIVIDER_INPUT_PATHS
        for bound in ("setup", "hold")
    )
    unchecked = {row["command"] for row in field(drift, "unchecked")}
    checks.expect(
        "divider_inputs/sdc_of_record",
        drifted == selections
        and unchecked <= {"create_generated_clock", "set_propagated_clock"}
        and field(rep, "clock_mode") == "propagated",
        f"{len(drifted)} differences from flow/tmds_tx_digital.sdc, "
        + ("all of them the path selections" if drifted == selections else "not the selections")
        + f"; clock_mode {field(rep, 'clock_mode')}",
    )
    rows = divider_input_rows(rep)
    wanted = [
        (corner, *path) for corner in DIVIDER_INPUT_CORNERS for path in DIVIDER_INPUT_PATHS
    ]
    measured = [
        row
        for row in rows
        if type(row[4]) in (int, float)
        and math.isfinite(row[4])
        and (row[5] is None or type(row[5]) in (int, float))
        and (row[5] is None or math.isfinite(row[5]))
    ]
    if not checks.add(
        "divider_inputs/measured",
        [row[:4] for row in measured] == wanted and len(rows) == len(wanted),
        f"{len(measured)} of {len(wanted)} setup slacks into the dividers measured "
        "after parasitics",
    ):
        return
    for name in DIVIDER_INPUT_CORNERS:
        here = [row for row in rows if row[0] == name]
        checks.add(
            f"divider_inputs/{name}/timing",
            all(row[4] >= 0 and (row[5] is None or row[5] >= 0) for row in here),
            "; ".join(
                f"{start} -> {end} {slack:+.3f} ns"
                + (f", removal {removal:+.3f} ns" if removal is not None else "")
                for _, _, start, end, slack, removal in here
            ),
        )


def check_lvs(rep: dict, checks: Checks) -> None:
    status = field(rep, "status")
    checks.expect("lvs/status", status == "match", f"status {status}")
    power = field(rep, "power_connectivity")
    checks.expect(
        "lvs/power_connectivity",
        power["status"] == "match" and power.get("finding_count", 0) == 0,
        f"power_connectivity.status {power['status']}, {power.get('finding_count', 0)} findings",
    )
    expected = power.get("expected_nets")
    checks.expect(
        "lvs/expected_nets",
        expected == {"VGND": "VSS", "VPWR": "VDD"},
        f"expected_nets {expected}",
    )
    checks.expect(
        "lvs/nothing_unchecked",
        power.get("unchecked_expected_pins") == []
        and power.get("unmatched_domains", []) == [],
        f"unchecked_expected_pins {power.get('unchecked_expected_pins')}",
    )
    checks.expect(
        "lvs/gate_level_reference",
        field(rep, "reference_conversion", "form") == "gate-level-verilog"
        and field(rep, "reference")
        == {"path": f"layout/{TOP}.asbuilt.v", "scope": "repo"}
        and field(rep, "layout") == {"path": f"layout/{TOP}.gds", "scope": "repo"},
        f"{field(rep, 'reference_conversion', 'form')} reference {field(rep, 'reference', 'path')} "
        f"vs layout {field(rep, 'layout', 'path')}",
    )
    errors = field(rep, "error_count")
    checks.expect("lvs/errors", errors == 0, f"error_count {errors}")
    real = [
        entry for entry in field(rep, "mismatches") if entry.get("severity") == "error"
    ]
    checks.expect("lvs/mismatches", not real, f"{len(real)} error-severity mismatches")
    check_divider_registers(
        "lvs", REPO_ROOT / field(rep, "reference", "path"), checks
    )


def check_drc(rep: dict, checks: Checks) -> None:
    status = field(rep, "status")
    count = field(rep, "violation_count")
    checks.expect(
        "drc/status",
        status == "clean" and count == 0,
        f"status {status}, {count} violations",
    )
    checks.expect(
        "drc/deck",
        field(rep, "deck") == "sky130",
        f"deck {field(rep, 'deck')} (curated engine)",
    )


def check_erc(rep: dict, spec: dict, request: dict, checks: Checks) -> None:
    checks.expect(
        "erc/erc_status",
        rep["erc_status"] == "clean" and rep["erc_finding_count"] == 0,
        f"erc_status {rep['erc_status']}, {rep['erc_finding_count']} findings (antenna status {rep['status']})",
    )
    nets = {net["name"]: net for net in field(rep, "nets")}
    straps = [strap["layer"] for strap in field(request, "power", "straps")]
    stack = [entry["name"] for entry in field(spec, "stackup")]
    declared = {
        net["name"]: net for net in field(spec, "nets") if net.get("kind") == "supply"
    }
    for name in (
        field(request, "power", "power_net"),
        field(request, "power", "ground_net"),
    ):
        island = nets.get(name, {})
        checks.expect(
            f"erc/island_{name}",
            island.get("matched_islands") == 1 and island.get("expected_islands") == 1,
            f"{island.get('matched_islands')} matched / {island.get('expected_islands')} expected islands",
        )
        checks.expect(
            f"erc/declared_{name}", name in declared, "kind supply in the spec"
        )
    checks.expect(
        "erc/strap_layers",
        set(straps) <= set(stack),
        f"stackup {stack} covers straps {straps}",
    )
    coverage = field(rep, "erc_coverage")
    checked = coverage["checked"]
    tie_rules = [entry for entry in checked if entry.startswith("erc.missing_tie")]
    missing_tie_findings = [
        entry
        for entry in field(rep, "erc_findings")
        if entry.get("rule") == "erc.missing_tie"
    ]
    checks.expect(
        "erc/missing_tie",
        coverage["missing_tie_checked"] is True
        and tie_rules
        and not missing_tie_findings,
        f"checked {tie_rules}, {len(missing_tie_findings)} findings",
    )
    for net in declared:
        checks.expect(
            f"erc/checked_{net}",
            f'erc.net_connectivity:["{net}"]' in checked,
            "net connectivity checked",
        )
    skipped = coverage["skipped"] + coverage["inapplicable"]
    checks.expect(
        "erc/nothing_skipped", skipped == [], f"{len(skipped)} skipped or inapplicable"
    )


def check_hashes(reports: dict, checks: Checks) -> None:
    """The committed artifacts still hash to what the reports recorded."""
    gds = LAYOUT / f"{TOP}.gds"
    pairs = [
        (
            "hash/gds_drc",
            gds,
            field(reports["drc"], "provenance", "input", "content_hash", default=None),
        ),
        (
            "hash/gds_erc",
            gds,
            field(reports["erc"], "provenance", "input", "content_hash", default=None),
        ),
        (
            "hash/gds_lvs",
            gds,
            _raw(field(reports["lvs"], "environment", "layout_sha256", default=None)),
        ),
        (
            "hash/verilog_lvs",
            LAYOUT / f"{TOP}.asbuilt.v",
            _raw(
                field(reports["lvs"], "environment", "reference_sha256", default=None)
            ),
        ),
        (
            "hash/def_sta",
            LAYOUT / f"{TOP}.def",
            field(reports["sta"], "provenance", "input", "content_hash", default=None),
        ),
        (
            "hash/spef_sta",
            LAYOUT / f"{TOP}.spef",
            field(reports["sta"], "spef_content_hash", default=None),
        ),
        (
            "hash/sdc_sta",
            REPO_ROOT / "flow" / "tmds_tx_digital.sdc",
            field(reports["sta"], "sdc_drift", "path", "content_hash", default=None),
        ),
        (
            "hash/def_divider_inputs",
            LAYOUT / f"{TOP}.def",
            field(
                reports["sta_divider_inputs"],
                "provenance",
                "input",
                "content_hash",
                default=None,
            ),
        ),
        (
            "hash/spef_divider_inputs",
            LAYOUT / f"{TOP}.spef",
            field(reports["sta_divider_inputs"], "spef_content_hash", default=None),
        ),
        (
            "hash/spec_erc",
            REPORTS / "erc-supply-spec.json",
            field(reports["erc"], "provenance", "spec", "content_hash", default=None),
        ),
    ]
    for name, path, recorded in pairs:
        if recorded is None or not path.is_file():
            checks.expect(
                name,
                False,
                f"{path.relative_to(REPO_ROOT)} or its recorded hash is missing",
            )
            continue
        found = sha256_file(path)
        checks.expect(name, _raw(recorded) == found, f"{path.name} sha256 {found[:12]}")


def _raw(recorded) -> str | None:
    if recorded is None:
        return None
    return recorded.split(":", 1)[1] if recorded.startswith("sha256:") else recorded


#: Envelopes klt wrote with -o <path>.gz (deterministic gzip): the two whose
#: plain form is megabytes of per-net or per-gate tables.
GZIPPED = {"lvs": "lvs.json.gz", "erc": "erc.json.gz"}


def load_envelope(path: Path):
    """Parse a committed report, transparently un-gzipping a .gz envelope."""
    if path.suffix == ".gz":
        import gzip

        try:
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                return json.load(handle)
        except (OSError, EOFError, ValueError) as exc:
            raise ReportError(
                f"{path.relative_to(REPO_ROOT)} cannot be read: {exc}"
            ) from exc
    return load_json(path)


def load_reports() -> dict:
    reports = {}
    for stage, filename in REPORT_FILES.items():
        reports[stage] = load_json(REPORTS / filename)
    for stage, filename in GZIPPED.items():
        path = REPORTS / filename
        if not path.is_file():
            raise ReportError(f"flow/reports/{filename} is missing")
        reports[stage] = load_envelope(path)
    return reports


def run(enforce_timing: bool) -> int:
    try:
        reports = load_reports()
        request_par = load_json(REPO_ROOT / "flow" / "request-par.json")
    except ReportError as exc:
        print(f"cannot check the flow evidence: {exc}", file=sys.stderr)
        return 2
    checks = Checks()
    try:
        check_toolchain(reports, checks)
        check_synthesize(reports["synthesize"], checks)
        check_place_and_route(reports["place_and_route"], request_par, checks)
        check_sta(reports["sta"], checks)
        check_divider_inputs(reports["sta_divider_inputs"], checks)
        check_lvs(reports["lvs"], checks)
        check_drc(reports["drc"], checks)
        check_erc(reports["erc"], reports["erc_spec"], request_par, checks)
        check_hashes(reports, checks)
    except ReportError as exc:
        checks.print()
        print(f"cannot check the flow evidence: {exc}", file=sys.stderr)
        return 2
    checks.print()
    timing_rows = [
        (name.removeprefix("sta/").removesuffix("/timing"), ok)
        for name, ok, _ in checks.rows
        if name.startswith("sta/") and name.endswith("/timing")
    ]
    divider_rows = [
        (name.removeprefix("divider_inputs/").removesuffix("/timing"), ok)
        for name, ok, _ in checks.rows
        if name.startswith("divider_inputs/") and name.endswith("/timing")
    ]
    timing_failures = [name for name, ok in timing_rows if not ok] + [
        f"{name} (divider inputs)" for name, ok in divider_rows if not ok
    ]
    if tuple(name for name, _ in timing_rows) != CORNERS:
        print("timing verdict: unavailable because the corner evidence is incomplete")
    elif tuple(name for name, _ in divider_rows) != DIVIDER_INPUT_CORNERS:
        print("timing verdict: unavailable because the divider inputs were not measured")
    elif timing_failures:
        print(
            "timing verdict: FAILS the required classes at "
            + ", ".join(timing_failures)
            + (
                " (enforced)"
                if enforce_timing
                else " (reported; --timing-gate enforces it)"
            )
        )
    else:
        print(
            "timing verdict: every required class is nonnegative at all six corners, "
            "and so are both paths into every divider at the two slow corners"
        )
    # Outside --timing-gate the per-corner timing rows are a verdict on the
    # design, not on the evidence, so they are printed but do not fail this run.
    failed = [
        row
        for row in checks.failures
        if enforce_timing or not row[0].endswith("/timing")
    ]
    if failed:
        print(
            f"{len(failed)} check(s) failed: " + ", ".join(name for name, _ in failed)
        )
        return 1
    print("all checks passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--timing-gate",
        action="store_true",
        help="also fail when a required timing class has negative slack",
    )
    args = parser.parse_args(argv)
    return run(args.timing_gate)


if __name__ == "__main__":
    sys.exit(main())
