#!/usr/bin/env python3
"""Run the sky130A PDK's own KLayout DRC and density decks on the committed GDS.

    KLT="uvx --from <klt_install> klt" python3 flow/run_pdk_drc.py OUTDIR

A second result beside klt's curated deck (flow/run_flow.py's `drc` stage).
OUTDIR must not exist: each run is a new record under layout/pdk-drc/records/,
and an earlier one is never overwritten. Needs the pinned klt, the standalone
`klayout` application and a sky130A install. Writes, per run (`mr`,
`density` and their planted-error controls), klt's report envelope and the
deck's log and report database; plus summary.json with the deck digests, the
switches and the violation count of every rule.

Exit codes: 0 both decks found nothing and both planted errors were caught;
1 violations on the committed layout, or a control did not fire; 2 could not run.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "layout"))
import toolchain_pin  # noqa: E402

TOP = "tmds_tx_digital"
GDS = f"layout/{TOP}.gds"
CATEGORIES = "flow/drc-pdk-rule-categories.txt"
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
#: The density deck declares a category only when its rule fires, so the rule
#: names are read from its source rather than from a report.
DENSITY_RULES = ("li1.pd.1d", "m1.pd.1d", "m2.pd.1d", "m3.pd.1d", "m4.pd.1d", "m5.pd.1d")
CONTROLS = {"mr": ("met1-space", "m1.2"), "density": ("li1-density", "li1.pd.1d")}


def sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def klt(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess:
    result = subprocess.run(
        [*toolchain_pin.klt_command(), *args],
        cwd=REPO_ROOT, env=env, capture_output=True, text=True, check=False,
    )
    # 0 clean, 3 violations, 4 clean with rule coverage klt cannot vouch for.
    if result.returncode not in (0, 3, 4):
        raise RuntimeError(f"klt {args[0]} exited {result.returncode}: {(result.stdout + result.stderr)[-1500:]}")
    return result


def database_counts(path: Path) -> dict[str, int]:
    """Violation count of every category of a KLayout report database, zeros included."""
    root = ET.parse(path).getroot()
    counts = {c.findtext("name"): 0 for c in root.find("categories").iter("category")}
    for item in root.find("items").iter("item"):
        name = item.findtext("category").strip("'")
        counts[name] = counts.get(name, 0) + 1
    return counts


def run_deck(name: str, layout: str, out: Path, label: str, env: dict[str, str]) -> dict:
    deck = Path(env["PDK_ROOT"]) / "sky130A/libs.tech/klayout/drc" / DECKS[name]
    variables = MR_VARS if name == "mr" else {"top_cell": TOP}
    args = [
        "drc", layout, "--engine", "klayout", "--pdk", "sky130A", "--deck-file", str(deck),
        "--top", TOP, "--keep-deck-artifacts", str(out / label), "--portable-paths",
        "--format", "json", "-o", str(out / f"{label}.json"),
    ]
    for key, value in variables.items():
        args += ["--deck-var", f"{key}={value}"]
    if name == "mr":
        args += ["--expect-rule-categories-file", CATEGORIES]
    code = klt(args, env).returncode
    report = json.loads((out / f"{label}.json").read_text(encoding="utf-8"))
    counts = database_counts(out / label / "report.lyrdb")
    if name == "density":
        counts = {**dict.fromkeys(DENSITY_RULES, 0), **counts}
    if sum(counts.values()) != report["violation_count"]:
        raise RuntimeError(f"{label}: report database and klt report disagree on the violation count")
    log = (out / label / "deck-stdout.log").read_text(encoding="utf-8")
    for artifact in ("report.lyrdb", "deck-stdout.log"):
        source = out / label / artifact
        (out / label / f"{artifact}.gz").write_bytes(gzip.compress(source.read_bytes(), mtime=0))
        source.unlink()
    row = {
        "deck": DECKS[name],
        "deck_sha256": sha256(deck),
        "deck_vars": variables,
        "input_sha256": sha256(REPO_ROOT / layout),
        "klt_exit": code,
        "status": report["status"],
        "violation_count": report["violation_count"],
        "rule_counts": dict(sorted(counts.items())),
    }
    if name == "density":
        row["clear_area_ratio"] = {
            layer: float(value) for layer, value in re.findall(r"^(\w+)_ca_density is (\S+)$", log, re.M)
        }
    print(f"{label}: {row['status']}, {row['violation_count']} violations over {len(counts)} rules", flush=True)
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
        "rule_categories_sha256": sha256(REPO_ROOT / CATEGORIES),
        "runs": {},
    }
    passed = True
    # The controls' layouts are scratch copies inside the repository (klt's
    # portable paths are repo-relative) under the gitignored flow/build/.
    build = REPO_ROOT / "flow/build"
    build.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=build) as scratch:
        for name, (kind, rule) in CONTROLS.items():
            row = summary["runs"][name] = run_deck(name, GDS, out, name, env)
            passed &= row["violation_count"] == 0
            planted = Path(scratch) / f"{kind}.gds"
            done = subprocess.run(
                [klayout, "-b", "-r", "flow/plant_drc_error.py", "-rd", f"in={GDS}",
                 "-rd", f"out={planted}", "-rd", f"kind={kind}"],
                cwd=REPO_ROOT, capture_output=True, text=True, check=True,
            )
            control = run_deck(name, str(planted.relative_to(REPO_ROOT)), out, f"{name}-planted", env)
            control["planted"] = done.stdout.strip()
            control["expected_rule"] = rule
            control["caught"] = control["rule_counts"].get(rule, 0) == 1
            passed &= control["caught"]
            summary["runs"][f"{name}-planted"] = control
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, RuntimeError, subprocess.CalledProcessError, toolchain_pin.PinError) as exc:
        print(f"cannot run the PDK decks: {exc}", file=sys.stderr)
        sys.exit(2)
