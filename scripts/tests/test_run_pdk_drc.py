"""PDK DRC regressions. Set PDK_ROOT and the pinned KLT to run the native decks."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "flow"))
import run_pdk_drc as drc


class DensityMeasurements(unittest.TestCase):
    def test_missing_layout_measurement_names_the_rule(self):
        rules = drc.CATEGORIES["density"].read_text().splitlines()
        log = "\n".join(f"{layer}_ca_density is 0.8" for layer in ["li1", "m1", "m2", "m3", "m4"])
        with self.assertRaisesRegex(RuntimeError, r"m5\.pd\.1d"):
            drc.density_ratios(log, rules)


@unittest.skipUnless(os.environ.get("PDK_ROOT"), "native checks need a sky130A PDK_ROOT")
class NativeDeckRegressions(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def test_density_deck_missing_m5_check(self):
        # Keep the M5 measurement and remove only its check. Even six valid
        # ratios and five fired control categories cannot substantiate M5.
        pdk = Path(os.environ["PDK_ROOT"]) / "sky130A"
        scratch = self.tmp / "pdk/sky130A"
        decks = Path("libs.tech/klayout/drc")
        (scratch / decks).mkdir(parents=True)
        for path in ["SOURCES", "libs.ref", decks / drc.DECKS["mr"]]:
            (scratch / path).symlink_to(pdk / path)
        density = decks / drc.DECKS["density"]
        source = (pdk / density).read_text()
        start = source.index("if m5_ca_density")
        end = source.index("\nend", start) + len("\nend")
        (scratch / density).write_text(source[:start] + source[end:])

        out = self.tmp / "record"
        run = subprocess.run(
            [sys.executable, str(ROOT / "flow/run_pdk_drc.py"), str(out)],
            env={**os.environ, "PDK_ROOT": str(scratch.parent)},
            capture_output=True, text=True,
        )
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("missing expected categories ['m5.pd.1d']", run.stderr)
        self.assertFalse((out / "summary.json").exists())

    def test_existing_spacing_violation_is_independent_of_the_control(self):
        # One gap on the target, at a different location from the control's gap.
        target = self.tmp / "existing-gap.gds"
        script = self.tmp / "existing_gap.py"
        script.write_text(
            'import pya\n'
            'layout = pya.Layout()\n'
            'layout.dbu = 0.001\n'
            'top = layout.create_cell("tmds_tx_digital")\n'
            'top.shapes(layout.layer(235, 4)).insert(pya.Box(0, 0, 10000, 10000))\n'
            'metal = top.shapes(layout.layer(68, 20))\n'
            'for x in [5000, 5400]:\n'
            '    metal.insert(pya.Box(x, 5000, x + 300, 5300))\n'
            'layout.write(out)\n'
        )
        subprocess.run(
            [os.environ.get("KLT_KLAYOUT_BINARY", "klayout"), "-b", "-r", str(script),
             "-rd", f"out={target}"],
            check=True,
        )
        out = self.tmp / "record"
        with mock.patch.object(drc, "GDS", str(target)), mock.patch.object(sys, "argv", ["drc", str(out)]):
            self.assertEqual(drc.main(), 1)
        mr = json.loads((out / "summary.json").read_text())["runs"]["mr"]
        self.assertEqual(mr["status"], "violations")
        self.assertEqual(mr["rule_counts"]["m1.2"], 1)
        self.assertEqual(mr["negative_control"]["status"], "passed")
        self.assertIn("m1.2", mr["negative_control"]["rules_found"])
        self.assertEqual(mr["negative_control"]["violation_count"], 3)
