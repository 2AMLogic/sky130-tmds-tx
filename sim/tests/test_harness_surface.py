"""Guards for the retired local simulator path and the harness surface the
klt lane workflow depends on.

The ``klt sim`` request workflow (``sim/tmds_lane_pvt.py``) is this block's
sole simulator entry point. The scaffold's local ``ngspice -b`` executor
(``harness/cli.py``, ``runner.run_point`` / ``run_grid``) is retired, so a
grid never runs as a hand-launched local loop. These checks fail if a
scaffold re-sync brings that executor back, or if a cleanup drops a shared
helper the landed workflow imports.

Run with ``python3 -m unittest discover -s sim/tests``.
"""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

RETIRED_RUNNER_SYMBOLS = (
    "run_point",
    "run_grid",
    "ngspice_version",
    "NgspiceMissing",
    "parse_measurements",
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
    "harness.runner": ("PointResult", "compose_deck"),
}


class HarnessSurfaceTests(unittest.TestCase):
    def test_local_ngspice_executor_stays_retired(self):
        with self.assertRaises(ModuleNotFoundError):
            importlib.import_module("harness.cli")
        runner = importlib.import_module("harness.runner")
        for name in RETIRED_RUNNER_SYMBOLS:
            self.assertFalse(hasattr(runner, name), f"harness.runner.{name} is retired")
        self.assertFalse((Path(sys.modules["harness"].__file__).parent / "cli.py").exists())

    def test_lane_workflow_harness_surface_is_intact(self):
        for module_name, names in LANE_WORKFLOW_SURFACE.items():
            module = importlib.import_module(module_name)
            for name in names:
                self.assertTrue(hasattr(module, name), f"{module_name}.{name} is gone")
        report = importlib.import_module("harness.report")
        runner = importlib.import_module("harness.runner")
        self.assertIs(report.PointResult, runner.PointResult)
        self.assertTrue(callable(runner.compose_deck))
        self.assertTrue(callable(importlib.import_module("harness.pdk").find_pdk))


if __name__ == "__main__":
    unittest.main()
