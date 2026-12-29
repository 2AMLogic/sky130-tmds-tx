"""Compare dynamic and library dividers. See sim/divider-pvt/README.md."""

import argparse
import bisect
import fcntl
import gzip
import hashlib
import itertools
import json
import math
import os
import shlex
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from harness import report
from harness.pdk import find_pdk

SIM = Path(__file__).resolve().parent
EXPERIMENT = SIM / "divider-pvt"
NOMINAL = 742.5  # MHz
FREQUENCIES = tuple(NOMINAL + 100 * i for i in range(-5, 13))
PULSE_PS = range(150, 651, 50)
DUTIES = (0.45, 0.5, 0.55)
DUTS = ("dynamic", "library")
RISE_PS, FALL_PS = 185, 105  # full linear ramps
WARMUP, OBSERVE = 6, 12  # input periods
CYCLES = WARMUP + OBSERVE + 1
GRIDS = {
    **{f"g45-{p}": ((p,), (-40, 27, 125), (1.62, 1.80, 1.98)) for p in ("tt", "ff", "ss", "fs", "sf")},
    "sta": (("ss",), (-40,), (1.60,)),
}
CELL_LIB = "libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice"


@dataclass(frozen=True)
class Trial:
    mhz: float
    duty: float
    first_ps: float  # first input rising 50% crossing

    @property
    def period(self):
        return 1e6 / self.mhz  # ps

    @property
    def window(self):
        start = self.first_ps + WARMUP * self.period
        return start, start + OBSERVE * self.period


def trials():
    """Each setting has its own reset, warm-up and observation window."""
    base_period = 1e6 / NOMINAL
    duties = set(DUTIES)
    for width in PULSE_PS:
        duties.update((width / base_period, 1 - width / base_period))
    settings = [(mhz, 0.5) for mhz in FREQUENCIES if mhz != NOMINAL]
    settings += [(NOMINAL, duty) for duty in sorted(duties)]
    result = []
    start = 1000.0
    for mhz, duty in settings:
        trial = Trial(mhz, duty, start)
        result.append(trial)
        start += CYCLES * trial.period + 2000
    return result


def clk_edges(trial):
    for cycle in range(CYCLES):
        rise = trial.first_ps + cycle * trial.period
        yield rise, "rise"
        yield rise + trial.duty * trial.period, "fall"


def pwl(name, initial, edges):
    previous = "{vdd}" if initial else "0"
    lines = [f"V{name} {name} 0 PWL(0 {previous}"]
    for at, polarity, slew in edges:
        level = "{vdd}" if polarity == "rise" else "0"
        lines.append(f"+ {at - slew / 2:.7f}p {previous} {at + slew / 2:.7f}p {level}")
        previous = level
    lines[-1] += ")"
    return "\n".join(lines)


def stimulus(schedule):
    clock, reset = [], []
    for i, trial in enumerate(schedule):
        clock.extend((at, edge, RISE_PS if edge == "rise" else FALL_PS) for at, edge in clk_edges(trial))
        if i:
            reset.append((trial.first_ps - 750, "rise", 20))
        # Release halfway through the second low phase (two reset clocks).
        reset.append((trial.first_ps + (1.5 + trial.duty / 2) * trial.period, "fall", 20))
    return (
        "* Generated clock and synchronous reset\n"
        + pwl("clk", 0, clock)
        + "\n"
        + pwl("rst", 1, reset)
        + "\n"
    )


def measurements(schedule):
    def crossings(name, node, rail, level, edge):
        return {
            "name": name,
            "crossings": {"signal": f"v({node})/v({rail})", "level": level, "edge": edge, "max": 10000},
        }

    result = [crossings("input_mid", "clk", "dynamic", 0.5, "either")]
    for dut in DUTS:
        result.append({"name": f"{dut}_rail", "unit": "V", "expr": f"mean(v({dut}))"})
        for suffix, level, edge in (("mid", 0.5, "either"), ("high", 0.9, "either"), ("low", 0.1, "either")):
            result.append(crossings(f"{dut}_{suffix}", "q" + dut, dut, level, edge))
        for t in schedule:
            if t.mhz == NOMINAL and t.duty in DUTIES:
                start, end = t.window
                name = f"{dut}_i{round(100 * t.duty)}"
                result.append(
                    {
                        "name": name,
                        "unit": "A",
                        "spice": f".meas tran {name} AVG i(v{dut}) FROM={start:.7f}p TO={end:.7f}p",
                    }
                )
    return result


def write_inputs(directory, grids):
    schedule = trials()
    last = schedule[-1]
    stop_ps = last.first_ps + CYCLES * last.period
    directory.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(EXPERIMENT / "body.spice", directory / "body.spice")
    (directory / "stimulus.spice").write_text(stimulus(schedule))
    for name, (process, temperature, vdd) in grids.items():
        request = {
            "netlist": "body.spice",
            "netlist_source": "schematic",
            "backend": "batch",
            "engine": "ngspice",
            "models": {
                "pdk": "sky130A",
                "lib": "libs.tech/combined/sky130.lib.spice",
                "param_file": CELL_LIB,
            },
            "corners": {"process": process, "temperature_c": temperature, "params": {"vdd": vdd}},
            "analysis": {"kind": "tran", "args": f"10p {stop_ps:.7f}p 0 10p"},
            "options": {
                "timeout_s": 300,
                "save_mode": "netlist",
                "ngspice_init": ["set num_threads=1", "set numdgt=13"],
            },
            "measurements": measurements(schedule),
        }
        (directory / f"{name}.json").write_text(json.dumps(request, indent=1) + "\n")


def events(measurement):
    series = measurement["crossings"]
    times, edges = series["times"], series["edges"]
    if series["truncated"] or len(times) != len(edges) or len(times) != measurement["value"]:
        raise ValueError(f"incomplete crossing series: {measurement['name']}")
    if not all(math.isfinite(t) for t in times) or any(a >= b for a, b in itertools.pairwise(times)):
        raise ValueError(f"invalid crossing times: {measurement['name']}")
    return [(time * 1e12, edge) for time, edge in zip(times, edges)]


def in_window(series, start, stop):
    return series[bisect.bisect_left(series, (start,)) : bisect.bisect_left(series, (stop,))]


def output_duty(trial, mid, high, low):
    """Return mean output duty (%) only when every observed cycle divides."""
    start, stop = trial.window
    edges = in_window(mid, start, stop)
    if len(edges) != OBSERVE:
        return None
    periods = []
    duties = []
    for i, (at, direction) in enumerate(edges):
        if not (start + i * trial.period <= at < start + (i + 1) * trial.period):
            return None  # skipped or extra input cycle
        if i + 1 < len(edges):
            next_at, next_direction = edges[i + 1]
            if direction == next_direction:
                return None
            rail = high if direction == "rise" else low
            changes = in_window(rail, at, (at + next_at) / 2)
            if not changes or changes[-1][1] != direction:
                return None  # outside the accepted logic level at the center of this lobe
        if i + 2 < len(edges):
            period = edges[i + 2][0] - at
            periods.append(period)
            if direction == "rise":
                duties.append(100 * (edges[i + 1][0] - at) / period)
    if any(abs(p / (2 * trial.period) - 1) > 0.02 for p in periods):
        return None
    return sum(duties) / len(duties)


def checked_rows(data, grid, backend, schedule):
    if data["status"] != "pass":
        raise ValueError(f"unfinished simulation report ({data['status']})")
    if data["environment"]["backend"]["resolved"] != backend:
        raise ValueError(f"expected a {backend} report")
    process, temperature, voltage = grid
    expected = set(itertools.product(process, temperature, voltage))
    rows = {}
    input_edges = [edge for trial in schedule for edge in clk_edges(trial)]
    for row in data["corners"]:
        key = row["process"], row["temperature_c"], row["params"]["vdd"]
        if key not in expected or key in rows or row["status"] != "pass" or row["engine_exit_code"] != 0:
            raise ValueError(f"unexpected, duplicate or incomplete corner: {key} ({row['status']})")
        metrics = {m["name"]: m for m in row["measurements"]}
        if any(m["status"] != "pass" for m in metrics.values()):
            raise ValueError(f"incomplete measurements at {key}")
        actual = events(metrics["input_mid"])
        if len(actual) != len(input_edges) or any(
            edge != want_edge or abs(at - want) > 2
            for (at, edge), (want, want_edge) in zip(actual, input_edges)
        ):
            raise ValueError(f"clock waveform differs from the scheduled input at {key}")
        readings = {}
        for dut in DUTS:
            if not math.isclose(metrics[f"{dut}_rail"]["value"], key[2], abs_tol=1e-6):
                raise ValueError(f"wrong measured VDD for {dut} at {key}")
            mid, high, low = (events(metrics[f"{dut}_{name}"]) for name in ("mid", "high", "low"))
            duties = {(t.mhz, t.duty): output_duty(t, mid, high, low) for t in schedule}
            power = [-1000 * key[2] * metrics[f"{dut}_i{round(d * 100)}"]["value"] for d in DUTIES]
            if not all(math.isfinite(p) for p in power):
                raise ValueError(f"invalid supply current for {dut} at {key}")
            readings[dut] = duties, power
        rows[key] = readings
    if rows.keys() != expected or data["corner_count"] != len(expected):
        raise ValueError(f"incomplete grid: missing {expected - rows.keys()}")
    return rows


def format_readings(duties, power):
    base = 1e6 / NOMINAL
    passed_freqs = [f for f in FREQUENCIES if duties[f, 0.5] is not None]
    highest = "none" if not passed_freqs else f"{max(passed_freqs):g}"
    if passed_freqs and max(passed_freqs) == FREQUENCIES[-1]:
        highest = "≥" + highest
    passed = [d for (f, d), result in duties.items() if f == NOMINAL and result is not None]
    widths = []
    for values in ([d * base for d in passed], [(1 - d) * base for d in passed]):
        if not values:
            widths.append("none")
        else:
            minimum = min(values)
            widths.append(("≤" if math.isclose(minimum, PULSE_PS.start) else "") + f"{minimum:.1f}")
    duty = ["FAIL" if duties[NOMINAL, d] is None else f"{duties[NOMINAL, d]:.2f}" for d in DUTIES]
    return [
        "PASS" if duties[NOMINAL, 0.5] is not None else "FAIL",
        highest,
        *widths,
        " / ".join(duty),
        " / ".join(f"{p:.4f}" for p in power),
    ]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(probe):
    pdk = find_pdk()
    pin = json.loads((SIM / "toolchain.json").read_text())["pdk_version"]
    if pdk.version != pin:
        raise ValueError(f"expected {pin}, found {pdk.version}")
    git = report.git_provenance(SIM.parent)
    record_id, bundle = report.reserve_record_id(SIM.parent, EXPERIMENT, git=git)
    print(f"Reserved {record_id}", flush=True)
    groups = {"probe": GRIDS["sta"]} if probe else GRIDS
    write_inputs(bundle, groups)
    source_files = [
        bundle / name for name in ("body.spice", "stimulus.spice", *(f"{g}.json" for g in groups))
    ]
    manifest = {
        "git": git,
        "pdk": pin,
        "cell_lib_sha256": sha(pdk.path / CELL_LIB),
        "backend": "local" if probe else "batch",
        "groups": groups,
        "inputs": {p.name: sha(p) for p in source_files},
    }
    (bundle / "run.json").write_text(json.dumps(manifest, indent=1) + "\n")
    return bundle


def read_bundle(bundle):
    manifest = json.loads((bundle / "run.json").read_text())
    for name, digest in manifest["inputs"].items():
        if sha(bundle / name) != digest:
            raise ValueError(f"input changed since submission: {name}")
    return manifest


def read_group(path, group, manifest):
    with gzip.open(path, "rt") as stream:
        data = json.load(stream)
    env = data["environment"]
    if env["netlist_sha256"] != manifest["inputs"]["body.spice"]:
        raise ValueError(f"{group}: report uses another bench")
    closure = {Path(item["path"]).name: item["sha256"] for item in env["netlist_closure"]}
    if closure.get("stimulus.spice") != manifest["inputs"]["stimulus.spice"]:
        raise ValueError(f"{group}: report uses another stimulus")
    if env["models_param_file_sha256"] != manifest["cell_lib_sha256"]:
        raise ValueError(f"{group}: standard-cell SPICE library differs")
    if manifest["backend"] == "batch":
        stamp = env["remote"]["worker_environment"]["pdk"]["stamp_text"]
        if stamp != manifest["pdk"]:
            raise ValueError(f"{group}: worker PDK {stamp} differs")
    return checked_rows(data, manifest["groups"][group], manifest["backend"], trials())


def run_groups(bundle):
    manifest = read_bundle(bundle)
    backend = manifest["backend"]
    for group in manifest["groups"]:
        dest = bundle / f"{group}.report.json.gz"
        if dest.exists():
            read_group(dest, group, manifest)
            continue
        command = [*shlex.split(os.environ.get("KLT", "klt")), "sim", f"{group}.json", "--backend", backend]
        if backend == "batch":
            command += ["--wait-for-capacity", "600", "--require-pdk-match"]
        # Keep interrupted or refused attempts for diagnosis. Only a validated
        # report gets the canonical name, so resume skips complete groups only.
        attempt = next(
            bundle / f"{group}.attempt-{n}"
            for n in itertools.count(1)
            if not (bundle / f"{group}.attempt-{n}").exists()
        )
        attempt.mkdir()
        pending = attempt / "report.json.gz"
        command += ["--format", "json", "--report-out", str(pending), "-o", str(attempt)]
        print(shlex.join(command), flush=True)
        with (attempt / "stderr.txt").open("w") as log:
            subprocess.run(command, cwd=bundle, stdout=subprocess.DEVNULL, stderr=log, check=True)
        read_group(pending, group, manifest)
        pending.rename(dest)


def render(bundle):
    manifest = read_bundle(bundle)
    local = manifest["backend"] == "local"
    expected = {"probe": GRIDS["sta"]} if local else GRIDS
    if manifest["groups"] != json.loads(json.dumps(expected)):
        raise ValueError("record does not cover its declared physical grid")
    title = "Single-corner divider debug probe" if local else "Divide-by-two characterization"
    lines = [
        f"# {title} · {bundle.name}",
        "",
        (
            f"Submission used commit `{manifest['git']['commit']}` (dirty: {manifest['git']['dirty']}) "
            f"and `{manifest['pdk']}`. [Archived inputs and reports](../corners/{bundle.name}/)"
        ),
        "",
        (
            "This is schematic-level transient simulation, without extracted devices or interconnect. "
            "The dynamic pass-gate and library dfxtp_1 dividers both use the PDK nor2_2 feedback gate of data lane 1. "
            "The five MOS process sections load typical R/C. Neither circuit uses an intentional on-chip "
            "resistor or capacitor. Device capacitances and the fixed external load enter the simulation."
        ),
        "",
        (
            "Both clocks see 0 Ω source impedance (ideal pin drive), 0 to the corner VDD (spec C5), and "
            f"{RISE_PS}/{FALL_PS} ps full linear rise/fall ({0.6 * RISE_PS:g}/{0.6 * FALL_PS:g} ps from 20% to 80%). "
            "These approximate the SS, −40 °C, 1.60 V buf_4 leaf driving 14.890 fF. Both Q pins see "
            "11.973469 fF external load (lane 1 SPEF wire plus TT buf_4.A) in addition to their feedback NOR. "
            "[Slew and load derivation](../README.md#bench-conditions)"
        ),
        "",
        (
            f"After {WARMUP} warm-up input periods (two with reset asserted), all {OBSERVE} input periods "
            "must each contain exactly one alternating 50% output crossing. Every complete output period "
            "of either polarity must be within 2% of twice the input period. Every complete high and low "
            "lobe must be at ≥90% or ≤10% of VDD, respectively, at its midpoint (spec C5). "
            "Duty is the mean high fraction of complete rising-edge periods. Power is mean DUT VDD "
            "power over the same window, including feedback and charging Q. The ideal clock and reset "
            "sources supply their own input-pin currents."
        ),
        "",
        (
            f"Frequency uses 50% input duty, {FREQUENCIES[0]:g} to {FREQUENCIES[-1]:g} MHz in 100 MHz steps. "
            "The highest passing sample is reported, with ≥ at the ceiling. The PASS/FAIL column is at "
            "742.5 MHz, 50% input duty. For the width search at 742.5 MHz, high and low are each shortened "
            "from half a period to 650, 600, …, 150 ps while holding period fixed. The nominal 45/50/55% "
            "points also count. Widths are the smallest passing samples at the input's 50% crossings, "
            "with ≤ at the floor. FAIL in a duty cell means division failed that trial."
        ),
        "",
    ]
    if local:
        lines += [
            "This local debug run covers only the extra STA point. G45 and the fleet comparison are pending.",
            "",
        ]
    for label, groups in (
        ("G45", [g for g in expected if g.startswith("g45-")]),
        ("Extra STA point (outside G45)", ["probe" if local else "sta"]),
    ):
        if not groups:
            continue
        lines += [
            f"## {label}",
            "",
            (
                "| Process | °C | VDD (V) | Divider | 742.5 MHz | Highest passing (MHz) | Min high (ps) | "
                "Min low (ps) | Output duty (%) at 45 / 50 / 55% | Power (mW) at 45 / 50 / 55% |"
            ),
            "|---|---:|---:|---|---|---:|---:|---:|---|---|",
        ]
        for group in groups:
            path = bundle / f"{group}.report.json.gz"
            rows = read_group(path, group, manifest)
            for (process, temp, vdd), readings in sorted(rows.items()):
                for dut in DUTS:
                    cells = [process, f"{temp:g}", f"{vdd:.2f}", dut, *format_readings(*readings[dut])]
                    lines.append("| " + " | ".join(cells) + " |")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("submit", help="start the G45 and extra-point fleet campaign")
    commands.add_parser("probe", help="run the one slow-corner local debug probe")
    for action in ("resume", "record", "render"):
        commands.add_parser(action).add_argument("record_id")
    args = parser.parse_args()
    if args.action in ("submit", "probe"):
        bundle = prepare(probe=args.action == "probe")
    else:
        bundle = EXPERIMENT / report.EVIDENCE_DIR / args.record_id
    if args.action == "render":
        print(render(bundle), end="")
        return
    with (bundle / report.INCOMPLETE_MARKER).open() as marker:
        fcntl.flock(marker, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if args.action != "record":
            run_groups(bundle)
        content = render(bundle)
        path = EXPERIMENT / report.RECORDS_DIR / f"{bundle.name}.md"
        path.parent.mkdir(exist_ok=True)
        with path.open("x") as record:
            record.write(content)
        report.finalize_bundle(bundle)
        print(f"Wrote {path.relative_to(SIM.parent)}")


if __name__ == "__main__":
    main()
