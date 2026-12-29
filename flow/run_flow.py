#!/usr/bin/env python3
"""Drive the digital physical flow of issue #5 and write its evidence under flow/reports/.

Stages, in order, every one a committed request document under flow/ and every
one through `klt` -- never a raw `openroad`/`klayout` subprocess:

    klt synthesize  ->  klt place-and-route  ->  klt sta  ->  klt sta (divider inputs)
                                            ->  klt lvs  ->  klt drc  ->  klt erc

This script substitutes nothing into the requests and invents no parameter:
it runs each document as committed, writes the JSON envelope klt prints to
flow/reports/<stage>.json, copies the routed artifacts the later stages read
into layout/ (the committed location, so every report names a committed file),
and finishes by running flow/check_reports.py over what it wrote.

    PDK=sky130A python3 flow/run_flow.py            # the whole flow (~7 minutes)
    PDK=sky130A python3 flow/run_flow.py --from sta # reuse flow/build and layout/
    PDK=sky130A python3 flow/run_flow.py --timing-gate  # exit 1 on a timing failure
    PDK=sky130A python3 flow/run_flow.py --check    # klt --check over the reports, no re-run

Prerequisites: the pinned `klt` (checked first, layout/toolchain_pin.py; set
KLT to the command that runs it when it is not `klt` on `$PATH`), a sky130A
install (`$PDK_ROOT`, or `klt pdk find` resolves one), and an `openroad` on
`$PATH`. Scratch lands in flow/build/ (gitignored).

Exit codes: 0 the flow ran and the evidence is intact (the timing verdict is
printed; with --timing-gate it is enforced too), 1 a structural gate failed
(PDN, LVS, DRC, ERC or evidence integrity), 2 a stage, the toolchain or the
selectors could not run at all.
"""

from __future__ import annotations

import argparse
import fnmatch
import gzip
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
FLOW = REPO_ROOT / "flow"
LAYOUT = REPO_ROOT / "layout"
BUILD = FLOW / "build"
REPORTS = FLOW / "reports"
sys.path.insert(0, str(LAYOUT))
sys.path.insert(0, str(FLOW))
import check_reports  # (imports after sys.path inserts, on purpose)
import toolchain_pin  # (import after a sys.path insert, on purpose)

TOP = "tmds_tx_digital"
PDK_VARIANT = "sky130A"
STAGES = ("synthesize", "place-and-route", "sta", "sta-divider-inputs", "lvs", "drc", "erc")
#: Repo-relative, because klt is run from the repo root; the paths inside each
#: request resolve against the request file's own directory, as klt defines.
REQUESTS = {
    "synthesize": "flow/request-synth-tmds_tx_digital.json",
    "place-and-route": "flow/request-par.json",
    "sta": "flow/request-sta-tmds_tx_digital.json",
    "sta-divider-inputs": "flow/request-sta-divider-inputs.json",
    "lvs": "flow/request-lvs-tmds_tx_digital.json",
    "drc": "flow/request-drc-tmds_tx_digital.json",
}
REPORT_NAMES = {
    "synthesize": "synthesize.json",
    "place-and-route": "place-and-route.json",
    "sta": "sta.json",
    "sta-divider-inputs": "sta-divider-inputs.json",
    "lvs": "lvs.json.gz",
    "drc": "drc.json",
    "erc": "erc.json.gz",
}
#: Stages whose envelope is megabytes of per-net or per-gate tables are
#: written by klt itself with -o <path>.gz (deterministic gzip), see
#: REPORT_NAMES and stage_lvs/stage_erc; the others are re-serialised from
#: stdout, indented, for review.
#: klt exit codes that are a verdict rather than a crash: 3 is DRC violations /
#: an LVS mismatch, 4 is a `not_checked` roll-up. The report says which.
VERDICT_EXITS = (0, 3, 4)


class StageError(RuntimeError):
    pass


def display(path: Path) -> str:
    """A path as a reader of an error message should see it."""
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def log(message: str) -> None:
    print(message, flush=True)


def run_klt(
    args: list[str], env: dict[str, str], *, capture: bool = True
) -> tuple[int, dict | None, str]:
    """Run one klt subcommand with --format json from the repo root."""
    cmd = [*toolchain_pin.klt_command(), *args]
    log(f"  $ {' '.join(cmd)}")
    result = subprocess.run(
        cmd,
        cwd=str(REPO_ROOT),
        env=env,
        stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
        check=False,
    )
    stderr = (result.stderr or "").strip()
    envelope = None
    if capture and result.stdout.strip():
        try:
            envelope = json.loads(result.stdout)
        except json.JSONDecodeError as exc:
            raise StageError(
                f"`{' '.join(cmd)}` emitted unparseable JSON: {exc}"
            ) from exc
    if isinstance(envelope, dict) and "error" in envelope:
        error = envelope["error"]
        message = error.get("message", error) if isinstance(error, dict) else error
        raise StageError(f"`{' '.join(cmd)}` failed: {str(message)[:600]}")
    if result.returncode not in VERDICT_EXITS:
        raise StageError(
            f"`{' '.join(cmd)}` exited {result.returncode}\n{stderr[-1500:]}"
        )
    return result.returncode, envelope, stderr


def write_report(stage: str, envelope: dict) -> Path:
    REPORTS.mkdir(parents=True, exist_ok=True)
    path = REPORTS / REPORT_NAMES[stage]
    path.write_text(json.dumps(envelope, indent=2) + "\n", encoding="utf-8")
    return path


def environment() -> dict[str, str]:
    env = dict(os.environ)
    env["PDK"] = env.get("PDK") or PDK_VARIANT
    if env["PDK"] != PDK_VARIANT:
        raise StageError(
            f"this flow is recorded against {PDK_VARIANT}, not PDK={env['PDK']}"
        )
    if not env.get("PDK_ROOT"):
        # The openroad container wrapper only bind-mounts $PDK_ROOT; with the
        # variable unset klt still resolves a PDK but the wrapper cannot see it
        # (klayout-tools#1868). Resolve it the way klt will and export it.
        _, found, _ = run_klt(
            ["pdk", "find", "--pdk", PDK_VARIANT, "--format", "json"], env
        )
        root = (found or {}).get("root")
        if not root:
            raise StageError("no sky130A install found: set $PDK_ROOT")
        env["PDK_ROOT"] = root
        log(f"  PDK_ROOT was unset; resolved to {root} (klayout-tools#1868 workaround)")
    return env


def stage_synthesize(env: dict[str, str]) -> None:
    shutil.rmtree(BUILD / "syn", ignore_errors=True)
    _, envelope, _ = run_klt(
        [
            "synthesize",
            REQUESTS["synthesize"],
            "--pdk",
            PDK_VARIANT,
            "--format",
            "json",
        ],
        env,
    )
    path = write_report("synthesize", envelope)
    shutil.copy2(BUILD / "syn" / f"{TOP}_synth.v", LAYOUT / f"{TOP}.synth.v")
    log(
        f"  {TOP}: {envelope['instance_count']} cells, {envelope['area_um2']:.1f} um2 -> {path.name}"
    )


def stage_place_and_route(env: dict[str, str]) -> None:
    par_request = json.loads((REPO_ROOT / REQUESTS["place-and-route"]).read_text(encoding="utf-8"))
    sta_request = json.loads((REPO_ROOT / REQUESTS["sta"]).read_text(encoding="utf-8"))
    verify_sta_selectors(sta_request, LAYOUT / f"{TOP}.synth.v")
    verify_clock_declarations(par_request, sta_request)
    shutil.rmtree(BUILD / "par", ignore_errors=True)
    _, envelope, _ = run_klt(
        [
            "place-and-route",
            REQUESTS["place-and-route"],
            "--pdk",
            PDK_VARIANT,
            "--format",
            "json",
        ],
        env,
    )
    path = write_report("place-and-route", envelope)
    par = BUILD / "par"
    for source, target in (
        (f"{TOP}.gds", f"{TOP}.gds"),
        (f"{TOP}.def", f"{TOP}.def"),
        (f"{TOP}.v", f"{TOP}.asbuilt.v"),
        (f"{TOP}_route.spef", f"{TOP}.spef"),
    ):
        shutil.copy2(par / source, LAYOUT / target)
    power = envelope["power"]
    log(
        f"  power.pdn {power['pdn']}, tapcell {power['tapcell_master']}, "
        f"route DRC {envelope['route_drc_violation_count']}, antenna {envelope['antenna_violation_count']}"
        f" -> {path.name}"
    )
    generated = envelope.get("generated_clocks") or []
    coverage = envelope.get("timing_coverage") or {}
    log(
        "  generated clocks: "
        + ", ".join(
            f"{row['pin']} {row.get('period_ns', float('nan')):.6f} ns x{row.get('clocked_registers')}"
            for row in generated
        )
        + f"; unclocked registers {coverage.get('unclocked_registers')}"
    )


def register_roles(netlist: Path) -> dict[str, dict[str, list[str]]]:
    """Instance names of the registers that carry each named net, per module.

    The synthesized Verilog keeps the RTL register names as wire names
    (`.Q(div_q)`, `.Q(sh[3])`, `.Q(tmds[0])`), which is what makes it possible
    to check that the instance names in the STA request still mean what its
    notes say they mean.
    """
    text = netlist.read_text(encoding="utf-8")
    roles: dict[str, dict[str, list[str]]] = {}
    for match in re.finditer(
        r"^module\s+(\w+)\s*\((.*?)\)\s*;(.*?)^endmodule",
        text,
        re.DOTALL | re.MULTILINE,
    ):
        module, body = match.group(1), match.group(3)
        found: dict[str, list[str]] = {}
        for inst in re.finditer(
            r"(sky130_fd_sc_hd__\w+)\s+(\S+)\s*\((.*?)\);", body, re.DOTALL
        ):
            cell, name, connections = inst.groups()
            if not cell.startswith(
                ("sky130_fd_sc_hd__dfxtp", "sky130_fd_sc_hd__dfrtp")
            ):
                continue
            q = re.search(r"\.Q\(\s*([^)]+?)\s*\)", connections)
            clk = re.search(r"\.CLK\(\s*([^)]+?)\s*\)", connections)
            if q:
                found.setdefault(q.group(1), []).append(name)
            if clk and clk.group(1) == "clk_bit":
                found.setdefault("<clk_bit>", []).append(name)
        roles[module] = found
    return roles


def verify_sta_selectors(request: dict, netlist: Path) -> None:
    """Refuse to run STA on instance-name selectors that no longer match the netlist.

    klt resolves `u_enc_*/_47?_`-style selectors against the loaded design, so a
    re-synthesis that renumbers cells would not fail: it would constrain
    whichever registers took the names. This checks the names still carry the
    nets the request says they do.
    """
    roles = register_roles(netlist)
    if "tmds_encoder" not in roles or "tmds_serializer" not in roles:
        raise StageError(
            f"{display(netlist)} has no tmds_encoder/tmds_serializer registers to read"
        )
    problems: list[str] = []

    def expect(module: str, nets: list[str], names: list[str], what: str) -> None:
        expected = sorted({name for net in nets for name in roles[module].get(net, [])})
        matched = sorted(names)
        if not expected or expected != matched:
            problems.append(
                f"{module}: the {what} are {expected or 'no registers'} but the "
                f"selectors {matched} name other registers"
            )

    lanes = check_reports.LANES
    expect(
        "tmds_encoder",
        [f"tmds[{bit}]" for bit in range(10)],
        [f"_47{bit}_" for bit in range(10)],
        "character bit registers",
    )
    expect(
        "tmds_serializer",
        [f"sh[{bit}]" for bit in range(10)],
        list(check_reports.SHIFT),
        "shift registers",
    )
    expect("tmds_serializer", ["div_q"], [check_reports.CLOCK_ROOT], "clk_half register")
    expect("tmds_serializer", ["div_fb_q"], [check_reports.FEEDBACK], "feedback register")
    expect("tmds_serializer", ["pix_d"], [check_reports.SAMPLER], "clk_pix sampler register")
    on_clk_bit = set(roles["tmds_serializer"].get("<clk_bit>", []))
    for net, what in (("div_q", "clk_half register"), ("div_fb_q", "feedback register")):
        found = roles["tmds_serializer"].get(net, [])
        if not found or not set(found) <= on_clk_bit:
            problems.append(
                f"tmds_serializer: the {what} {found} is not clocked by clk_bit"
            )
    text = netlist.read_text(encoding="utf-8")
    instances = check_reports.serializer_instances(text)
    wiring = check_reports.serializer_wiring(text)
    for lane in lanes:
        structure, _ = check_reports.divider_structure(instances, lane, wiring)
        problems.extend(structure)
    constraints = request["constraints"]
    expected_pins = sorted(
        f"u_ser_{lane}/{check_reports.CLOCK_ROOT}/Q" for lane in lanes
    )
    pins = sorted(entry["pin"] for entry in constraints["generated_clocks"])
    if pins != expected_pins:
        problems.append(f"generated_clocks pins {pins} != {expected_pins}")
    top = netlist.read_text(encoding="utf-8")
    for lane in lanes:
        if not re.search(rf"tmds_serializer\s+u_ser_{lane}\s*\(", top):
            problems.append(f"netlist has no tmds_serializer instance u_ser_{lane}")
        if lane != "clk" and not re.search(rf"tmds_encoder\s+u_enc_{lane}\s*\(", top):
            problems.append(f"netlist has no tmds_encoder instance u_enc_{lane}")
    character_bits = sorted(
        {
            name
            for bit in range(10)
            for name in roles["tmds_encoder"].get(f"tmds[{bit}]", [])
        }
    )
    reported = sorted(constraints.get("report_instances", []))
    if reported != sorted(
        [
            f"u_ser_{lane}/{name}"
            for lane in lanes
            for name in (
                check_reports.CLOCK_ROOT,
                check_reports.FEEDBACK,
                check_reports.SAMPLER,
            )
        ]
        + [f"u_enc_{lane}/{name}" for lane in ("0", "1", "2") for name in character_bits]
    ):
        problems.append(
            f"report_instances {reported} do not name the four clk_half registers, the four "
            f"feedback registers, the four clk_pix samplers and the thirty character bit "
            f"registers {character_bits}: both paths into every divider and the handoff "
            "are measured through them"
        )
    if constraints.get("multicycle_paths"):
        problems.append(
            "multicycle_paths "
            f"{constraints['multicycle_paths']} would relax a real check: the request "
            "carries no timing exception, and the handoff and the divider loops are "
            "measured through report_instances"
        )
    if problems:
        raise StageError(
            "flow/request-sta-tmds_tx_digital.json selectors no longer match the netlist "
            "(update the request and flow/tmds_tx_digital.sdc together):\n  - "
            + "\n  - ".join(problems)
        )
    log(
        "  STA selectors match the netlist (10 character bits, 10 shift bits, both divider "
        "registers, sampler per lane; the clk_half root is outside every toggle loop)"
    )


def clock_declarations(request: dict) -> tuple[dict, list[dict]]:
    """The root clocks (port -> period) and the generated clocks, sorted by pin."""
    constraints = request["constraints"]
    roots = {clock["port"]: clock["period_ns"] for clock in constraints["clocks"]}
    generated = sorted(
        constraints.get("generated_clocks") or [], key=lambda entry: entry["pin"]
    )
    return roots, generated


def verify_clock_declarations(par_request: dict, sta_request: dict) -> None:
    """Refuse to route with other clocks than the ones STA signs off.

    flow/request-par.json declares the generated clocks so that CTS and timing
    repair see the domains flow/request-sta-tmds_tx_digital.json times. A pin,
    phase or period that differs between the two documents is a domain routed
    without a tree, or timed under another relationship than it was built for.

    The same goes for the arrival of `rst`, which has one bit period to reach
    each divider. P&R takes one input delay for every port, relative to its
    first clock (klayout-tools#10678), so that value is the reset's, and
    clk_pix, the clock the STA request budgets it against, has to come first.
    """
    par_roots, par_generated = clock_declarations(par_request)
    sta_roots, sta_generated = clock_declarations(sta_request)
    problems: list[str] = []
    if par_roots != sta_roots:
        problems.append(f"root clocks {par_roots} are not the STA request's {sta_roots}")
    if par_generated != sta_generated:
        problems.append(
            f"generated_clocks {par_generated} are not the STA request's {sta_generated}"
        )
    par_constraints = par_request["constraints"]
    primary = par_constraints["clocks"][0]["port"]
    if primary != sta_request["constraints"]["clocks"][0]["port"]:
        problems.append(
            f"primary clock {primary} is not the STA request's: input_delay_ns would be "
            "relative to another edge"
        )
    reset = sta_request["constraints"]["input_delays"]["rst"]
    if par_constraints.get("input_delay_ns") != reset["max_ns"]:
        problems.append(
            f"input_delay_ns {par_constraints.get('input_delay_ns')} is not the STA "
            f"request's rst budget {reset['max_ns']}: the reset release would route untimed"
        )
    if not par_generated:
        problems.append(
            "declares no generated clocks: the clk_half_x domains would route without a clock tree"
        )
    if problems:
        raise StageError(
            "flow/request-par.json and flow/request-sta-tmds_tx_digital.json disagree "
            "(both declare the same clocks):\n  - " + "\n  - ".join(problems)
        )
    log(
        "  P&R declares the STA request's clocks: "
        + ", ".join(entry["pin"] for entry in par_generated)
    )


def stage_sta(env: dict[str, str]) -> None:
    request = json.loads((REPO_ROOT / REQUESTS["sta"]).read_text(encoding="utf-8"))
    verify_sta_selectors(request, LAYOUT / f"{TOP}.synth.v")
    _, envelope, _ = run_klt(
        ["sta", REQUESTS["sta"], "--pdk", PDK_VARIANT, "--format", "json"], env
    )
    path = write_report("sta", envelope)
    # The envelope's own worst-slack numbers mix the budgeted and don't-care
    # classes into the required ones; the evidence check classifies them.
    log(f"  {len(envelope['corners'])} corners timed -> {path.name}")


def verify_divider_inputs_request(probe: dict, sta_request: dict) -> None:
    """Refuse a divider-input probe that times anything but the STA request's design.

    Two paths end at each divide-by-two register's D, the toggle loop and the
    reset release, and a worst-path report shows only the worse of the two.
    flow/request-sta-divider-inputs.json exists to read each of them. It must
    therefore be the STA request of record at the slow corners plus the eight
    path selections, and nothing else. Its `multicycle_paths` entries select
    paths; the numbers read are the `without` ones, measured with the entry
    removed.
    """
    problems: list[str] = []
    for key in sorted(set(probe) | set(sta_request)):
        if key not in ("pdk", "constraints") and probe.get(key) != sta_request.get(key):
            problems.append(f"{key} is not the STA request's")
    expected_pdk = {
        **sta_request["pdk"],
        "corners": list(check_reports.DIVIDER_INPUT_CORNERS),
    }
    if probe["pdk"] != expected_pdk:
        problems.append(f"pdk {probe['pdk']} != {expected_pdk}")
    # What the STA request reports is not a constraint; everything else is.
    reporting = ("report_instances", "report_path_stages", "max_violating_endpoints")
    expected = {
        key: value
        for key, value in sta_request["constraints"].items()
        if key not in reporting
    }
    found = dict(probe["constraints"])
    selections = found.pop("multicycle_paths", None)
    if found != expected:
        drifted = sorted(
            key for key in set(found) | set(expected) if found.get(key) != expected.get(key)
        )
        problems.append(f"constraints differ from the STA request's: {drifted}")
    wanted = [
        {key: start, "to": endpoint, "setup": 1, "hold": 1}
        for key, start, endpoint in check_reports.DIVIDER_INPUT_PATHS
    ]
    if selections != wanted:
        problems.append(f"multicycle_paths {selections} != {wanted}")
    if problems:
        raise StageError(
            "flow/request-sta-divider-inputs.json no longer probes the STA request of record:"
            "\n  - " + "\n  - ".join(problems)
        )


def stage_sta_divider_inputs(env: dict[str, str]) -> None:
    sta_request = json.loads((REPO_ROOT / REQUESTS["sta"]).read_text(encoding="utf-8"))
    probe = json.loads(
        (REPO_ROOT / REQUESTS["sta-divider-inputs"]).read_text(encoding="utf-8")
    )
    verify_sta_selectors(sta_request, LAYOUT / f"{TOP}.synth.v")
    verify_divider_inputs_request(probe, sta_request)
    _, envelope, _ = run_klt(
        [
            "sta",
            REQUESTS["sta-divider-inputs"],
            "--pdk",
            PDK_VARIANT,
            "--format",
            "json",
        ],
        env,
    )
    path = write_report("sta-divider-inputs", envelope)
    for corner, _, start, endpoint, slack in check_reports.divider_input_rows(envelope):
        log(f"  {corner} {start} -> {endpoint} setup {slack} ns")
    log(f"  -> {path.name}")


def stage_lvs(env: dict[str, str]) -> None:
    path = REPORTS / REPORT_NAMES["lvs"]
    if path.exists():
        path.unlink()
    code, _, _ = run_klt(
        [
            "lvs",
            REQUESTS["lvs"],
            "-o",
            str(path.relative_to(REPO_ROOT)),
            "--format",
            "json",
        ],
        env,
        capture=False,
    )
    envelope = check_reports.load_envelope(path)
    power = envelope["power_connectivity"]
    log(
        f"  status {envelope['status']}, power_connectivity {power['status']} (klt exit {code})"
        f" -> {path.name}"
    )


def stage_drc(env: dict[str, str]) -> None:
    code, envelope, _ = run_klt(["drc", REQUESTS["drc"], "--format", "json"], env)
    path = write_report("drc", envelope)
    log(
        f"  status {envelope['status']}, {envelope['violation_count']} violations (klt exit {code}) -> {path.name}"
    )


def stage_erc(env: dict[str, str]) -> None:
    _, spec, _ = run_klt(
        [
            "erc",
            "--pnr-response",
            str((REPORTS / "place-and-route.json").relative_to(REPO_ROOT)),
            "--format",
            "json",
        ],
        env,
    )
    spec_path = REPORTS / "erc-supply-spec.json"
    spec_path.write_text(json.dumps(spec, indent=2) + "\n", encoding="utf-8")
    _, validated, _ = run_klt(
        [
            "erc",
            "--validate-spec",
            str(spec_path.relative_to(REPO_ROOT)),
            "--format",
            "json",
        ],
        env,
    )
    if not validated or validated.get("status") != "valid":
        raise StageError(
            f"klt erc --validate-spec rejected the generated supply spec: {validated}"
        )
    report = REPORTS / REPORT_NAMES["erc"]
    if report.exists():
        report.unlink()
    code, _, _ = run_klt(
        [
            "erc",
            f"layout/{TOP}.gds",
            str(spec_path.relative_to(REPO_ROOT)),
            "--top",
            TOP,
            "--pdk",
            "sky130",
            "--deck",
            "sky130",
            "-o",
            str(report.relative_to(REPO_ROOT)),
        ],
        env,
        capture=False,
    )
    with gzip.open(report, "rt", encoding="utf-8") as handle:
        envelope = json.load(handle)
    nets = ", ".join(
        f"{net['name']} x{net['matched_islands']}" for net in envelope["nets"][:2]
    )
    log(
        f"  erc_status {envelope['erc_status']}, {envelope['erc_finding_count']} findings, islands {nets}, "
        f"antenna status {envelope['status']} (klt exit {code}) -> {report.name}"
    )


#: klt's own freshness cross-check per stage: re-hash the committed inputs a
#: report names and compare with what the report recorded (no engine re-run).
#: Exits 0 if still consistent, 3 if drifted, 4 if an input is unavailable.
FRESHNESS = {
    "synthesize": [
        "synthesize",
        "--check",
        "flow/reports/synthesize.json",
        REQUESTS["synthesize"],
        "--netlist",
        f"layout/{TOP}.synth.v",
    ],
    "place-and-route": [
        "place-and-route",
        "--check",
        "flow/reports/place-and-route.json",
        REQUESTS["place-and-route"],
    ],
    "sta": ["sta", "--check", "flow/reports/sta.json", REQUESTS["sta"]],
    "sta-divider-inputs": [
        "sta",
        "--check",
        "flow/reports/sta-divider-inputs.json",
        REQUESTS["sta-divider-inputs"],
    ],
    "lvs": ["lvs", "--check", "flow/reports/lvs.json.gz"],
    "drc": ["drc", "--check", "flow/reports/drc.json"],
    "erc": ["erc", "--check", "flow/reports/erc.json.gz"],
}


def freshness(env: dict[str, str]) -> int:
    """`klt <stage> --check` over every committed report. 0 if all match."""
    # The place-and-route report names its input netlist where the flow writes
    # it (flow/build/, gitignored). On a clean checkout that file does not
    # exist yet, but the committed layout/<top>.synth.v is the same bytes --
    # the synthesize check below proves it against that report's own hash --
    # so stage it where the report expects it.
    netlist = BUILD / "syn" / f"{TOP}_synth.v"
    if not netlist.exists():
        netlist.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(LAYOUT / f"{TOP}.synth.v", netlist)
    drifted = []
    for stage, args in FRESHNESS.items():
        try:
            code, envelope, _ = run_klt([*args, "--format", "json"], env)
        except StageError as exc:
            print(f"  {stage:<14} cannot be checked: {str(exc)[:300]}", file=sys.stderr)
            drifted.append(stage)
            continue
        status = (envelope or {}).get("status", "?")
        log(f"  {stage:<14} {status} (klt exit {code})")
        if code != 0 or status != "match":
            drifted.append(stage)
    if drifted:
        print(
            f"stale evidence: {', '.join(drifted)} (re-run the flow to refresh)",
            file=sys.stderr,
        )
        return 1
    return 0


STAGE_FUNCTIONS = {
    "synthesize": stage_synthesize,
    "place-and-route": stage_place_and_route,
    "sta": stage_sta,
    "sta-divider-inputs": stage_sta_divider_inputs,
    "lvs": stage_lvs,
    "drc": stage_drc,
    "erc": stage_erc,
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument(
        "--from",
        dest="start",
        choices=STAGES,
        default="synthesize",
        help="first stage to run",
    )
    parser.add_argument(
        "--timing-gate",
        action="store_true",
        help="exit 1 when a required timing class fails",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="run klt's own --check freshness mode over every committed report instead of the flow",
    )
    args = parser.parse_args(argv)
    try:
        pin, identity, problems = toolchain_pin.verify()
        if problems:
            print(toolchain_pin.format_problems(pin, problems), file=sys.stderr)
            return 2
        log(f"klt pin OK: {identity.get('version')} at {identity['git_commit'][:12]}")
        env = environment()
        log(f"PDK {env['PDK']} at {env['PDK_ROOT']}")
    except (toolchain_pin.PinError, StageError) as exc:
        print(f"cannot run the flow: {exc}", file=sys.stderr)
        return 2
    if args.check:
        log("== freshness (klt --check over the committed reports)")
        return freshness(env)
    if args.start != "synthesize":
        log(f"resuming from {args.start}: reusing flow/build/ and layout/")
    else:
        shutil.rmtree(BUILD, ignore_errors=True)
        BUILD.mkdir(parents=True, exist_ok=True)
        LAYOUT.mkdir(parents=True, exist_ok=True)
    for stage in STAGES[STAGES.index(args.start) :]:
        log(f"== {stage}")
        try:
            STAGE_FUNCTIONS[stage](env)
        except (StageError, OSError, KeyError, json.JSONDecodeError) as exc:
            print(f"stage {stage} failed: {exc}", file=sys.stderr)
            return 2
    log("== evidence check")
    return check_reports.run(args.timing_gate)


if __name__ == "__main__":
    sys.exit(main())
