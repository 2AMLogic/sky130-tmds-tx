"""45-corner PVT evidence for the sky130 TMDS lane driver (issue #3).

The grid is a pair of ``klt sim`` requests (an *active* and a *disabled*
deck), each submitted to the batch fleet with ``--wait-for-capacity`` -- never
a local ``ngspice -b`` loop (host rule). This module owns what a reader needs
to reproduce or audit a record:

* the bit stimulus (PRBS7 followed by a clock pattern at 742.5 Mb/s), written
  as PWL sources whose logic high follows the swept ``vdd`` parameter;
* the two request documents, whose per-device SOA (``stress``) entries are
  generated from the derived schematic netlists so every device is covered;
* the append-only Markdown record rendered from the returned reports.

Usage (from the repository root)::

    python3 sim/tmds_lane_pvt.py write        # stimulus + both request files
    python3 sim/tmds_lane_pvt.py submit [superseded-id]  # reserve a bundle and run both grids
    python3 sim/tmds_lane_pvt.py record <id>  # render sim/tmds-lane-pvt/records/<id>.md

Supply pairing convention: ``vdd`` (1.8 V core) and ``avcc`` (3.3 V sink
termination supply) are zipped by index on ``corners.params`` -- low with
low, nominal with nominal, high with high -- so the matrix is 5 process x 3
temperature x 3 paired supply points = 45 corners, not a 135-point cross.
"""

from __future__ import annotations

from collections import Counter, defaultdict
import datetime as dt
import getpass
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Callable

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "sim"))

from harness import report as harness_report  # noqa: E402
from harness.pdk import find_pdk  # noqa: E402

EXP_DIR = REPO / "sim" / "tmds-lane-pvt"
STIMULUS = EXP_DIR / "stimulus.spice"
NETLISTS = (
    (REPO / "design" / "tmds_lane" / "tmds_lane.spice", "tmds_lane", "xdut"),
    (REPO / "design" / "bias_tail" / "bias_tail.spice", "bias_tail", "xbias"),
)
STATES = ("active", "disabled")
CAPACITY_WAIT_S = "600"
EXPECTED_DEVICES = 21  # 14 mux + 2 ENB inverter + 2 output + 2 tail + 1 reference

# ---- bit rate and timing windows (seconds) --------------------------------
BIT_RATE = 742.5e6
UI = 1.0 / BIT_RATE
PREAMBLE_UIS = 8
PRBS_BITS = 127
CLOCK_BITS = 64
TAIL_UIS = 8
STIMULUS_UIS = PREAMBLE_UIS + PRBS_BITS + CLOCK_BITS + TAIL_UIS
ACTIVE_STOP = (STIMULUS_UIS + 3) * UI
DISABLED_STOP = 60e-9  # includes both data polarities and transitions on both mux inputs
EYE_FROM_UI = PREAMBLE_UIS + 2          # start inside the PRBS7
EYE_UIS = PRBS_BITS - 4
# Edge windows sit inside the clock pattern: a rising edge lands on every odd
# UI of the pattern, a falling edge on every even UI.
CLOCK_FIRST_UI = PREAMBLE_UIS + PRBS_BITS
EDGE_T1_UI = CLOCK_FIRST_UI + 6
EDGE_T2_UI = CLOCK_FIRST_UI + CLOCK_BITS - 2
EDGE_COUNT = (EDGE_T2_UI - EDGE_T1_UI) // 2
SOURCE_EDGE_S = 50e-12                  # logic-source ramp, centred on the UI edge

PROCESS = ["tt", "ff", "ss", "fs", "sf"]
TEMPERATURES_C = [-40.0, 27.0, 125.0]
VDD_V = [1.62, 1.80, 1.98]
AVCC_V = [3.135, 3.30, 3.465]

# Working targets (README draft table and issue #3). ``spec/`` has no ratified
# spec yet; a mismatch against a later spec is recorded, never fixed here.
THIN_OXIDE_MAX_V = 1.98
THICK_GATE_MAX_V = 5.5
THICK_DRAIN_MAX_V = 10.5
THICK_VBS_MIN_V = -5.5  # signed model-validity interval for nfet_g5v0d10v5
THICK_VBS_MAX_V = 0.0
SKEW_MAX_PS = 0.15 * UI * 1e12
EDGE_MAX_PS = 0.40 * UI * 1e12
LIMITS = {
    # Whole-transient excursion screen; the settled swing target remains open.
    "vdiff_pp": {"min": 0.80, "max": 1.20},
    "tr_diff_ps": {"min": 75.0, "max": EDGE_MAX_PS},
    "tf_diff_ps": {"min": 75.0, "max": EDGE_MAX_PS},
    "skew_pr_nf_ps": {"min": -SKEW_MAX_PS, "max": SKEW_MAX_PS},
    "skew_pf_nr_ps": {"min": -SKEW_MAX_PS, "max": SKEW_MAX_PS},
}
SPEC_ROWS = (
    ("vdiff_pp", "V", "Differential transient excursion, max minus min"),
    ("tr_diff_ps", "ps", "Differential 20 %–80 % rise time, whole-run extrema references"),
    ("tf_diff_ps", "ps", "Differential 80 %–20 % fall time, whole-run extrema references"),
    ("skew_pr_nf_ps", "ps", "Intra-pair skew: OUTP 50 % rise crossing minus OUTN 50 % fall crossing"),
    ("skew_pf_nr_ps", "ps", "Intra-pair skew: OUTP 50 % fall crossing minus OUTN 50 % rise crossing"),
)
DATA_ROWS = (
    ("tr_p_ps", "ps", "OUTP rise time, 20 %-80 %, mean of 28 clock-pattern edges"),
    ("tf_p_ps", "ps", "OUTP fall time, 20 %-80 %, mean of 28 clock-pattern edges"),
    ("tr_n_ps", "ps", "OUTN rise time, 20 %-80 %, mean of 28 clock-pattern edges"),
    ("tf_n_ps", "ps", "OUTN fall time, 20 %-80 %, mean of 28 clock-pattern edges"),
    ("i_sink_settled_ma", "mA", "Sink current in the fixed-one preamble, 2–8 ns"),
    ("eye", "V", "Eye height at the best sampling phase, PRBS7 fold"),
    ("eye_w", "ps", "Eye width at the decision level, PRBS7 fold"),
    ("i_vdd", "mA", "VDD1V8 supply current, active, averaged over the eye window"),
    ("i_avcc", "mA", "AVCC termination-supply current (the tail current), active"),
    ("i_iref", "mA", "IREF reference current"),
    ("i_vdd_off", "nA", "VDD1V8 supply current, disabled"),
    ("i_avcc_off", "nA", "AVCC termination-supply current, disabled"),
    ("v_outp_off", "V", "OUTP voltage, disabled (open drain, pulled up by the sink)"),
    ("v_outn_off", "V", "OUTN voltage, disabled"),
)


# ---- stimulus --------------------------------------------------------------
def prbs7(n: int, seed: int = 0x7F) -> list[int]:
    """First ``n`` bits of the x^7 + x^6 + 1 PRBS, MSB-first from ``seed``."""
    state, out = seed, []
    for _ in range(n):
        out.append((state >> 6) & 1)
        feedback = ((state >> 6) ^ (state >> 5)) & 1
        state = ((state << 1) | feedback) & 0x7F
    return out


def bit_sequence() -> list[int]:
    """UI-indexed lane bits: preamble of ones, PRBS7, a 1010.. clock pattern, ones."""
    bits = [1] * PREAMBLE_UIS
    bits += prbs7(PRBS_BITS)
    bits += [1 - k % 2 for k in range(CLOCK_BITS)]      # 1 0 1 0 .., rises on odd UIs
    bits += [1] * TAIL_UIS
    assert len(bits) == STIMULUS_UIS
    return bits


def _pwl(changes: list[tuple[float, int]]) -> str:
    """PWL card body from (time, level) step points with centred 50 ps ramps."""
    points = [0.0, changes[0][1]]
    for t, level in changes[1:]:
        if level != points[-1]:
            points += [t - SOURCE_EDGE_S / 2, points[-1], t + SOURCE_EDGE_S / 2, level]
    text = " ".join(f"{v:.13g}" if i % 2 == 0 else ("{vdd}" if v else "0")
                    for i, v in enumerate(points))
    return f"PWL({text})"


LAUNCH_DELAY_S = 150e-12               # launching flop clk-to-q at the serializer boundary


def launch_changes(bits: list[int] | None = None):
    """(d0, d1) change lists ``(time, bit)`` as the serializer launches them.

    ``rtl/tmds_serializer.v`` registers both ``ser[0]`` (D0) and ``ser[1]``
    (D1) on the rising edge of ``clk_half`` only, so both lanes change one
    clk-to-q after each rising clock edge. D0 is selected while the clock is
    high, so it changes just as the mux selects it; D1 changes while the mux
    has deselected it and is stable a UI before its own selection. The lane
    has no retiming stage between these pins and the mux (see design/README.md).
    """
    bits = bit_sequence() if bits is None else bits
    half = len(bits) // 2
    d0 = [(2 * j * UI + LAUNCH_DELAY_S, bits[2 * j]) for j in range(half)]
    d1 = [(2 * j * UI + LAUNCH_DELAY_S, bits[2 * j + 1]) for j in range(half)]
    return d0, d1


def write_stimulus(path: Path = STIMULUS) -> Path:
    """Half-rate lanes launched exactly as the serializer RTL launches them
    (both on the rising ``clk_half`` edge, see :func:`launch_changes`)."""
    bits = bit_sequence()
    half = len(bits) // 2
    d0, d1 = launch_changes(bits)
    clk = [((k * UI, 1 - k % 2)) for k in range(2 * half)]
    lines = [
        "* tmds-lane-pvt digital stimulus -- GENERATED by sim/tmds_lane_pvt.py, do not edit",
        f"* 742.5 Mb/s, UI = {UI * 1e9:.13g} ns; half-rate lanes d0 (even bits) and d1 (odd bits);",
        "* clk high on the first UI of each half cycle (d0 selected), low on the second (d1).",
        "* d0 and d1 are both launched a flop clk-to-q after each rising clk edge, as rtl/tmds_serializer.v registers them.",
        "* 8 ones, then PRBS7 (x^7 + x^6 + 1, 127 bits), then a 1010.. clock pattern, then 8 ones.",
        "* Logic high is the swept core supply parameter vdd.",
    ]
    for name, seq in (("d0", d0), ("d1", d1)):
        lines.append(f"V{name} {name} 0 {_pwl(seq)}")
        lines.append(f"V{name}b {name}b 0 {_pwl([(t, 1 - v) for t, v in seq])}")
    lines.append(f"Vclk clk 0 {_pwl(clk)}")
    lines.append(f"Vclkb clkb 0 {_pwl([(t, 1 - v) for t, v in clk])}")
    path.write_text("\n".join(lines) + "\n")
    return path


# ---- devices and SOA entries ----------------------------------------------
_DEVICE_RE = re.compile(
    r"^(x\w+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)(?:\s+(\S+))?\s+sky130_fd_pr__(\w+)", re.IGNORECASE
)


def devices(netlist: Path, top: str, prefix: str) -> list[dict]:
    """Every device under ``top`` in a klt-derived block netlist, with the
    hierarchical node names ngspice gives them below ``prefix``. Terminals
    wired to a subcircuit port resolve to the parent's net, as ngspice does.
    A device with a fifth terminal (the isolated NMOS) also carries ``sub``."""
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
                dev = {"name": f"{path}.{name}".lower(), "model": model,
                       "d": node(d), "g": node(g), "s": node(s), "b": node(b)}
                if sub is not None:
                    dev["sub"] = node(sub)
                out.append(dev)
        for tokens in cards.get(cell, []):
            if tokens[0].lower().startswith("x") and not _DEVICE_RE.match(" ".join(tokens)):
                inst, actuals, child = tokens[0], tokens[1:-1], tokens[-1]
                child_local = {f.lower(): node(a) for f, a in zip(ports[child], actuals)}
                walk(child, f"{path}.{inst}".lower(), child_local)

    header = next(l.split() for l in netlist.read_text().splitlines()
                  if l.strip().startswith(f".subckt {top} "))
    externals = {"tmds_lane": ("d0", "d0b", "d1", "d1b", "clk", "clkb", "en", "vbias",
                               "outp", "outn", "vdd1v8", "vss"),
                 "bias_tail": ("vbias", "vss")}[top]
    if len(externals) != len(header) - 2:
        raise SystemExit(f"{netlist}: port list changed; update devices()")
    walk(top, prefix, {formal.lower(): net for formal, net in zip(header[2:], externals)})
    return out


def oxide(model: str) -> str:
    return "thick" if "g5v0d10v5" in model else "thin"


def _key(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", text).strip("_")


def soa_measurements(devs: list[dict], state: str, t_from: float, t_to: float,
                     classify: Callable[[str], str] = oxide) -> list[dict]:
    """One ``stress`` entry per device terminal pair, graded against the
    device's rating, plus signed body bias extrema for each thick NMOS.
    ``classify`` maps a model name to ``"thick"`` or ``"thin"``."""
    entries = []
    for d in devs:
        thick = classify(d["model"]) == "thick"
        drain_max = THICK_DRAIN_MAX_V if thick else THIN_OXIDE_MAX_V
        gate_max = THICK_GATE_MAX_V if thick else THIN_OXIDE_MAX_V
        pairs = [("ds", d["d"], d["s"], drain_max), ("gd", d["g"], d["d"], gate_max),
                 ("gs", d["g"], d["s"], gate_max)]
        if thick:
            vbs = f"v({d['b']}) - v({d['s']})"
            for tag, expr, limits in (("bs_min", "vecmin", {"min": THICK_VBS_MIN_V}),
                                      ("bs_max", "vecmax", {"max": THICK_VBS_MAX_V})):
                entries.append({"name": f"{state}_{tag}_{_key(d['name'])}", "unit": "V",
                                "expr": f"{expr}({vbs})", "limits": limits})
        for tag, a, b, limit in pairs:
            entries.append({
                "name": f"{state}_{tag}_{_key(d['name'])}",
                "unit": "V",
                "limits": {"max": limit},
                "stress": {"a": a, "b": b, "from": t_from, "to": t_to},
            })
    return entries


# ---- request documents -----------------------------------------------------
def _window(t1: float, t2: float) -> str:
    return f"(time gt {t1:.13g})*(time lt {t2:.13g})"


def _mean(expr: str, t1: float, t2: float) -> str:
    """ngspice: window mean of ``expr`` on the linearized grid."""
    w = _window(t1, t2)
    return f"mean(({expr})*{w})/mean({w})"


def build_request(state: str, devs: list[dict],
                  classify: Callable[[str], str] = oxide) -> dict:
    active = state == "active"
    tstop = ACTIVE_STOP if active else DISABLED_STOP
    e1, e2 = EYE_FROM_UI * UI, (EYE_FROM_UI + EYE_UIS) * UI
    d1, d2 = 2e-9, tstop
    params: dict[str, list[float]] = {"vdd": VDD_V, "avcc": AVCC_V}
    if not active:
        params["en"] = [0.0, 0.0, 0.0]
    measurements: list[dict] = []
    if active:
        t1, t2 = EDGE_T1_UI * UI, EDGE_T2_UI * UI
        w = _window(t1, t2)
        phase = f"((time - {t1:.13g})/{2 * UI:.13g} - floor((time - {t1:.13g})/{2 * UI:.13g}))"
        odd = f"{w}*({phase} lt 0.5)"
        even = f"{w}*({phase} ge 0.5)"
        measurements += [
            {"name": "vhi_p", "unit": "V", "expr": "vecmax(v(outp))"},
            {"name": "vlo_p", "unit": "V", "expr": "vecmin(v(outp))"},
            {"name": "vhi_n", "unit": "V", "expr": "vecmax(v(outn))"},
            {"name": "vlo_n", "unit": "V", "expr": "vecmin(v(outn))"},
            {"name": "vdiff_pp", "unit": "V",
             "expr": "vecmax(v(outp) - v(outn)) - vecmin(v(outp) - v(outn))",
             "limits": LIMITS["vdiff_pp"]},
        ]
        for leg, signal in (("p", "v(outp)"), ("n", "v(outn)"), ("diff", "(v(outp) - v(outn))")):
            lo, hi = f"vlo_{leg}", f"vhi_{leg}"
            if leg == "diff":
                measurements += [{"name": lo, "unit": "V", "expr": f"vecmin({signal})"},
                                 {"name": hi, "unit": "V", "expr": f"vecmax({signal})"}]
            l20, l80, l50 = (f"{lo} + {f}*({hi} - {lo})" for f in (0.2, 0.8, 0.5))
            band = f"({signal} gt {l20})*({signal} lt {l80})"
            for direction, op in (("r", "gt"), ("f", "lt")):
                name = f"t{direction}_{leg}_ps"
                measure = {"name": name, "unit": "ps",
                           "expr": f"mean({band}*(deriv({signal}) {op} 0)*{w})*{tstop:.13g}/{EDGE_COUNT}*1e12"}
                if leg == "diff":
                    measure["limits"] = LIMITS[name]
                measurements.append(measure)
            if leg == "diff":
                continue
            rise, fall = ("r", "f") if leg == "p" else ("f", "r")
            op = "lt" if rise == "r" else "gt"
            op_f = "gt" if rise == "r" else "lt"
            measurements += [
                {"name": f"t{leg}50_{rise}", "unit": "ps",
                 "expr": f"mean((v(out{leg}) {op} {l50})*{odd})*{tstop:.13g}/{EDGE_COUNT}*1e12"},
                {"name": f"t{leg}50_{fall}", "unit": "ps",
                 "expr": f"mean((v(out{leg}) {op_f} {l50})*{even})*{tstop:.13g}/{EDGE_COUNT}*1e12"},
            ]
        measurements += [
            {"name": "i_sink_settled_ma", "unit": "mA",
             "expr": _mean("(2*v(avcc) - v(outp) - v(outn))*20", 2e-9, 8e-9)},
            {"name": "skew_pr_nf_ps", "unit": "ps", "limits": LIMITS["skew_pr_nf_ps"],
             "expr": "tp50_r - tn50_f"},
            {"name": "skew_pf_nr_ps", "unit": "ps", "limits": LIMITS["skew_pf_nr_ps"],
             "expr": "tp50_f - tn50_r"},
            {"name": "eye", "unit": "V",
             "eye": {"signal": "v(outp) - v(outn)", "ui": UI, "uis": EYE_UIS, "from": e1,
                     "metric": "height"}},
            {"name": "eye_w", "unit": "s",
             "eye": {"signal": "v(outp) - v(outn)", "ui": UI, "uis": EYE_UIS, "from": e1,
                     "metric": "width"}},
        ]
    else:
        measurements += [
            {"name": "v_outp_off", "unit": "V", "expr": _mean("v(outp)", d1, d2)},
            {"name": "v_outn_off", "unit": "V", "expr": _mean("v(outn)", d1, d2)},
        ]
    window = (e1, e2) if active else (d1, d2)
    measurements += [
        {"name": "e_vdd", "unit": "J",
         "energy": {"source": "vvdd1v8", "voltage": "v(vdd1v8)", "from": window[0], "to": window[1]}},
        {"name": "e_avcc", "unit": "J",
         "energy": {"source": "vavcc", "voltage": "v(avcc)", "from": window[0], "to": window[1]}},
        {"name": "i_iref", "unit": "A", "expr": _mean("viref#branch", *window)},
    ]
    measurements += soa_measurements(devs, state, 0.0, tstop, classify)
    return {
        "netlist": "body.spice",
        "netlist_source": "schematic",
        "engine": "ngspice",
        "backend": "batch",
        "models": {"pdk": "sky130A", "lib": "libs.tech/combined/sky130.lib.spice"},
        "corners": {"process": PROCESS, "temperature_c": TEMPERATURES_C, "params": params},
        "analysis": {"kind": "tran", "args": f"5p {tstop:.13g}", "linearize": True},
        "measurements": measurements,
        "options": {"timeout_s": 600, "ngspice_init": ["set numdgt=10"]},
    }


def all_devices() -> list[dict]:
    devs: list[dict] = []
    for netlist, top, prefix in NETLISTS:
        devs += devices(netlist, top, prefix)
    if len(devs) != EXPECTED_DEVICES:
        raise SystemExit(f"expected {EXPECTED_DEVICES} devices in the derived netlists, found {len(devs)}")
    return devs


def write_requests() -> list[Path]:
    devs = all_devices()
    write_stimulus()
    paths = []
    for state in STATES:
        path = EXP_DIR / f"request-{state}.json"
        path.write_text(json.dumps(build_request(state, devs), indent=1) + "\n")
        paths.append(path)
    return paths


# ---- submit ----------------------------------------------------------------
def submit(supersedes: str | None = None) -> int:
    if supersedes and not (EXP_DIR / harness_report.RECORDS_DIR / f"{supersedes}.md").is_file():
        raise SystemExit(f"unknown record to supersede: {supersedes}")
    pdk = find_pdk(REPO / "sim")
    started = dt.datetime.now(dt.timezone.utc)
    git = harness_report.git_provenance(REPO)
    record_id, bundle = harness_report.reserve_record_id(REPO, EXP_DIR, started, git)
    summary: dict = {"record_id": record_id, "started_utc": started.isoformat(),
                     "git": git, "author": getpass.getuser(), "supersedes": supersedes,
                     "devices": all_devices(), "states": {}, "pdk": pdk.provenance()}
    run_path = bundle / "run.json"
    run_path.write_text(json.dumps(summary, indent=1) + "\n")
    failed = []
    for state in STATES:
        request = EXP_DIR / f"request-{state}.json"
        out = bundle / state
        out.mkdir()
        shutil.copy2(request, out / "request.json")
        cmd = ["klt", "sim", str(request), "--backend", "batch", "--wait-for-capacity",
               CAPACITY_WAIT_S, "--require-pdk-match", "--format", "json",
               "--report-out", str(out / "report.json"), "-o", str(out / "artifacts")]
        print(f"[{state}] klt sim --backend batch --wait-for-capacity {CAPACITY_WAIT_S}", flush=True)
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        (out / "klt-stderr.txt").write_text(proc.stderr)
        report_path = out / "report.json"
        entry = {"klt_exit": proc.returncode, "status": "no-report"}
        if proc.returncode in (0, 3, 4) and report_path.is_file():
            report = json.loads(report_path.read_text())
            entry.update(status=report.get("status"), corner_count=report.get("corner_count"),
                         request_sha256=hashlib.sha256((out / "request.json").read_bytes()).hexdigest(),
                         netlist_closure=report["environment"]["netlist_closure"])
        else:
            failed.append(state)
            print(proc.stderr[-2000:], file=sys.stderr)
        summary["states"][state] = entry
        print(f"[{state}] klt exit {proc.returncode}, report status {entry['status']}", flush=True)
        run_path.write_text(json.dumps(summary, indent=1) + "\n")
    if failed:
        harness_report.mark_incomplete(bundle, f"klt sim returned no report for: {', '.join(failed)}")
        print(f"INCOMPLETE bundle kept for diagnosis: {bundle}")
        return 1
    print(f"bundle: {bundle}\nnext: python3 sim/tmds_lane_pvt.py record {record_id}")
    return 0


# ---- record ----------------------------------------------------------------
def _corner_values(report: dict) -> list[dict]:
    rows = []
    for corner in report.get("corners", []):
        values = {m["name"]: m.get("value") for m in corner.get("measurements", [])}
        eye = next((m["eye"] for m in corner.get("measurements", []) if "eye" in m), None)
        rows.append({
            "corner_id": corner.get("corner_id"), "process": corner.get("process"),
            "temp_c": corner.get("temperature_c"), "params": corner.get("params") or {},
            "status": corner.get("status"), "values": values,
            "eye_width_s": (eye or {}).get("width"), "eye_phase_s": (eye or {}).get("best_phase"),
        })
    return rows


def _fmt(value, digits=4) -> str:
    if value is None:
        return "n/a"
    if isinstance(value, (int, float)):
        return f"{value:.{digits}g}"
    return str(value)


def _scaled(row: dict, name: str):
    """Data rows that are derived from raw measurements (currents, eye width)."""
    v = row["values"]
    p = row["params"]
    window = row["current_window"]
    if name == "eye_w":
        return None if row["eye_width_s"] is None else row["eye_width_s"] * 1e12
    if name == "i_vdd":
        return v["e_vdd"] / (window * p["vdd"]) * 1e3
    if name == "i_avcc":
        return v["e_avcc"] / (window * p["avcc"]) * 1e3
    if name == "i_iref":
        return v["i_iref"] * 1e3
    if name == "i_vdd_off":
        return v["e_vdd"] / (window * p["vdd"]) * 1e9
    if name == "i_avcc_off":
        return v["e_avcc"] / (window * p["avcc"]) * 1e9
    return v.get(name)


def _row_sort_key(row: dict) -> tuple:
    order = {name: i for i, name in enumerate(PROCESS)}
    temps = {t: i for i, t in enumerate(TEMPERATURES_C)}
    supplies = {v: i for i, v in enumerate(VDD_V)}
    p = row["params"]
    return (order.get(row["process"], 9), temps.get(row["temp_c"], 9), supplies.get(p.get("vdd"), 9))


def grid_errors(rows: list[dict], state: str) -> list[str]:
    expected = {(p, t, v, a) for p in PROCESS for t in TEMPERATURES_C for v, a in zip(VDD_V, AVCC_V)}
    seen = Counter()
    errors = []
    for row in rows:
        params = row["params"]
        point = (row["process"], row["temp_c"], params.get("vdd"), params.get("avcc"))
        seen[point] += 1
        if params.get("en", 1.0) != (1.0 if state == "active" else 0.0):
            errors.append(f"{row['corner_id']}: wrong enable state")
    for point in sorted(expected - seen.keys()):
        errors.append(f"missing {point}")
    for point, count in seen.items():
        if point not in expected:
            errors.append(f"unexpected {point}")
        if count > 1:
            errors.append(f"duplicate {point} ({count} rows)")
    return errors


def limit_violations(rows, measurements):
    groups = defaultdict(list)
    for m in measurements:
        limits = m.get("limits")
        if not limits:
            continue
        low, high = limits.get("min", -math.inf), limits.get("max", math.inf)
        for row in rows:
            value = row["values"][m["name"]]
            outside = max(low - value, value - high)
            if outside > 0:
                groups[m["name"]].append((outside, value, row["corner_id"]))
    return groups


def write_record(record_id: str) -> int:
    bundle = EXP_DIR / harness_report.EVIDENCE_DIR / record_id
    out = EXP_DIR / harness_report.RECORDS_DIR / f"{record_id}.md"
    if out.exists():
        print(f"error: {out} already exists; append-only evidence is never rewritten", file=sys.stderr)
        return 1
    run_path = bundle / "run.json"
    if not run_path.is_file():
        print(f"error: {run_path} is missing; run submit first", file=sys.stderr)
        return 1
    run = json.loads(run_path.read_text())
    reports, requests, state_rows = {}, {}, {}
    failures = {}
    for state in STATES:
        request_path = bundle / state / "request.json"
        report_path = bundle / state / "report.json"
        if not (report_path.is_file() and request_path.is_file()):
            print(f"error: missing {state} request or report in {bundle}", file=sys.stderr)
            return 1
        requests[state] = json.loads(request_path.read_bytes())
        report = reports[state] = json.loads(report_path.read_text())
        rows = state_rows[state] = sorted(_corner_values(report), key=_row_sort_key)
        errors = grid_errors(rows, state)
        measures = requests[state]["measurements"]
        energy = next(m["energy"] for m in measures if m["name"] == "e_vdd")
        for row in rows:
            row["current_window"] = energy["to"] - energy["from"]
            if row["status"] not in ("pass", "fail"):
                errors.append(f"{row['corner_id']}: simulator status {row['status']}")
            for m in measures:
                value = row["values"].get(m["name"])
                if value is None or not math.isfinite(value):
                    errors.append(f"{row['corner_id']}: no finite {m['name']}")
        identity = run["states"][state]
        if hashlib.sha256(request_path.read_bytes()).hexdigest() != identity["request_sha256"]:
            errors.append("request hash differs from run.json")
        if report["environment"]["netlist_closure"] != identity["netlist_closure"]:
            errors.append("netlist inputs differ from run.json")
        if errors:
            print(f"{state} evidence incomplete or inconsistent: " + ", ".join(errors), file=sys.stderr)
            return 1
        failures.update(limit_violations(rows, measures))
    if run["states"]["active"]["netlist_closure"] != run["states"]["disabled"]["netlist_closure"]:
        print("error: active and disabled simulations used different circuit inputs", file=sys.stderr)
        return 1
    active, disabled = state_rows["active"], state_rows["disabled"]
    devs = run["devices"]
    nominal = next(r for r in active if r["process"] == "tt" and r["temp_c"] == 27
                   and (r["params"]["vdd"], r["params"]["avcc"]) == (1.80, 3.30))
    settled = nominal["values"]["i_sink_settled_ma"]
    current_pass = 10 <= settled <= 12
    all_pass = current_pass and not failures and all(r["status"] == "pass" for rows in state_rows.values() for r in rows)
    status = "pass" if all_pass else "fail"

    def extrema(name, rows):
        vals = [(_scaled(r, name), r["corner_id"]) for r in rows]
        lo, hi = min(vals), max(vals)
        return {"min": lo[0], "min_at": lo[1], "max": hi[0], "max_at": hi[1]}

    env = reports["active"].get("environment", {})
    remote = env.get("remote") or {}
    remote_off = (reports["disabled"].get("environment") or {}).get("remote") or {}

    def _job(block: dict) -> str:
        return str(block.get("job_id") or block.get("job_ids") or "n/a")

    lines = [f"# tmds-lane-pvt -- {record_id}", "",
             f"- **Record ID**: {record_id}",
             f"- **Status**: {status.upper()}",
             "- **Claim**: Schematic-level 45-corner PVT evidence for the sky130 TMDS lane driver "
             "(`design/tmds_lane`): differential swing, 20 %-80 % rise/fall, intra-pair skew, eye "
             "opening, active and shutdown supply currents, and per-device SOA in the active and "
             "disabled states, against the working targets of the README draft table and issue #3 "
             "(`spec/` has no ratified spec yet). Deterministic corners only: no mismatch or Monte "
             "Carlo, no passive spread (none used), no layout parasitics. The IREF reference is an "
             "ideal testbench source standing in for the system bias generator; the sink's 50 ohm "
             "pull-ups to AVCC and the 1.5 pF pad load are testbench elements.",
             f"- **Corner matrix run**: 45 points = process {', '.join(PROCESS)} x temperature "
             f"{', '.join(f'{t:g}' for t in TEMPERATURES_C)} C x paired supply "
             f"VDD1V8 {', '.join(f'{v:g}' for v in VDD_V)} V with AVCC "
             f"{', '.join(f'{v:g}' for v in AVCC_V)} V (zipped by index: low/low, nominal/nominal, "
             "high/high); full matrix, no subset",
             f"- **Result**: all 45 physical corners completed in each state. "
             f"{sum(map(len, failures.values()))} measurement limit violations. "
             f"Nominal current target {'met' if current_pass else 'missed'}. "
             "Settled differential and single-ended swing targets remain open on #3.",
             f"- **Timestamp / author**: {run['started_utc']} / {run['author']}",
             f"- **Supersedes**: {run.get('supersedes') or '(none)'}", "",
             "## Provenance", "",
             f"- backend: `batch` (`klt sim --wait-for-capacity {CAPACITY_WAIT_S} --require-pdk-match`); "
             f"batch job ids: active `{_job(remote)}`, disabled `{_job(remote_off)}`",
             f"- klt (submitting host): `{remote.get('client_klt_version') or remote.get('klt_version') or 'n/a'}`; "
             f"fleet runner: `{remote.get('runner_klt_version') or 'n/a'}`; instance "
             f"`{remote.get('instance_type') or 'n/a'}`",
             f"- PDK: `sky130A` `{run['pdk'].get('version')}` (open_pdks)",
             f"- submission HEAD `{run['git']['commit']}`, dirty: `{run['git']['dirty']}`",
             *(f"- {state} request SHA-256: `{run['states'][state]['request_sha256']}`" for state in STATES),
             *(f"- {state} input `{item['path']}`: `{item['sha256']}`" for state in STATES
               for item in run["states"][state]["netlist_closure"]),
             "- evidence: `sim/tmds-lane-pvt/corners/" + record_id + "/` (`active/`, `disabled/`: "
             "request.json, report.json, klt-stderr.txt)", "",
             "## Method", "",
             f"- Stimulus: 742.5 Mb/s (UI = {UI * 1e12:.4f} ps), half-rate d0/d1 from PRBS7 "
             f"(x^7 + x^6 + 1) then a 1010.. clock pattern; `tran` 5 ps step, linearized before the "
             "integral measurements.",
             f"- Differential transient excursion: `max(v(outp) - v(outn)) - min(...)` over the whole run. "
             "The screen includes overshoot and undershoot. The 0.8–1.2 Vpp settled differential "
             "and 0.4–0.6 V single-ended swing targets require settled terminated levels for both bit polarities.",
             "- Rise/fall: 20 %-80 % of the whole-run differential minimum/maximum (each pin uses its "
             "own whole-run extrema for diagnosis), integrated over the clock "
             f"pattern window (UI {EDGE_T1_UI}..{EDGE_T2_UI}, {EDGE_COUNT} edges per direction), "
             "reported as the mean edge.",
             "- Skew: the 50 % crossing time of OUTP's rise minus OUTN's fall (and fall minus rise) "
             "within the same UI, mean over the clock-pattern edges. Each pin's 50 % reference "
             "is the midpoint of its whole-run minimum and maximum.",
             f"- Eye: `klt sim` phase fold over {EYE_UIS} PRBS7 UIs of `v(outp) - v(outn)` at the best "
             "sampling phase (height) and at the decision level (width).",
             "- Currents: source energy divided by rail voltage and the recorded integration window. "
             "The fixed-bit sink current is measured across the two 50 ohm terminations at 2–8 ns.",
             "- SOA: peak absolute DS, GD and GS across the full transient. For each output NFET, "
             "the signed extrema of V(body) − V(source) are also checked against the published "
             "SPICE model interval of −5.5 to 0 V.", "",
             "## Working-target screens (active)", "",
             "| Measurement | Unit | Limit | Min | at | Max | at | Verdict |", "|---|---|---|---|---|---|---|---|"]
    for name, unit, desc in SPEC_ROWS:
        ex = extrema(name, active)
        low, high = LIMITS[name]["min"], LIMITS[name]["max"]
        bad = failures.get(name, [])
        verdict = f"FAIL in {len(bad)} corner(s)" if bad else "pass, 45/45"
        if name == "vdiff_pp":
            verdict += " (transient excursion screen only; settled swing open)"
        lines.append(f"| `{name}` ({desc}) | {unit} | {low:.6g} .. {high:.6g} | "
                     f"{_fmt(ex['min'])} | `{ex['min_at']}` | {_fmt(ex['max'])} | `{ex['max_at']}` | "
                     f"{verdict} |")
    lines += ["", f"At TT, 27 °C and 1.80/3.30 V the fixed-bit sink draws {_fmt(settled)} mA "
              f"against the 10–12 mA nominal target ({'PASS' if current_pass else 'FAIL'}). "
              f"The PRBS-window average is {_fmt(_scaled(nominal, 'i_avcc'))} mA.",
              "", "## Engineering data", "",
              "| Measurement | State | Unit | Min | at | Max | at |", "|---|---|---|---|---|---|---|"]
    for name, unit, desc in DATA_ROWS:
        state = "disabled" if name.endswith("_off") else "active"
        rows = disabled if state == "disabled" else active
        ex = extrema(name, rows)
        lines.append(f"| `{name}` ({desc}) | {state} | {unit} | {_fmt(ex['min'])} | `{ex['min_at']}` | "
                     f"{_fmt(ex['max'])} | `{ex['max_at']}` |")
    lines += ["", "## SOA summary (worst over 45 corners)", "",
              "| Oxide | Terminal | Limit (V) | Active max | at | Disabled max | at |", "|---|---|---|---|---|---|---|"]
    for ox in ("thin", "thick"):
        for tag, cap in (("ds", THICK_DRAIN_MAX_V), ("gd", THICK_GATE_MAX_V), ("gs", THICK_GATE_MAX_V)):
            cells = []
            for state, rows in state_rows.items():
                peak, device, corner = max((r["values"][f"{state}_{tag}_{_key(d['name'])}"],
                                            d["name"], r["corner_id"])
                                           for d in devs if oxide(d["model"]) == ox for r in rows)
                cells.extend((_fmt(peak), f"`{device}` @ `{corner}`"))
            lines.append(f"| {ox} | V_{tag.upper()} | {cap if ox == 'thick' else THIN_OXIDE_MAX_V} | "
                         + " | ".join(cells) + " |")
    lines += ["", "## Per-device SOA (V, extrema over 45 corners)", "",
              "| Device | Oxide | State | Peak abs DS | Peak abs GD | Peak abs GS | Min signed BS | Max signed BS |",
              "|---|---|---|---|---|---|---|---|"]
    for d in devs:
        for state, rows in state_rows.items():
            cells = []
            for tag in ("ds", "gd", "gs", "bs_min", "bs_max"):
                name = f"{state}_{tag}_{_key(d['name'])}"
                values = [r["values"][name] for r in rows if name in r["values"]]
                select = min if tag == "bs_min" else max
                cells.append(_fmt(select(values)) if values else "—")
            lines.append(f"| `{d['name']}` | {oxide(d['model'])} | {state} | " + " | ".join(cells) + " |")
    lines += ["", "## Per-corner results (active)", "",
              "| Corner | Process | T (C) | VDD1V8 | AVCC | Status | vdiff_pp (V) | tr_diff (ps) | tf_diff (ps) | "
              "skew_pr_nf (ps) | skew_pf_nr (ps) | eye (V) | eye_w (ps) | "
              "i_vdd (mA) | i_avcc (mA) |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in active:
        p = r["params"]
        cells = [_fmt(_scaled(r, n)) for n in ("vdiff_pp", "tr_diff_ps", "tf_diff_ps",
                                                "skew_pr_nf_ps", "skew_pf_nr_ps", "eye", "eye_w",
                                                "i_vdd", "i_avcc")]
        lines.append(f"| `{r['corner_id']}` | {r['process']} | {r['temp_c']:g} | {p.get('vdd'):g} | "
                     f"{p.get('avcc'):g} | {r['status']} | " + " | ".join(cells) + " |")
    lines += ["", "## Per-corner results (disabled)", "",
              "| Corner | Status | v_outp_off (V) | v_outn_off (V) | i_vdd_off (nA) | i_avcc_off (nA) |",
              "|---|---|---|---|---|---|"]
    for r in disabled:
        cells = [_fmt(_scaled(r, n)) for n in ("v_outp_off", "v_outn_off", "i_vdd_off", "i_avcc_off")]
        lines.append(f"| `{r['corner_id']}` | {r['status']} | " + " | ".join(cells) + " |")
    if failures:
        lines += ["", "## Limit violations (largest excursion beyond a bound)", "",
                  "| Check | Bound | Corners | Worst value | Excursion | at |", "|---|---|---|---|---|---|"]
        for state in STATES:
            for m in requests[state]["measurements"]:
                items = failures.get(m["name"])
                if not items:
                    continue
                distance, value, corner = max(items)
                bounds = ", ".join(f"{side} {v:.6g}" for side, v in m["limits"].items())
                lines.append(f"| `{m['name']}` | {bounds} {m['unit']} | {len(items)} | {_fmt(value)} | "
                             f"{_fmt(distance)} | `{corner}` |")
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(out, "x", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    except FileExistsError:
        print(f"error: {out} already exists; append-only evidence is never rewritten", file=sys.stderr)
        return 1
    harness_report.finalize_bundle(bundle)
    print(f"wrote {out.relative_to(REPO)} ({status})")
    return 0 if status == "pass" else 1


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "write":
        for p in write_requests():
            print(f"wrote {p.relative_to(REPO)}")
        return 0
    if cmd == "submit":
        return submit(argv[2] if len(argv) > 2 else None)
    if cmd == "record":
        return write_record(argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
