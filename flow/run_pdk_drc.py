#!/usr/bin/env python3
"""Run the sky130A PDK's own KLayout DRC and density decks on the committed GDS.

    KLT="uvx --from <klt_install> klt" python3 flow/run_pdk_drc.py OUTDIR

A second result beside klt's curated deck (flow/run_flow.py's `drc` stage).
OUTDIR must not exist: each run is a new record under layout/pdk-drc/records/,
and an earlier one is never overwritten. Needs the pinned klt, the standalone
`klayout` application and a sky130A install. Each deck's record includes its
isolated control GDS, klt report, log and report database. summary.json
records the deck digests, switches and violation count of every rule.

Exit codes: 0 both decks found nothing and both planted errors were caught;
1 violations on the committed layout, or a control did not fire; 2 could not run.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "layout"))
import toolchain_pin  # noqa: E402

TOP = "tmds_tx_digital"
GDS = f"layout/{TOP}.gds"
CATEGORIES = {
    "mr": REPO_ROOT / "flow/drc-pdk-rule-categories.txt",
    "density": REPO_ROOT / "flow/drc-pdk-density-categories.txt",
}
#: Every rule group of sky130A_mr.drc on. `sram_exclude` stays false: true would
#: remove geometry from the check.
MR_VARS = {
    "feol": "true",
    "beol": "true",
    "offgrid": "true",
    "seal": "true",
    "floating_met": "true",
    "sram_exclude": "false",
    "thr": "2",
    "top_cell": TOP,
}
DECKS = {"mr": "sky130A_mr.drc", "density": "met_min_ca_density.lydrc"}


class ControlFailed(RuntimeError):
    """The known-bad fixture did not fire a required category."""


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def klt(args: list[str], env: dict[str, str], success: tuple[int, ...] = (0,)) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [*toolchain_pin.klt_command(), *args],
        cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False,
    )
    if result.returncode in success:
        return result
    try:
        error = json.loads(result.stderr)["error"]
    except (ValueError, KeyError):
        error = {}
    if error.get("code") == "negative_control_failed":
        raise ControlFailed(error["message"])
    raise RuntimeError(f"klt {args[0]} exited {result.returncode}: {(result.stdout + result.stderr)[-1500:]}")


def database_counts(path: Path) -> dict[str, int]:
    """Violation count of every category of a KLayout report database, zeros included."""
    root = ET.parse(path).getroot()
    counts = {c.findtext("name"): 0 for c in root.find("categories").iter("category")}
    for item in root.find("items").iter("item"):
        name = item.findtext("category").strip("'")
        counts[name] = counts.get(name, 0) + 1
    return counts


def density_ratios(log: str, rules: list[str]) -> dict[str, float]:
    """Require a finite measurement on the layout itself for every density rule."""
    ratios = {
        layer: float(value) for layer, value in re.findall(r"^(\w+)_ca_density is (\S+)$", log, re.M)
    }
    for rule in rules:
        layer = rule.partition(".")[0]
        if not math.isfinite(ratios.get(layer, math.nan)):
            raise RuntimeError(f"{rule}: missing or non-finite clear-area measurement")
    return ratios


def run_deck(name: str, layout: str, out: Path, env: dict[str, str]) -> dict:
    deck = Path(env["PDK_ROOT"]) / "sky130A/libs.tech/klayout/drc" / DECKS[name]
    variables = MR_VARS if name == "mr" else {"top_cell": TOP}
    rules = CATEGORIES[name].read_text(encoding="utf-8").splitlines()
    control_rules = ["m1.2"] if name == "mr" else rules
    fixture = out / f"{name}-control.gds"
    subprocess.run(
        [env.get("KLT_KLAYOUT_BINARY", "klayout"), "-b", "-r", "flow/plant_drc_error.py",
         "-rd", f"out={fixture}", "-rd", f"kind={name}"],
        cwd=REPO_ROOT, env=env, check=True,
    )
    args = [
        "drc", layout, "--engine", "klayout", "--pdk", "sky130A", "--deck-file", str(deck),
        "--top", TOP, "--keep-deck-artifacts", str(out / name), "--portable-paths",
        "--negative-control", str(fixture), "--negative-control-categories", ",".join(control_rules),
        "--expect-rule-categories-file", str(CATEGORIES[name]),
        "--format", "json", "-o", str(out / f"{name}.json"),
    ]
    for key, value in variables.items():
        args += ["--deck-var", f"{key}={value}"]
    # 0 = clean, 3 = violations. Unknown coverage (4) cannot substantiate zeros.
    code = klt(args, env, success=(0, 3)).returncode
    report = json.loads((out / f"{name}.json").read_text(encoding="utf-8"))
    counts = database_counts(out / name / "report.lyrdb")
    # klt's exact-set assertion names the finding-only categories absent from
    # this database that actually fired on the control with the same options.
    for rule in report["coverage_assertion"].get("proven_by_negative_control", []):
        counts.setdefault(rule, 0)
    if sum(counts.values()) != report["violation_count"]:
        raise RuntimeError(f"{name}: report database and klt report disagree on the violation count")
    log = (out / name / "deck-stdout.log").read_text(encoding="utf-8")
    for artifact in ("report.lyrdb", "deck-stdout.log"):
        source = out / name / artifact
        (out / name / f"{artifact}.gz").write_bytes(gzip.compress(source.read_bytes(), mtime=0))
        source.unlink()
    row = {
        "deck": DECKS[name],
        "deck_sha256": sha256(deck),
        "deck_vars": variables,
        "rule_categories_sha256": sha256(CATEGORIES[name]),
        "negative_control": report["negative_control"],
        "control_sha256": sha256(fixture),
        "input_sha256": sha256(REPO_ROOT / layout),
        "klt_exit": code,
        "status": report["status"],
        "violation_count": report["violation_count"],
        "rule_counts": dict(sorted(counts.items())),
    }
    if name == "density":
        row["clear_area_ratio"] = density_ratios(log, rules)
    print(f"{name}: {row['status']}, {row['violation_count']} violations over {len(counts)} rules", flush=True)
    return row


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    out = Path(sys.argv[1]).resolve()
    pin, identity, problems = toolchain_pin.verify()
    if problems:
        print(toolchain_pin.format_problems(pin, problems), file=sys.stderr)
        return 2
    env = {**os.environ, "PDK": "sky130A"}
    if not env.get("PDK_ROOT"):
        found = json.loads(klt(["pdk", "find", "--pdk", "sky130A", "--format", "json"], env).stdout)
        env["PDK_ROOT"] = found["root"]
    out.mkdir(parents=True)
    klayout = env.get("KLT_KLAYOUT_BINARY", "klayout")
    summary = {
        "klt_commit": identity["git_commit"],
        "klayout_application": subprocess.run(
            [klayout, "-v"], capture_output=True, text=True, check=True
        ).stdout.strip(),
        "pdk_sources": (Path(env["PDK_ROOT"]) / "sky130A/SOURCES").read_text(encoding="utf-8").split("\n")[0],
        "layout": GDS,
        "runs": {},
    }
    for name in DECKS:
        summary["runs"][name] = run_deck(name, GDS, out, env)
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0 if all(run["status"] == "clean" for run in summary["runs"].values()) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ControlFailed as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print(f"cannot run the PDK decks: {exc}", file=sys.stderr)
        sys.exit(2)
