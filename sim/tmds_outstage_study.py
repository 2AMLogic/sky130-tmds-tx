"""Output-stage comparison study for the sky130 TMDS lane driver (issue #3).

Operator ruling of 2026-12-26: compare output-stage candidates at the 28
comparison corners and publish a ranked decision. This pass delivers
evidence only. No candidate is adopted, no limit changes, and nothing under
``design/`` or ``spec/`` is touched: the candidate cells live under
``sim/tmds-outstage-study/candidates/`` and are derived there with
``klt netlist``.

Candidates (each is a complete lane cell with the adopted ``mux21_en`` and
``ENB`` inverter; only ``tmds_out`` and, where stated, the bias change):

* ``current``    -- ``design/tmds_lane`` as adopted: ``nfet_g5v0d10v5`` output
                    NFETs with the body at VSS over ``nfet_01v8`` tail mirrors.
* ``iso5v``      -- what-if: the same 5 V NFET with its body tied to its own
                    source (an isolated p-well). The pinned PDK has no such
                    device (``sim/tmds-outstage-study/README.md``); the model's
                    body terminal makes the electrical question answerable.
* ``iso20v``     -- the PDK's isolated-well NMOS, ``nfet_20v0_iso``, as the
                    output NFET.
* ``cascoded``   -- a thin-oxide switch under a ``nfet_g5v0d10v5`` cascode
                    whose gate is VDD1V8, over the adopted tail mirror.
* ``flipped``    -- a grounded ``nfet_g5v0d10v5`` switch beneath a
                    ``nfet_g5v0d10v5`` current source biased by a 5 V NFET
                    reference.

Usage (from the repository root)::

    python3 sim/tmds_outstage_study.py write      # schematics, bodies, requests
    python3 sim/tmds_outstage_study.py netlist    # klt netlist for every candidate cell
    python3 sim/tmds_outstage_study.py submit     # reserve a bundle, run the batch set
    python3 sim/tmds_outstage_study.py rerun <id> current.active,...   # members a set could not launch
    python3 sim/tmds_outstage_study.py record <id>
    python3 sim/tmds_outstage_study.py record <id> [--partial] --supersede "<why>"

Comparison set: the 28 corners of the adopted design's active report
whose output-NFET ``|V_BS|`` exceeded 0.5 V under the original screen
(``sim/tmds-lane-pvt/corners/20261220-095727-a4cb028``). They include all 15
``VDD1V8`` = 1.98 V points. Every candidate runs that set in both the active
and the disabled state with the lane workflow's own stimulus and measurement
definitions.
"""

from __future__ import annotations

import datetime as dt
import getpass
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "sim"))

import tmds_lane_pvt as lane  # noqa: E402
from harness import report as harness_report  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402

EXP_DIR = REPO / "sim" / "tmds-outstage-study"
CANDIDATES_DIR = EXP_DIR / "candidates"
REQUEST_DIR = "sim/tmds-outstage-study"  # repo-relative home of the committed requests
BASELINE_BUNDLE = lane.EXP_DIR / "corners" / "20261220-095727-a4cb028"
CAPACITY_WAIT_S = "600"
STATES = lane.STATES
CURRENT = "current"
OUTPUT_DEVICES = ("xmop", "xmon")     # instance names of the pad devices in every cell
SETTLED_ONE_S = (2e-9, 8e-9)          # fixed-one preamble (lane workflow's sink-current window)
ZERO_RUN_UI, ZERO_RUN_LEN = 15, 6     # longest run of zeros in the PRBS7
SETTLED_ZERO_S = ((ZERO_RUN_UI + ZERO_RUN_LEN - 3) * lane.UI, (ZERO_RUN_UI + ZERO_RUN_LEN) * lane.UI)
# A terminal parked at the 1.98 V rail compares against the 1.98 V rating with
# numerical noise only; the time-beyond measurement ignores the first milli-
# volt above the rating to exclude numerical noise on a rail-following terminal.
OVER_DEADBAND_V = 1e-3

SCHEMATIC_HEAD = """v {xschem version=3.4.7 file_version=1.2
}
G {}
K {type=subcircuit
format="@name @pinlist @symname"
template="name=x1"
}
V {}
S {}
E {}
"""

# pin positions of the PDK device symbols relative to the instance origin,
# and the lab_pin rotation that keeps the label outside the symbol
FET_PINS = {"D": (20, -30, 0), "G": (-20, 0, 2), "S": (20, 30, 0), "B": (20, 0, 0)}
PFET_PINS = {"D": (20, 30, 0), "G": (-20, 0, 2), "S": (20, -30, 0), "B": (20, 0, 0)}   # drawn source-up
ISO_PINS = {**FET_PINS, "sub": (-10, 20, 2)}


def _fet(symbol: str, x: int, y: int, name: str, nets: dict, pins: dict, **params) -> list[str]:
    text = " ".join(f"{k}={v}" for k, v in params.items())
    lines = [f"C {{{symbol}.sym}} {x} {y} 0 0 {{name={name} {text} model={symbol} spiceprefix=X}}"]
    for i, (pin, (dx, dy, rot)) in enumerate(pins.items()):
        lines.append(f"C {{lab_pin.sym}} {x + dx} {y + dy} {rot} 0 {{name=l{i + 1} lab={nets[pin]}}}")
    return lines


def _out_stage(devices: list[tuple], vdd_pin: bool = False) -> str:
    """``tmds_out`` schematic: the port set of the adopted cell (plus VDD1V8
    when asked) and the given device list."""
    ports = [("ipin", -140, -60, "GP"), ("ipin", -140, -100, "GN"), ("ipin", -140, -140, "VBIAS"),
             ("iopin", 60, -60, "OUTP"), ("iopin", 60, -100, "OUTN"), ("iopin", 60, -140, "VSS")]
    if vdd_pin:
        ports.append(("ipin", -140, -180, "VDD1V8"))
    lines = [SCHEMATIC_HEAD]
    lines += [f"C {{{kind}.sym}} {x} {y} 0 0 {{name=p{net} lab={net}}}" for kind, x, y, net in ports]
    for symbol, x, y, name, nets, pins, params in devices:
        lines += _fet(symbol, x, y, name, nets, pins, **params)
    return "\n".join(lines) + "\n"


OUT_PINS = {"GP": (-60, -40, 2), "GN": (-60, -20, 2), "VBIAS": (-60, 0, 2),
            "OUTP": (60, -40, 0), "OUTN": (60, -20, 0), "VSS": (60, 20, 0), "VDD1V8": (-60, 20, 2)}


def _lane_sch(out_pins: dict) -> str:
    """``tmds_lane`` schematic: the adopted sheet (mux21_en x2, ENB inverter,
    one output cell) with the output cell's pin set given by ``out_pins``."""
    lines = [SCHEMATIC_HEAD]
    left = ["D0", "D0B", "D1", "D1B", "CLK", "CLKB", "EN", "VBIAS"]
    right = ["OUTP", "OUTN", "VDD1V8", "VSS"]
    lines += [f"C {{ipin.sym}} -240 {-80 + 40 * i} 0 0 {{name=p{net} lab={net}}}" for i, net in enumerate(left)]
    lines += [f"C {{iopin.sym}} 900 {-80 - 40 * i} 0 0 {{name=p{net} lab={net}}}" for i, net in enumerate(right)]
    lines += _fet("pfet_01v8", 200, 100, "MP_ENB", {"D": "ENB", "G": "EN", "S": "VDD1V8", "B": "VDD1V8"},
                  PFET_PINS, W=40, L=0.15, nf=2, mult=1)
    lines += _fet("nfet_01v8", 400, 100, "MN_ENB", {"D": "ENB", "G": "EN", "S": "VSS", "B": "VSS"},
                  FET_PINS, W=20, L=0.15, nf=1, mult=1)
    for name, y, a, b, out in (("xmuxp", 300, "D0B", "D1B", "GP"), ("xmuxn", 520, "D0", "D1", "GN")):
        lines.append(f"C {{mux21_en.sym}} 700 {y} 0 0 {{name={name}}}")
        for i, net in enumerate((a, b, "CLK", "CLKB", "EN", "ENB")):
            lines.append(f"C {{lab_pin.sym}} 640 {y - 40 + 20 * i} 2 0 {{name=l1 lab={net}}}")
        for dy, net in ((-40, out), (0, "VDD1V8"), (20, "VSS")):
            lines.append(f"C {{lab_pin.sym}} 760 {y + dy} 0 0 {{name=l1 lab={net}}}")
    lines.append("C {tmds_out.sym} 1000 300 0 0 {name=xout}")
    for net, (dx, dy, rot) in out_pins.items():
        lines.append(f"C {{lab_pin.sym}} {1000 + dx} {300 + dy} {rot} 0 {{name=l1 lab={net}}}")
    return "\n".join(lines) + "\n"


def _bias_sch(symbol: str, width: int, l: float, nf: int, mult: int) -> str:
    lines = [SCHEMATIC_HEAD,
             "C {iopin.sym} -140 -60 0 0 {name=pVBIAS lab=VBIAS}",
             "C {iopin.sym} -140 -100 0 0 {name=pVSS lab=VSS}"]
    lines += _fet(symbol, 200, 100, "MREF", {"D": "VBIAS", "G": "VBIAS", "S": "VSS", "B": "VSS"},
                  FET_PINS, W=width, L=l, nf=nf, mult=mult)
    return "\n".join(lines) + "\n"


# Symbol of the output cell: the adopted symbol, optionally with a VDD1V8 pin.
def _out_sym(vdd_pin: bool) -> str:
    base = (REPO / "design" / "tmds_out" / "tmds_out.sym").read_text()
    if not vdd_pin:
        return base
    extra = ("L 4 -60 20 -40 20 {}\n"
             "B 5 -62.5 17.5 -57.5 22.5 {name=VDD1V8 dir=in}\n"
             "T {VDD1V8} -36 16 0 0 0.15 0.15 {}\n")
    return base.replace("L 4 -60 0 -40 0 {}\n", "L 4 -60 0 -40 0 {}\n" + extra)


OUT_5V = dict(W=180, L=0.5, nf=6, mult=2)          # the adopted output NFET, 360 um
TAIL = dict(W=20, L=0.5, nf=2, mult=85)             # the adopted tail device, 1700 um
# Device model bins cap one finger's width at 1.0 mm (20 V) and 15 um (5 V), so
# width is split with mult and the reference stays at or above 20 um.
OUT_20V_ISO = dict(W=720, L=1.5, mult=2)            # nfet_20v0_iso (model fixes L at 1.5 um), 1440 um
SWITCH_THIN = dict(W=120, L=0.15, nf=2, mult=1)     # thin-oxide switch of `cascoded`
TOP_5V = dict(W=170, L=0.5, nf=6, mult=4)           # 5 V current source of `flipped`, 680 um
REF_5V = (20, 0.5, 1, 1)                            # its reference: 20 um -> x34 (stack needs 2x density)


def _leg(x: int, gate: str, pad: str, tail: str) -> list[tuple]:
    """One leg of the adopted output stage: the pad NFET over the tail device."""
    return [
        ("nfet_g5v0d10v5", x, 100, f"MO{tail[-1].upper()}", {"D": pad, "G": gate, "S": tail, "B": "VSS"},
         FET_PINS, OUT_5V),
        ("nfet_01v8", x, 200, f"MT{tail[-1].upper()}", {"D": tail, "G": "VBIAS", "S": "VSS", "B": "VSS"},
         FET_PINS, TAIL),
    ]


def candidate_devices(candidate: str) -> list[tuple]:
    """The device list of each candidate's ``tmds_out`` (symbol, x, y, name,
    nets, pins, params). The adopted mux, inverter and (unless stated) tail
    and bias are unchanged."""
    legs = (("P", "GP", "OUTP", 200), ("N", "GN", "OUTN", 400))
    tail_dev = lambda x, side, t: (  # noqa: E731
        "nfet_01v8", x, 200, f"MT{side}", {"D": t, "G": "VBIAS", "S": "VSS", "B": "VSS"}, FET_PINS, TAIL)
    dev = []
    for side, gate, pad, x in legs:
        t = f"t{side.lower()}"
        if candidate == CURRENT:
            dev += _leg(x, gate, pad, t)
        elif candidate == "iso5v":
            dev += [("nfet_g5v0d10v5", x, 100, f"MO{side}", {"D": pad, "G": gate, "S": t, "B": t},
                     FET_PINS, OUT_5V), tail_dev(x, side, t)]
        elif candidate == "iso20v":
            dev += [("nfet_20v0_iso", x, 100, f"MO{side}", {"D": pad, "G": gate, "S": t, "B": t, "sub": "VSS"},
                     ISO_PINS, OUT_20V_ISO), tail_dev(x, side, t)]
        elif candidate == "cascoded":
            y = f"y{side.lower()}"
            dev += [("nfet_01v8", x, 100, f"MO{side}", {"D": y, "G": gate, "S": t, "B": "VSS"},
                     FET_PINS, SWITCH_THIN),
                    tail_dev(x, side, t),
                    ("nfet_g5v0d10v5", x, 300, f"MC{side}", {"D": pad, "G": "VDD1V8", "S": y, "B": "VSS"},
                     FET_PINS, OUT_5V)]
        elif candidate == "flipped":
            dev += [("nfet_g5v0d10v5", x, 100, f"MO{side}", {"D": t, "G": gate, "S": "VSS", "B": "VSS"},
                     FET_PINS, OUT_5V),
                    ("nfet_g5v0d10v5", x, 200, f"MT{side}", {"D": pad, "G": "VBIAS", "S": t, "B": "VSS"},
                     FET_PINS, TOP_5V)]
        else:
            raise KeyError(candidate)
    return dev


CANDIDATE_RCFILE = """#### sky130-tmds-tx :: candidate-cell xschemrc (sim/tmds-outstage-study).
####
#### Same symbol search order as design/xschemrc, with this candidate's
#### directory ahead of design/ so its own tmds_out.sym wins over the adopted
#### one; mux21_en still resolves to design/mux21_en/.

if { [info exists env(PDK_ROOT)] && $env(PDK_ROOT) ne {} } {
  set PDK_ROOT $env(PDK_ROOT)
} else {
  set PDK_ROOT $env(HOME)/.ciel
}
if { [info exists env(PDK)] && $env(PDK) ne {} } {
  set PDK $env(PDK)
} else {
  set PDK sky130A
}
set XSCHEM_LIBRARY_PATH {}
append XSCHEM_LIBRARY_PATH :${PDK_ROOT}/${PDK}/libs.tech/xschem/sky130_fd_pr
append XSCHEM_LIBRARY_PATH :${XSCHEM_SHAREDIR}/xschem_library/devices
set here [file dirname [file normalize [info script]]]
append XSCHEM_LIBRARY_PATH :$here
append XSCHEM_LIBRARY_PATH :[file normalize [file join $here .. .. .. .. design mux21_en]]
"""

CELLS = (("tmds_out", "tmds_out.spice"), ("bias_tail", "bias_tail.spice"), ("tmds_lane", "tmds_lane.spice"))


def candidate_files() -> dict[str, dict[str, str]]:
    """Every file of every study candidate: name -> text. Each changes only
    ``tmds_out`` and, for ``flipped``, the bias reference; its ``tmds_lane.sch``
    is the adopted sheet (verbatim unless the output cell gained a pin)."""
    design = REPO / "design"
    adopted = {cell: (design / cell / f"{cell}.sch").read_text() for cell in ("tmds_lane", "tmds_out", "bias_tail")}
    adopted_sym = {cell: (design / cell / f"{cell}.sym").read_text() for cell in ("tmds_out", "bias_tail")}
    files = {}
    for cand in CANDIDATES[1:]:
        vdd = cand == "cascoded"
        files[cand] = {
            "xschemrc": CANDIDATE_RCFILE,
            "tmds_lane.sch": _lane_sch(OUT_PINS) if vdd else adopted["tmds_lane"],
            "tmds_out.sch": _out_stage(candidate_devices(cand), vdd_pin=vdd),
            "tmds_out.sym": _out_sym(vdd_pin=True) if vdd else adopted_sym["tmds_out"],
            "bias_tail.sch": _bias_sch("nfet_g5v0d10v5", *REF_5V) if cand == "flipped" else adopted["bias_tail"],
            "bias_tail.sym": adopted_sym["bias_tail"],
        }
    return files


def candidate_inputs(candidate: str) -> list[Path]:
    """The circuit-source files a candidate is defined by (for hashing)."""
    if candidate == CURRENT:
        return [REPO / "design" / cell / f"{cell}.sch" for cell in ("tmds_lane", "tmds_out", "bias_tail")]
    base = CANDIDATES_DIR / candidate
    return [base / name for name in ("tmds_lane.sch", "tmds_out.sch", "tmds_out.sym", "bias_tail.sch", "xschemrc")]


CANDIDATES = ("current", "iso5v", "iso20v", "cascoded", "flipped")
CANDIDATE_TITLE = {
    "current": "adopted design (5 V NFET, body at VSS, over the thin-oxide tail)",
    "iso5v": "5 V NFET with its body tied to its source (isolated-well what-if)",
    "iso20v": "PDK isolated-well NMOS ``nfet_20v0_iso`` as the output NFET",
    "cascoded": "thin-oxide switch under a 5 V cascode gated by VDD1V8, over the adopted tail",
    "flipped": "grounded 5 V switch under a 5 V current source with a 5 V reference",
}
CANDIDATE_BIAS_IS_ADOPTED = {"current", "iso5v", "iso20v", "cascoded"}


# ---- comparison set ----------------------------------------------------------
def comparison_set() -> list[tuple[str, float, float, float]]:
    """The 28 (process, temperature, vdd, avcc) points of the adopted design's
    active report whose output NFETs exceeded 0.5 V ``|V_BS|``."""
    report = json.loads((BASELINE_BUNDLE / "active" / "report.json").read_text())
    points = []
    for corner in report["corners"]:
        values = {m["name"]: m.get("value") for m in corner["measurements"]}
        worst = max(abs(values[f"active_{tag}_{dev}"]) for tag in ("bs_min", "bs_max")
                    for dev in ("xdut_xout_xmop", "xdut_xout_xmon"))
        if worst > 0.5:
            p = corner["params"]
            points.append((corner["process"], corner["temperature_c"], p["vdd"], p["avcc"]))
    return sorted(points, key=lambda c: (lane.PROCESS.index(c[0]), lane.TEMPERATURES_C.index(c[1]), c[2]))


def exclusions(points) -> list[dict]:
    """``exclude`` entries dropping every crossed corner that is not in the set."""
    keep = set(points)
    out = []
    for proc in lane.PROCESS:
        for temp in lane.TEMPERATURES_C:
            for vdd, avcc in zip(lane.VDD_V, lane.AVCC_V):
                if (proc, temp, vdd, avcc) not in keep:
                    out.append({"process": proc, "temperature_c": temp, "params": {"vdd": vdd, "avcc": avcc}})
    return out


# ---- devices and requests ----------------------------------------------------
# The lane workflow's parser knows four-terminal devices only; the isolated
# NMOS has a fifth (`sub`). Same hierarchical naming, so measurement names
# match the lane records.
_DEVICE_RE = re.compile(r"^(x\w+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)(?:\s+(\S+))?\s+sky130_fd_pr__(\w+)",
                        re.IGNORECASE)
THICK_MARKS = ("g5v0d10v5", "g5v0d16v0", "20v0", "10v5")   # 5 V-gate-class devices (same gate oxide)
EXTERNELS = {"tmds_lane": ("d0", "d0b", "d1", "d1b", "clk", "clkb", "en", "vbias", "outp", "outn",
                           "vdd1v8", "vss"),
             "bias_tail": ("vbias", "vss")}


def devices(netlist: Path, top: str, prefix: str) -> list[dict]:
    """Every device under ``top`` in a klt-derived block netlist with the
    hierarchical node names ngspice gives them below ``prefix``; the same
    walk as ``tmds_lane_pvt.devices`` for five-terminal devices too."""
    cards: dict[str, list[list[str]]] = {}
    ports: dict[str, list[str]] = {}
    scope = None
    for raw in netlist.read_text().splitlines():
        line = raw.strip()
        if line.startswith("+") and scope:
            cards[scope][-1].extend(line[1:].split())
            continue
        if line.startswith(".subckt"):
            scope = line.split()[1]
            ports[scope] = line.split()[2:]
            cards[scope] = []
        elif line.startswith(".ends"):
            scope = None
        elif scope and line and not line.startswith(("*", ".")):
            cards[scope].append(line.split())

    out: list[dict] = []

    def walk(cell: str, path: str, local: dict[str, str]) -> None:
        def node(name: str) -> str:
            return local.get(name.lower(), f"{path}.{name}".lower())

        for tokens in cards.get(cell, []):
            match = _DEVICE_RE.match(" ".join(tokens))
            if match:
                name, d, g, s, b, sub, model = match.groups()
                dev = {"name": f"{path}.{name}".lower(), "model": model, "d": node(d), "g": node(g),
                       "s": node(s), "b": node(b)}
                if sub is not None:
                    dev["sub"] = node(sub)
                out.append(dev)
        for tokens in cards.get(cell, []):
            if tokens[0].lower().startswith("x") and not _DEVICE_RE.match(" ".join(tokens)):
                inst, actuals, child = tokens[0], tokens[1:-1], tokens[-1]
                walk(child, f"{path}.{inst}".lower(), {f.lower(): node(a) for f, a in zip(ports[child], actuals)})

    header = next(l.split() for l in netlist.read_text().splitlines()
                  if l.strip().startswith(f".subckt {top} "))
    externals = EXTERNELS[top]
    if len(externals) != len(header) - 2:
        raise SystemExit(f"{netlist}: port list changed; update devices()")
    walk(top, prefix, {formal.lower(): net for formal, net in zip(header[2:], externals)})
    return out


def oxide(model: str) -> str:
    return "thick" if any(mark in model for mark in THICK_MARKS) else "thin"


def candidate_netlists(candidate: str) -> tuple[tuple, tuple]:
    if candidate == CURRENT:
        return lane.NETLISTS[0], lane.NETLISTS[1]
    base = CANDIDATES_DIR / candidate
    lane_nl = (base / "tmds_lane.spice", "tmds_lane", "xdut")
    bias = ((REPO / "design" / "bias_tail" / "bias_tail.spice", "bias_tail", "xbias")
            if candidate in CANDIDATE_BIAS_IS_ADOPTED else (base / "bias_tail.spice", "bias_tail", "xbias"))
    return lane_nl, bias


def all_devices(candidate: str) -> list[dict]:
    devs: list[dict] = []
    for netlist, top, prefix in candidate_netlists(candidate):
        devs += devices(netlist, top, prefix)
    return devs


def output_devices(candidate: str) -> list[dict]:
    """The pad-facing devices of a cell: those whose drain is OUTP or OUTN."""
    return [d for d in all_devices(candidate) if d["d"] in ("outp", "outn")]


def soa_measurements(devs: list[dict], state: str, t_from: float, t_to: float) -> list[dict]:
    """The lane workflow's per-device SOA set, with the study's oxide classes:
    peak absolute DS, GD, GS per device and, for every 5 V-gate-class NMOS,
    the signed extrema of V(body) - V(source)."""
    entries = []
    for d in devs:
        thick = oxide(d["model"]) == "thick"
        drain_max = lane.THICK_DRAIN_MAX_V if thick else lane.THIN_OXIDE_MAX_V
        gate_max = lane.THICK_GATE_MAX_V if thick else lane.THIN_OXIDE_MAX_V
        if thick:
            vbs = f"v({d['b']}) - v({d['s']})"
            for tag, expr, limits in (("bs_min", "vecmin", {"min": lane.THICK_VBS_MIN_V}),
                                      ("bs_max", "vecmax", {"max": lane.THICK_VBS_MAX_V})):
                entries.append({"name": f"{state}_{tag}_{_dev_key(d['name'])}", "unit": "V",
                                "expr": f"{expr}({vbs})", "limits": limits})
        for tag, a, b, limit in (("ds", d["d"], d["s"], drain_max), ("gd", d["g"], d["d"], gate_max),
                                 ("gs", d["g"], d["s"], gate_max)):
            entries.append({"name": f"{state}_{tag}_{_dev_key(d['name'])}", "unit": "V",
                            "limits": {"max": limit}, "stress": {"a": a, "b": b, "from": t_from, "to": t_to}})
    return entries


def body(candidate: str) -> str:
    lane_nl, bias = candidate_netlists(candidate)
    includes = [lane_nl[0], bias[0], lane.EXP_DIR / "stimulus.spice"]
    rel = [Path(os.path.relpath(p, EXP_DIR)).as_posix() for p in includes]
    lines = [
        f"* tmds-outstage-study testbench body -- candidate `{candidate}`: {CANDIDATE_TITLE[candidate]}.",
        "* The testbench of sim/tmds-lane-pvt/body.spice; only the lane and bias includes differ.",
        "* Study only: `current` is the adopted design; the other candidates are not adopted and",
        "* nothing under design/ or spec/ changes.",
        ".param vdd=1.8",
        ".param avcc=3.3",
        ".param en=1",
    ]
    lines += [f".include {r}" for r in rel]
    lines += [
        "* supplies",
        "Vvdd1v8 vdd1v8 0 {vdd}",
        "Vavcc avcc 0 {avcc}",
        "Ven en 0 {vdd*en}",
        "Vvss vss 0 0",
        "* tail-current reference: an ideal source standing in for the system bias generator",
        "Iiref 0 iref DC 0.5m",
        "Viref iref vbias 0",
        "xbias vbias vss bias_tail",
        "xdut d0 d0b d1 d1b clk clkb en vbias outp outn vdd1v8 vss tmds_lane",
        "* sink termination (DVI: 50 ohm to AVCC on each line) and the 1.5 pF pad load",
        "Rp avcc outp 50",
        "Rn avcc outn 50",
        "Cp outp 0 1.5p",
        "Cn outn 0 1.5p",
    ]
    return "\n".join(lines) + "\n"


def study_measurements(state: str, devs: list[dict]) -> list[dict]:
    """Measurements the study adds to the lane workflow's own set: the time
    each thin-oxide terminal pair spends beyond 1.98 V (both polarities), and
    the settled differential levels of both bit polarities."""
    tstop = lane.ACTIVE_STOP if state == "active" else lane.DISABLED_STOP
    out = []
    for d in devs:
        if oxide(d["model"]) != "thin":
            continue
        for tag, a, b in (("ds", d["d"], d["s"]), ("gd", d["g"], d["d"]), ("gs", d["g"], d["s"])):
            v = f"(v({a}) - v({b}))"
            beyond = lane.THIN_OXIDE_MAX_V + OVER_DEADBAND_V
            out.append({"name": f"{state}_over_{tag}_{lane._key(d['name'])}", "unit": "s",
                        "expr": f"mean(({v} gt {beyond:.13g}) + ({v} lt -{beyond:.13g}))*{tstop:.13g}"})
    if state == "active":
        out += [
            {"name": "vdiff_settled_1", "unit": "V", "expr": lane._mean("v(outp) - v(outn)", *SETTLED_ONE_S)},
            {"name": "vdiff_settled_0", "unit": "V", "expr": lane._mean("v(outp) - v(outn)", *SETTLED_ZERO_S)},
            {"name": "vdiff_settled", "unit": "V", "expr": "vdiff_settled_1 - vdiff_settled_0"},
            {"name": "voutp_settled_0", "unit": "V", "expr": lane._mean("v(outp)", *SETTLED_ZERO_S)},
            {"name": "voutn_settled_1", "unit": "V", "expr": lane._mean("v(outn)", *SETTLED_ONE_S)},
        ]
    return out


_SOA_RE = re.compile(r"^(active|disabled)_(ds|gd|gs|bs_min|bs_max)_")


def build_request(candidate: str, state: str) -> dict:
    """The lane workflow's request for this candidate at the comparison set:
    its measurement definitions verbatim, with the SOA entries re-derived
    under the study's oxide classes and the study's additions appended."""
    devs = all_devices(candidate)
    req = lane.build_request(state, devs)
    req["netlist"] = f"body-{candidate}.spice"
    req["exclude"] = exclusions(comparison_set())
    tstop = lane.ACTIVE_STOP if state == "active" else lane.DISABLED_STOP
    req["measurements"] = [m for m in req["measurements"] if not _SOA_RE.match(m["name"])]
    req["measurements"] += soa_measurements(devs, state, 0.0, tstop)
    req["measurements"] += study_measurements(state, devs)
    return req


def request_path(candidate: str, state: str) -> Path:
    return EXP_DIR / f"{candidate}.{state}.request.json"


def write() -> list[Path]:
    written = []
    files = candidate_files()
    for candidate, texts in files.items():
        for name, text in texts.items():
            path = CANDIDATES_DIR / candidate / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.read_text() != text if path.exists() else True:
                path.write_text(text)
            written.append(path)
    for candidate in CANDIDATES:
        body_path = EXP_DIR / f"body-{candidate}.spice"
        body_path.write_text(body(candidate))
        written.append(body_path)
        try:
            build_request(candidate, "active")
        except FileNotFoundError:
            print(f"[{candidate}] netlist missing: run `netlist` first, then `write` again")
            continue
        for state in STATES:
            path = request_path(candidate, state)
            path.write_text(json.dumps(build_request(candidate, state), indent=1) + "\n")
            written.append(path)
    return written


def netlist() -> int:
    """Derive every candidate cell's netlist with ``klt netlist`` (never raw
    xschem). ``current`` is the adopted design, so its cells are freshness-
    checked against ``design/`` instead of being rewritten."""
    failed = 0
    for candidate in CANDIDATES:
        for cell, out in CELLS:
            if candidate == CURRENT:
                sch, sp, rc, extra = (REPO / "design" / cell / f"{cell}.sch", REPO / "design" / cell / out,
                                      REPO / "design" / "xschemrc", ["--check"])
            else:
                base = CANDIDATES_DIR / candidate
                sch, sp, rc, extra = base / f"{cell}.sch", base / out, base / "xschemrc", []
            cmd = ["klt", "netlist", str(sch), "-o", str(sp), "--rcfile", str(rc), "--block", "--erc",
                   "--relative-paths", "--pdk", "sky130A", "--backend", "local", *extra]
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            status = "ok" if proc.returncode == 0 else f"FAILED ({proc.returncode})"
            print(f"[{candidate}] {cell}: {status}", flush=True)
            if proc.returncode != 0:
                failed += 1
                print(proc.stdout[-2000:], proc.stderr[-2000:], flush=True)
    return 1 if failed else 0


def portable_request(request: str | None) -> str | None:
    """Checkout-independent identity of a committed request. klt clients (and
    bundles already recorded) name it by the submitting checkout's absolute
    path; every request lives in ``REQUEST_DIR``, so its file name suffices."""
    return f"{REQUEST_DIR}/{Path(request).name}" if request else request


def portable_sets(sets: list[dict]) -> list[dict]:
    """``run.json``'s batch sets with every member's request made portable."""
    return [{**s, "members": [{**m, "request": portable_request(m.get("request"))} for m in s["members"]]}
            for s in sets]


# ---- submit -----------------------------------------------------------------
def submit(members: list[tuple[str, str]] | None = None, bundle_id: str | None = None,
           in_flight: int = 4) -> int:
    """Reserve a bundle and run the ten requests as one batch set. A re-run
    of the members a set could not launch (``batch_no_capacity`` past the
    whole wait) names the reserved bundle and the members; it lands beside
    the first set as ``batch-<n>`` and reuses the reservation's run.json."""
    order = members if members is not None else [(c, s) for c in CANDIDATES for s in STATES]
    requests = [str(request_path(c, s)) for c, s in order]
    if bundle_id:
        bundle = EXP_DIR / harness_report.EVIDENCE_DIR / bundle_id
        run = json.loads((bundle / "run.json").read_text())
        unfinished = (bundle / harness_report.INCOMPLETE_MARKER).exists() or missing_members(bundle)
        if "record_id" not in run or not unfinished:
            raise SystemExit(f"{bundle_id} is not a reserved, unfinished bundle")
        taken = {d.name for d in bundle.iterdir() if d.is_dir()}
        n = 1
        while f"batch-{n}" in taken:
            n += 1
    else:
        pdk = find_pdk(REPO / "sim")
        started = dt.datetime.now(dt.timezone.utc)
        git = harness_report.git_provenance(REPO)
        record_id, bundle = harness_report.reserve_record_id(REPO, EXP_DIR, started, git)
        run: dict = {"record_id": record_id, "started_utc": started.isoformat(), "git": git,
                     "author": getpass.getuser(), "comparison_set": comparison_set(),
                     "pdk": pdk.provenance(), "candidates": {}, "sets": []}
        for candidate in CANDIDATES:
            run["candidates"][candidate] = {
                "devices": all_devices(candidate),
                "requests": {state: hashlib.sha256(request_path(candidate, state).read_bytes()).hexdigest()
                             for state in STATES},
                "inputs": {str(p.relative_to(REPO)): hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in candidate_inputs(candidate)},
            }
        n = 0
    run_path = bundle / "run.json"
    run_path.write_text(json.dumps(run, indent=1) + "\n")
    out = bundle / (f"batch-{n}" if n else "batch")
    out.mkdir()
    # A validation failure can precede the client manifest. Keep the attempted
    # members and reserve this attempt number across a fresh checkout.
    (out / "requests.txt").write_text("".join(f"{portable_request(path)}\n" for path in requests))
    cmd = ["klt", "sim", "--batch-set", *requests, "--max-in-flight", str(in_flight), "--backend", "batch",
           "--wait-for-capacity", CAPACITY_WAIT_S, "--format", "json", "-o", str(out)]
    print(" ".join(cmd), flush=True)
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    (bundle / f"klt-stderr-{out.name}.txt").write_text(proc.stderr)
    (bundle / "klt-stdout.json").write_text(proc.stdout)
    summary = slim_envelope(bundle, out)
    run["sets"].append({"dir": out.name, "klt_exit": proc.returncode, "members": summary.get("members", []),
                        "stderr": f"klt-stderr-{out.name}.txt", "max_in_flight": in_flight})
    run_path.write_text(json.dumps(run, indent=1) + "\n")
    # A member the fleet accepted but could not launch leaves a pending job
    # that keeps holding a reservation: withdraw it (the error text says to).
    for member in summary.get("members", []):
        if member.get("status") == "error" and member.get("job_id"):
            subprocess.run(["klt", "sim", str(REPO / member["request"]), "--cancel", member["job_id"]],
                           capture_output=True, text=True, check=False)
    run_path.write_text(json.dumps(run, indent=1) + "\n")
    print(f"klt exit {proc.returncode}; tail of stderr:", proc.stderr[-3000:], flush=True)
    if proc.returncode not in (0, 3, 4):
        harness_report.mark_incomplete(bundle, f"klt sim --batch-set exited {proc.returncode}")
        print(f"INCOMPLETE bundle kept for diagnosis: {bundle}")
        return 1
    print(f"bundle: {bundle}\nnext: python3 sim/tmds_outstage_study.py record {run['record_id']}")
    return 0 if not missing_members(bundle) else 1


def reconcile_sets(bundle: Path, recorded: list[dict]) -> list[dict]:
    """One entry per batch attempt directory under the bundle, rebuilt from
    what the directory holds (its client summary or manifest, else the member
    report), so a set the client did not finish is still on record."""
    sets = []
    for out in sorted((d for d in bundle.iterdir() if d.is_dir() and d.name.startswith("batch")), key=_batch_order):
        members = []
        for name, key in (("set-manifest.json", "requests"), ("set-summary.json", "members")):
            if (out / name).is_file():
                doc = json.loads((out / name).read_text())
                for m in doc.get(key, []):
                    members.append({"request": portable_request(m.get("request")), "status": m.get("status"),
                                    "job_id": m.get("job_id"), "job_ids": m.get("job_ids"),
                                    "error_code": m.get("error_code")})
                break
        if not members:
            for path in sorted(out.glob("*/report.json")):
                remote = (json.loads(path.read_text()).get("environment") or {}).get("remote") or {}
                name = path.parent.name.removesuffix(".request")
                members.append({"request": portable_request(f"{name}.request.json"),
                                "status": "collected", "job_id": remote.get("job_id"),
                                "job_ids": remote.get("job_ids")})
        request_list = out / "requests.txt"
        if not members and request_list.is_file():
            members = [{"request": path, "status": "requested", "job_id": None}
                       for path in request_list.read_text().splitlines()]
        statuses = {m.get("status") for m in members}
        klt_exit = next((r.get("klt_exit") for r in recorded if r.get("dir") == out.name), None)
        if klt_exit is None:
            klt_exit = None if statuses & {"running", "pending", "requested"} else (4 if "error" in statuses else 3)
        stderr = f"klt-stderr-{out.name}.txt" if (bundle / f"klt-stderr-{out.name}.txt").is_file() else None
        sets.append({"dir": out.name, "klt_exit": klt_exit, "members": members, "stderr": stderr,
                     "max_in_flight": next((r.get("max_in_flight") for r in recorded
                                            if r.get("dir") == out.name), None)})
    return sets


def _status_counts(members: list[dict]) -> str:
    counts: dict[str, int] = {}
    for m in members:
        counts[str(m.get("status"))] = counts.get(str(m.get("status")), 0) + 1
    return ", ".join(f"{n} {status}" for status, n in sorted(counts.items()))


def _batch_order(out: Path) -> tuple:
    name = out.name
    return (0, 0) if name == "batch" else (1, int(name.split("-")[1]))


def missing_members(bundle: Path) -> list[tuple[str, str]]:
    return [(c, s) for c in CANDIDATES for s in STATES if (c, s) not in _reports(bundle)]


def _member_name(request: str | None) -> str:
    return Path(request or "").name.replace(".request.json", "")


REFUSED, UNLAUNCHED, UNSUBMITTED, PENDING = (
    "launch refused (`batch_no_capacity`)", "submitted, not launched, no refusal in the retained log",
    "client error before a fleet job ID was recorded", "pending when the client stopped (no job id)")


def member_history(bundle: Path, sets: list[dict], name: str) -> list[tuple[str, str, str | None]]:
    """``(attempt, outcome, job id)`` for every attempt that lists the member,
    from its recorded status and that attempt's log; no cause is assumed."""
    history = []
    for s in sets:
        log = bundle / f"klt-stderr-{s['dir']}.txt"
        for m in s["members"]:
            if _member_name(m.get("request")) != name:
                continue
            job, status = m.get("job_id"), m.get("status")
            refused = job and log.is_file() and any(
                job in line and "launch refused [batch_no_capacity]" in line
                for line in log.read_text().splitlines())
            if refused:
                outcome = REFUSED
            elif status == "requested":
                outcome = "listed in the batch request, no member result"
            elif status == "pending" and not job:
                outcome = PENDING
            elif status == "error":
                outcome = UNLAUNCHED if job else UNSUBMITTED
            else:
                outcome = f"status `{status}`, no report"
            history.append((s["dir"], outcome, job))
    return history


def slim_envelope(bundle: Path, out: Path) -> dict:
    """The batch-set client prints one aggregate envelope that repeats every
    member report. Keep only its per-member facts (status, job ids, report
    path) as ``<out>/set-summary.json``; the member ``report.json`` files are
    the evidence."""
    raw = bundle / "klt-stdout.json"
    summary: dict = {"members": []}
    try:
        envelope = json.loads(raw.read_text())
    except (OSError, ValueError):
        return summary
    for member in envelope.get("requests", []):
        kept = {k: member.get(k) for k in ("index", "request", "status", "job_id", "job_ids",
                                           "report", "error_code") if k in member}
        if member.get("error"):
            kept["error"] = member["error"]
        if "request" in kept:
            kept["request"] = portable_request(kept["request"])
        summary["members"].append(kept)
    summary["status"] = envelope.get("status")
    summary["refused_codes"] = envelope.get("refused_codes")
    (out / "set-summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    raw.unlink()
    return summary


# ---- record -----------------------------------------------------------------
def _reports(bundle: Path) -> dict[tuple[str, str], Path]:
    """report.json of every (candidate, state) under the bundle's batch sets,
    newest set first (a re-run of members a set could not launch wins)."""
    found = {}
    members = {f"{c}.{s}": (c, s) for c in CANDIDATES for s in STATES}
    for out in sorted((d for d in bundle.iterdir() if d.is_dir() and d.name.startswith("batch")),
                      key=_batch_order, reverse=True):
        for path in sorted(out.glob("*/report.json")):
            # Older batch clients strip only .json from the request filename.
            member = members.get(path.parent.name.removesuffix(".request"))
            if member and path.is_file():
                found.setdefault(member, path)
    return found


PINNED_PDK = json.loads((REPO / "sim" / "toolchain.json").read_text())["pdk_version"]


def pdk_stamp(report: dict) -> str | None:
    """The open_pdks revision the fleet worker executed against (the batch
    set cannot take ``--require-pdk-match``, so the record checks it)."""
    remote = (report.get("environment") or {}).get("remote") or {}
    return ((remote.get("worker_environment") or {}).get("pdk") or {}).get("stamp_text")


def check_grid(rows: list[dict], state: str, points) -> list[str]:
    """The 28 comparison points, each exactly once, in the right enable state,
    every measurement finite."""
    errors = []
    seen = {}
    for row in rows:
        p = row["params"]
        point = (row["process"], row["temp_c"], p.get("vdd"), p.get("avcc"))
        seen[point] = seen.get(point, 0) + 1
        if p.get("en", 1.0) != (1.0 if state == "active" else 0.0):
            errors.append(f"{row['corner_id']}: wrong enable state")
        if row["status"] not in ("pass", "fail"):
            errors.append(f"{row['corner_id']}: simulator status {row['status']}")
        for name, value in row["values"].items():
            if value is None or not math.isfinite(value):
                errors.append(f"{row['corner_id']}: no finite {name}")
    for point in points:
        if seen.get(point, 0) != 1:
            errors.append(f"{point}: {seen.get(point, 0)} rows")
    for point, count in seen.items():
        if point not in points:
            errors.append(f"unexpected {point}")
    return errors


def _extrema(rows, name, select=min):
    vals = [(r["values"][name], r["corner_id"]) for r in rows if name in r["values"]]
    return select(vals) if vals else (None, None)


def _fmt(value, digits=4):
    return lane._fmt(value, digits)


def _short(corner_id: str) -> str:
    """``ss/novdd/-40C/params:avcc=3.135,vdd=1.62`` -> ``ss/-40C/1.62V``."""
    head, _, params = corner_id.partition("/params:")
    parts = head.split("/")
    proc, temp = parts[0], parts[-1]
    vdd = dict(kv.split("=") for kv in params.split(","))["vdd"]
    return f"{proc}/{float(temp.rstrip('C')):g}C/{float(vdd):g}V"


def _dev_key(name: str) -> str:
    return lane._key(name)


def write_record(record_id: str, allow_partial: bool = False, supersedes: str | None = None) -> int:
    """Write the bundle's record. ``supersedes`` (the reason) writes a later
    ``<id>.r<n>.md`` beside the existing record(s) and leaves ``run.json`` as
    recorded."""
    bundle = EXP_DIR / harness_report.EVIDENCE_DIR / record_id
    out = EXP_DIR / harness_report.RECORDS_DIR / f"{record_id}.md"
    previous = None
    if supersedes is not None:
        previous, n = out, 1
        if not previous.is_file():
            print(f"error: nothing to supersede: {previous} is missing", file=sys.stderr)
            return 1
        while out.exists():
            previous, n = out, n + 1
            out = out.with_name(f"{record_id}.r{n}.md")
    if out.exists():
        print(f"error: {out} already exists; append-only evidence is never rewritten", file=sys.stderr)
        return 1
    run_path = bundle / "run.json"
    if not run_path.is_file():
        print(f"error: {run_path} is missing; run submit first", file=sys.stderr)
        return 1
    run = json.loads(run_path.read_text())
    points = [tuple(p) for p in run["comparison_set"]]
    reports = _reports(bundle)
    missing = missing_members(bundle)
    if missing and not allow_partial:
        print(f"error: no report for {missing} in {bundle}", file=sys.stderr)
        return 1
    if not reports:
        print(f"error: no report at all in {bundle}", file=sys.stderr)
        return 1
    run["sets"] = reconcile_sets(bundle, run.get("sets", []))
    if previous is None:
        run_path.write_text(json.dumps(run, indent=1) + "\n")
    if missing:
        print(f"PARTIAL record: {len(reports)} of {len(CANDIDATES) * len(STATES)} members ran; missing {missing}",
              file=sys.stderr)
    data = {}   # (cand, state) -> (report, rows)
    errors = []
    for (cand, state), path in reports.items():
        report = json.loads(path.read_text())
        rows = sorted(lane._corner_values(report), key=lane._row_sort_key)
        errors += [f"{cand}/{state}: {e}" for e in check_grid(rows, state, points)]
        req = json.loads(request_path(cand, state).read_bytes())
        recorded = run["candidates"][cand]["requests"][state]
        if hashlib.sha256(request_path(cand, state).read_bytes()).hexdigest() != recorded:
            errors.append(f"{cand}/{state}: request hash differs from run.json")
        if pdk_stamp(report) != PINNED_PDK:
            errors.append(f"{cand}/{state}: worker PDK stamp {pdk_stamp(report)!r} is not the pinned {PINNED_PDK!r}")
        data[(cand, state)] = (report, rows, req)
    if errors:
        print("evidence incomplete or inconsistent: " + "; ".join(errors[:20]), file=sys.stderr)
        return 1

    have = set(reports)
    histories = {f"{c}.{s}": member_history(bundle, run["sets"], f"{c}.{s}") for c, s in missing}
    lines = [f"# Output-stage comparison study · {out.stem}", ""]
    header = _header_lines(run, points, histories)
    header[0] = f"- **Record ID**: {out.stem}"
    if previous is not None:
        header.insert(1, f"- **Supersedes**: [{previous.stem}]({previous.name}): {supersedes}")
    lines += header
    lines += _pdk_lines()
    lines += _comparison_lines(data, points, have)
    lines += _verdict_lines(data, have)
    lines += _allowance_lines(data, have)
    lines += _per_corner_lines(data, points, have)
    lines += _provenance_lines(bundle, run, data, histories)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out, "x", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except FileExistsError:
        print(f"error: {out} already exists; append-only evidence is never rewritten", file=sys.stderr)
        return 1
    harness_report.finalize_bundle(bundle)
    print(f"wrote {out}")
    return 0


def _header_lines(run, points, histories=None) -> list[str]:
    if histories:
        groups: dict[str, list[str]] = {}
        for name, history in histories.items():
            outcomes = {outcome for _, outcome, _ in history}
            if REFUSED in outcomes:
                why = "refused at launch for capacity (`batch_no_capacity`) in at least one attempt"
            elif any(job for _, _, job in history):
                why = "submitted but never launched, with no refusal in the retained logs"
            else:
                why = "no fleet job ID recorded in any attempt"
            groups.setdefault(why, []).append(f"`{name}`")
        partial = (f"- **Completeness**: PARTIAL. {len(histories)} of {len(CANDIDATES) * len(STATES)} members did "
                   "not run. " + " ".join(f"{', '.join(names)}: {why}." for why, names in groups.items())
                   + " Per-attempt detail is in Provenance. No number in this record describes these members.")
    else:
        partial = "- **Completeness**: every candidate ran both states at all 28 corners."
    return [
        f"- **Record ID**: {run['record_id']}",
        "- **Status**: STUDY (evidence and a ranked recommendation; no candidate adopted, no limit changed)",
        "- **Ranked recommendation**: see the study decision on "
        "[issue #3](https://github.com/2AMLogic/sky130-tmds-tx/issues/3)."
        + (" The ranking is provisional while members are missing." if histories else ""),
        partial,
        "- **Scope**: output-stage comparison at the 28 comparison corners, both states, per the operator "
        "ruling of 2026-12-26 on #3. The adopted design (`design/`) and `spec/` are unchanged.",
        "- **Comparison set**: the 28 corners of the adopted design's active report with output-NFET "
        "`|V_BS|` > 0.5 V under the original screen "
        "([20261220-095727-a4cb028](../../tmds-lane-pvt/records/20261220-095727-a4cb028.md)); "
        "they include all 15 `VDD1V8` = 1.98 V points (5 processes x 3 temperatures).",
        f"- **Timestamp / author**: {run['started_utc']} / {run['author']}",
        "", "Comparison set (process / temperature / `VDD1V8` with `AVCC` zipped by index): "
        + ", ".join(f"`{p}/{t:g}C/{v:g}V`" for p, t, v, a in points), "",
    ]


def _pdk_lines() -> list[str]:
    return [
        "## PDK support for an isolated-well 5 V NFET", "",
        "The pinned PDK (`sim/toolchain.json`: open_pdks `f6eeac7d`) has **no** isolated-well 5 V NFET "
        "device. Citations, from the installed `sky130A`:", "",
        "- `libs.tech/xschem/sky130_fd_pr/` ships `nfet_g5v0d10v5.sym` (four pins `D G S B`, no well pin) "
        "and no `nfet_g5v0d10v5_iso`-like symbol; the only isolated NMOS symbol is `nfet_20v0_iso.sym` "
        "(five pins `D G S B sub`).",
        "- `libs.tech/combined/continuous/models_fet/sky130_fd_pr__nfet_g5v0d10v5.spice` defines "
        "`.subckt sky130_fd_pr__nfet_g5v0d10v5 d g s b` with no `sub` pin and no deep-N-well area; "
        "`sky130_fd_pr__nfet_20v0_iso.spice` defines `d g s b sub` with the deep-N-well diode "
        "(`xdDrnPsub`, area `adnw`).",
        "- `libs.ref/sky130_fd_pr/mag/` has no isolated `g5v0d10v5` layout; its only `*_iso` cells are "
        "`rf_nfet_20v0*_iso`.",
        "- The DRC decks do carry deep-N-well rules (`dnwell.2` width 3.0 um, `dnwell.3` spacing 6.3 um, "
        "`nwell.5`/`nwell.6`/`nwell.7` enclosure and separation; `libs.tech/klayout/drc/sky130A.lydrc` "
        "and `libs.tech/magic/sky130A.tech`), so the layer exists, but no 5 V device is characterised, "
        "modelled or laid out in it.",
        "",
        "Consequence: `iso5v` below is a **model-level what-if** (the 5 V NFET's body terminal tied to "
        "its source) and not a PDK-supported device; what it omits is the deep-N-well junction and its "
        "parasitics. `iso20v` is the PDK's only isolated-well NMOS and is supported end to end.",
        "",
    ]


def _comparison_lines(data, points, have) -> list[str]:
    lines = ["## Comparison at the 28 corners (both states)", "",
             "Signed `V_BS` extrema (V) of the pad devices, min and max over the set:", "",
             "| Candidate | State | Device | Min signed V_BS (at) | Max signed V_BS (at) |", "|---|---|---|---|---|"]
    for cand in CANDIDATES:
        for state in STATES:
            if (cand, state) not in have:
                continue
            rows = data[(cand, state)][1]
            for d in output_devices(cand):
                key = _dev_key(d["name"])
                lo, lo_c = _extrema(rows, f"{state}_bs_min_{key}", min)
                hi, hi_c = _extrema(rows, f"{state}_bs_max_{key}", max)
                lines.append(f"| {cand} | {state} | `{d['name']}` | {_fmt(lo)} (`{_short(lo_c)}`) | "
                             f"{_fmt(hi)} (`{_short(hi_c)}`) |")
    lines += ["", "Terminal peaks, settled swing, current, edges and skew (ranges over the 28 corners):", "",
              "| Candidate | State | Thin-oxide peak (V, device, at) | Thick-oxide peak (V, device, at) | "
              "Settled swing (Vpp) | Sink current (mA) | t_r / t_f diff (ps) | Skew (ps) |",
              "|---|---|---|---|---|---|---|---|"]
    for cand in CANDIDATES:
        devs = all_devices(cand)
        for state in STATES:
            if (cand, state) not in have:
                continue
            _, rows, _ = data[(cand, state)]
            thin_peak, thin_dev, thin_corner = _peak(rows, devs, "thin", state)
            thick_peak, thick_dev, thick_corner = _peak(rows, devs, "thick", state)
            cells = [f"{_fmt(thin_peak)} `{thin_dev}` @ `{_short(thin_corner)}`",
                     f"{_fmt(thick_peak)} `{thick_dev}` @ `{_short(thick_corner)}`"]
            if state == "active":
                cells += [_range(rows, "vdiff_settled"), _range(rows, "i_sink_settled_ma"),
                          f"{_range(rows, 'tr_diff_ps')} / {_range(rows, 'tf_diff_ps')}",
                          f"{_range(rows, 'skew_pr_nf_ps')} / {_range(rows, 'skew_pf_nr_ps')}"]
            else:
                cells += ["—", "—", "—", "—"]
            lines.append(f"| {cand} | {state} | " + " | ".join(cells) + " |")
    return lines


def _verdict_lines(data, have) -> list[str]:
    """Corners (of 28) meeting each existing limit, per candidate and state.
    The limits are the lane workflow's and proposed row S2's; none is new."""
    lines = ["", "## Verdict counts against the existing limits (corners of 28)", "",
             "| Candidate | State | Thick-oxide signed V_BS in [-5.5, 0] | Thin-oxide terminals <= 1.98 V | "
             "Settled swing 0.8-1.2 Vpp | Sink current 10-12 mA | t_r, t_f in 75-538.7 ps | Skew within +-202.0 ps |",
             "|---|---|---|---|---|---|---|---|"]
    for cand in CANDIDATES:
        devs = all_devices(cand)
        thick = [d for d in devs if oxide(d["model"]) == "thick"]
        thin = [d for d in devs if oxide(d["model"]) == "thin"]
        for state in STATES:
            if (cand, state) not in have:
                continue
            rows = data[(cand, state)][1]
            counts = []
            ok = lambda pred: sum(1 for r in rows if pred(r))  # noqa: E731
            counts.append(ok(lambda r: all(lane.THICK_VBS_MIN_V <= r["values"][f"{state}_bs_min_{_dev_key(d['name'])}"]
                                           and r["values"][f"{state}_bs_max_{_dev_key(d['name'])}"] <= lane.THICK_VBS_MAX_V
                                           for d in thick)))
            counts.append(ok(lambda r: all(r["values"][f"{state}_{t}_{_dev_key(d['name'])}"] <= lane.THIN_OXIDE_MAX_V
                                           for d in thin for t in ("ds", "gd", "gs"))))
            if state == "active":
                counts.append(ok(lambda r: lane.LIMITS["vdiff_pp"]["min"] <= r["values"]["vdiff_settled"]
                                 <= lane.LIMITS["vdiff_pp"]["max"]))
                counts.append(ok(lambda r: 10 <= r["values"]["i_sink_settled_ma"] <= 12))
                counts.append(ok(lambda r: all(lane.LIMITS[k]["min"] <= r["values"][k] <= lane.LIMITS[k]["max"]
                                               for k in ("tr_diff_ps", "tf_diff_ps"))))
                counts.append(ok(lambda r: all(lane.LIMITS[k]["min"] <= r["values"][k] <= lane.LIMITS[k]["max"]
                                               for k in ("skew_pr_nf_ps", "skew_pf_nr_ps"))))
            else:
                counts += ["—", "—", "—", "—"]
            lines.append(f"| {cand} | {state} | " + " | ".join(f"{c} / 28" for c in counts) + " |")
    lines += ["", "The V_BS column is proposed row S2's signed rule (body minus source); the thin-oxide column is "
              "S1's 1.98 V rating; the swing, current, edge and skew columns are the lane workflow's working "
              "targets. The settled swing is the mean differential level of the fixed-one preamble minus that of "
              f"the last three UIs of the longest zero run of the PRBS7 (UIs {ZERO_RUN_UI + ZERO_RUN_LEN - 3} to "
              f"{ZERO_RUN_UI + ZERO_RUN_LEN}).", ""]
    return lines


def _peak(rows, devs, ox, state):
    best = (None, None, None)
    for d in devs:
        if oxide(d["model"]) != ox:
            continue
        for tag in ("ds", "gd", "gs"):
            name = f"{state}_{tag}_{_dev_key(d['name'])}"
            for r in rows:
                v = r["values"].get(name)
                if v is not None and (best[0] is None or v > best[0]):
                    best = (v, f"{d['name']} {tag.upper()}", r["corner_id"])
    return best


def _range(rows, name):
    vals = [r["values"][name] for r in rows]
    return f"{min(vals):.4g}–{max(vals):.4g}"


def _allowance_lines(data, have) -> list[str]:
    lines = ["## Transient SOA allowance above 1.98 V that each candidate would need", "",
             "Peak thin-oxide terminal voltage above the 1.98 V rating, with the device, the state and "
             "the total time beyond the limit over the whole run (a request for a ruling; not applied):", "",
             f"(time is the total beyond {lane.THIN_OXIDE_MAX_V + OVER_DEADBAND_V:.3f} V over the whole run, "
             "so a terminal parked at the 1.98 V rail is not counted):", "",
             "| Candidate | State | Worst excess over 1.98 V (mV) | Device | at | Time beyond the rating (ps) | "
             "Devices beyond the rating |", "|---|---|---|---|---|---|---|"]
    for cand in CANDIDATES:
        devs = [d for d in all_devices(cand) if oxide(d["model"]) == "thin"]
        for state in STATES:
            if (cand, state) not in have:
                continue
            _, rows, _ = data[(cand, state)]
            worst = (None, None, None, None)
            beyond = set()
            for d in devs:
                for tag in ("ds", "gd", "gs"):
                    name = f"{state}_{tag}_{_dev_key(d['name'])}"
                    over = f"{state}_over_{tag}_{_dev_key(d['name'])}"
                    for r in rows:
                        v = r["values"][name]
                        if v > lane.THIN_OXIDE_MAX_V:
                            beyond.add(f"`{d['name']}` {tag.upper()}")
                        if worst[0] is None or v > worst[0]:
                            worst = (v, f"{d['name']} {tag.upper()}", r["corner_id"], r["values"][over])
            excess = None if worst[0] is None else (worst[0] - lane.THIN_OXIDE_MAX_V) * 1e3
            time_ps = None if worst[3] is None else worst[3] * 1e12
            lines.append(f"| {cand} | {state} | {_fmt(excess)} | `{worst[1]}` | `{_short(worst[2])}` | "
                         f"{_fmt(time_ps, 5)} | {', '.join(sorted(beyond)) or 'none'} |")
    return lines


def _per_corner_lines(data, points, have) -> list[str]:
    lines = ["", "## Per-corner results", "",
             "Active state unless marked; `V_BS` columns give min / max over the cell's pad devices.", ""]
    for cand in CANDIDATES:
        if (cand, "active") not in have:
            continue
        devs = all_devices(cand)
        out = output_devices(cand)
        _, rows, _ = data[(cand, "active")]
        drows = data[(cand, "disabled")][1] if (cand, "disabled") in have else []
        by_point = {(r["process"], r["temp_c"], r["params"]["vdd"], r["params"]["avcc"]): r for r in drows}
        lines += [f"### `{cand}` — {CANDIDATE_TITLE[cand]}", "",
                  "| Corner | V_BS min / max, active (V) | V_BS min / max, disabled (V) | Settled swing (Vpp) | "
                  "Sink current (mA) | t_r / t_f diff (ps) | Skew pr_nf / pf_nr (ps) | Thin-oxide peak, active / disabled (V) |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in rows:
            point = (r["process"], r["temp_c"], r["params"]["vdd"], r["params"]["avcc"])
            dr = by_point.get(point)
            v = r["values"]
            cells = [_vbs_cell(r, "active", out), _vbs_cell(dr, "disabled", out) if dr else "not run",
                     _fmt(v["vdiff_settled"]), _fmt(v["i_sink_settled_ma"]),
                     f"{_fmt(v['tr_diff_ps'])} / {_fmt(v['tf_diff_ps'])}",
                     f"{_fmt(v['skew_pr_nf_ps'])} / {_fmt(v['skew_pf_nr_ps'])}",
                     f"{_fmt(_peak([r], devs, 'thin', 'active')[0])} / "
                     + (_fmt(_peak([dr], devs, 'thin', 'disabled')[0]) if dr else "not run")]
            lines.append(f"| `{_short(r['corner_id'])}` | " + " | ".join(cells) + " |")
        lines.append("")
    return lines


def _vbs_cell(row, state, out):
    lo = min(row["values"][f"{state}_bs_min_{_dev_key(d['name'])}"] for d in out)
    hi = max(row["values"][f"{state}_bs_max_{_dev_key(d['name'])}"] for d in out)
    return f"{_fmt(lo)} / {_fmt(hi)}"


def _attempt_line(bundle: Path, s: dict) -> str:
    manifest = bundle / s["dir"] / "set-manifest.json"
    if manifest.is_file():
        kind = f"set of {len(json.loads(manifest.read_text())['requests'])}"
    elif s.get("max_in_flight"):
        kind = f"set of {len(s['members'])}, no client manifest"
    else:
        kind = "single request"
    if s.get("max_in_flight"):
        kind += f", max in flight {s['max_in_flight']}"
    end = (f"client stopped, members left {_status_counts(s['members'])}" if s["klt_exit"] is None
           else f"klt exit {s['klt_exit']}")
    return f"`{s['dir']}` ({kind}, {end})"


def _provenance_lines(bundle, run, data, histories) -> list[str]:
    lines = ["## Provenance", "",
             "- backend: `batch`, each attempt a `klt sim` batch submit with `--wait-for-capacity 600`; "
             "attempts: " + "; ".join(_attempt_line(bundle, s) for s in run.get("sets", [])),
             f"- PDK: `sky130A` `{run['pdk'].get('version')}` (submitting host); every worker's stamp is "
             f"checked against `sim/toolchain.json` (`{PINNED_PDK}`)",
             f"- submission HEAD `{run['git']['commit']}`, dirty: `{run['git']['dirty']}`", ""]
    lines += ["Members that ran:", ""]
    for (cand, state), (report, _, _) in sorted(data.items()):
        remote = (report.get("environment") or {}).get("remote") or {}
        jobs = remote.get("job_ids") or remote.get("job_id") or "n/a"
        lines.append(f"- `{cand}`/{state}: batch job `{jobs}`, {remote.get('instance_type') or 'n/a'}, "
                     f"{remote.get('elapsed_seconds') or 'n/a'} s; runner `{remote.get('runner_klt_version') or 'n/a'}`; "
                     f"worker PDK `{pdk_stamp(report)}`; request SHA-256 "
                     f"`{run['candidates'][cand]['requests'][state]}`")
    lines += ["", "Members with no result, attempt by attempt:", ""]
    for name, history in histories.items():
        grouped: dict[str, list[str]] = {}
        for attempt, outcome, job in history:
            grouped.setdefault(outcome, []).append(f"`{attempt}`" + (f" (job `{job}`)" if job else ""))
        lines.append(f"- `{name}`: " + ("; ".join(f"{o} in {', '.join(at)}" for o, at in grouped.items())
                                        or "listed by no attempt"))
    if not histories:
        lines.append("- none")
    lines += ["", "Circuit inputs (SHA-256, from the reports' netlist closure):", ""]
    for cand in CANDIDATES:
        done = [(cand, st) for st in STATES if (cand, st) in data]
        if not done:
            continue
        closure = data[done[0]][0]["environment"]["netlist_closure"]
        lines.append(f"- `{cand}`: " + "; ".join(f"`{item['path']}` `{item['sha256']}`" for item in closure))
    return lines


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "write":
        for p in write():
            print(f"wrote {p.relative_to(REPO)}")
        return 0
    if cmd == "netlist":
        return netlist()
    if cmd == "submit":
        return submit()
    if cmd == "rerun":
        members = [tuple(m.split(".")) for m in argv[3].split(",")]
        return submit(members, argv[2], int(argv[4]) if len(argv) > 4 else 2)
    if cmd == "record":
        why = argv[argv.index("--supersede") + 1] if "--supersede" in argv else None
        return write_record(argv[2], "--partial" in argv[3:], why)
    if cmd == "corners":
        for p in comparison_set():
            print(p)
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
