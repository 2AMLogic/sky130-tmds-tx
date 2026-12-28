"""Guards for the retired local simulator path and the harness surface the
klt lane workflow depends on.

The ``klt sim`` request workflow (``sim/tmds_lane_pvt.py``) is this block's
sole simulator entry point. The scaffold's local ``ngspice -b`` executor
(``harness/cli.py``, ``runner.run_point`` / ``run_grid``) is retired, so a
grid never runs as a hand-launched local loop. The scaffold's caller-less
``tb.json`` modules are removed too. These checks fail if a scaffold re-sync
brings any of them back, or if a cleanup drops a shared helper the landed
workflow imports.

Run with ``python3 -m unittest discover -s sim/tests``.
"""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

REMOVED_MODULES = (
    "cli",
    "corners",
    "evidence",
    "runner",
    "strict_json",
    "testbench",
    "toolchain",
)

LANE_WORKFLOW_SURFACE = {
    "harness.report": (
        "RECORDS_DIR",
        "EVIDENCE_DIR",
        "INCOMPLETE_MARKER",
        "git_provenance",
        "reserve_record_id",
        "mark_incomplete",
        "finalize_bundle",
    ),
    "harness.pdk": ("find_pdk",),
}


class HarnessSurfaceTests(unittest.TestCase):
    def test_removed_modules_stay_absent(self):
        for name in REMOVED_MODULES:
            with self.assertRaises(ModuleNotFoundError, msg=f"harness.{name} is back"):
                importlib.import_module(f"harness.{name}")

    def test_lane_workflow_harness_surface_is_intact(self):
        for module_name, names in LANE_WORKFLOW_SURFACE.items():
            module = importlib.import_module(module_name)
            for name in names:
                self.assertTrue(hasattr(module, name), f"{module_name}.{name} is gone")
        self.assertTrue(callable(importlib.import_module("harness.pdk").find_pdk))


if __name__ == "__main__":
    unittest.main()
