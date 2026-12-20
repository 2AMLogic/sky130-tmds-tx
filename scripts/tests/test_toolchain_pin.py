"""Tests for layout/toolchain_pin.py, the one shared klt pin check.

Stdlib only. The installed klt is never run: every test drives the pure
functions with fixture identities, and the subprocess-path tests use a fake
`klt` script written into a temporary directory. Each rule gets a negative
control, so a check that has quietly stopped checking fails here rather than
on a host with the wrong klt.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(REPO_ROOT / "layout"))
import toolchain_pin  # (import after a sys.path insert, on purpose)

COMMIT = "fb14bda6818d15ea2d2237a94af8dc85ed298500"
OTHER = "942cc2b43dd75289c63ba651ad06ab2d9f22eae0"

HELP_EXCERPT = """usage: klt [-h] [--version] <command> ...

Tools for AI agents to work with IC layout.

positional arguments:
  <command>
    layers              enumerate layers of a GDSII/OASIS stream
    drc                 run a headless DRC deck against a GDSII/OASIS stream
    functional-verification
                        run a cocotb regression against Icarus/Verilator
    place-and-route     place and route a synthesized netlist against a
                        resolved PDK via OpenROAD
    sta                 standalone timing/power analysis via OpenSTA of a
                        placed & routed DEF, or of a bare gate-level netlist
                        with no DEF
    version             report the running build's identity (release vs post-
                        tag build)

options:
  -h, --help            show this help message and exit
"""


def pin(**overrides) -> dict:
    base = {
        "klt_install": f"git+https://github.com/2AMLogic/klayout-tools@{COMMIT}",
        "klt_required_commands": ["drc", "sta", "place-and-route"],
        "klt_last_verified_commit": COMMIT,
        "klayout_package_min": "klayout>=0.30",
    }
    base.update(overrides)
    return base


def identity(**overrides) -> dict:
    base = {
        "version": "0.10.8.dev279+gfb14bda6818d",
        "git_commit": COMMIT,
        "dirty": False,
        "klayout_version": "0.30.14",
    }
    base.update(overrides)
    return base


COMMANDS = {
    "layers",
    "drc",
    "sta",
    "place-and-route",
    "version",
    "functional-verification",
}


class ParseHelpCommands(unittest.TestCase):
    def test_reads_argparse_rows_including_wrapped_ones(self) -> None:
        self.assertEqual(toolchain_pin.parse_help_commands(HELP_EXCERPT), COMMANDS)

    def test_negative_control_continuation_lines_are_not_commands(self) -> None:
        # "resolved PDK via OpenROAD" continues a description; it is not a verb
        self.assertNotIn("resolved", toolchain_pin.parse_help_commands(HELP_EXCERPT))


class CheckPin(unittest.TestCase):
    def kinds(
        self, identity_overrides=None, commands=COMMANDS, **pin_overrides
    ) -> list[str]:
        found = identity(**(identity_overrides or {}))
        return sorted(
            p.kind
            for p in toolchain_pin.check_pin(pin(**pin_overrides), found, commands)
        )

    def test_matching_build_passes(self) -> None:
        self.assertEqual(self.kinds(), [])

    def test_negative_control_other_commit(self) -> None:
        problems = toolchain_pin.check_pin(pin(), identity(git_commit=OTHER), COMMANDS)
        self.assertEqual([p.kind for p in problems], ["commit_mismatch"])
        self.assertIn(OTHER, str(problems[0]))

    def test_negative_control_dirty_build(self) -> None:
        self.assertEqual(self.kinds({"dirty": True}), ["dirty_build"])

    def test_negative_control_missing_command_names_the_command(self) -> None:
        problems = toolchain_pin.check_pin(pin(), identity(), {"drc", "version"})
        self.assertEqual(
            [p.kind for p in problems], ["missing_command", "missing_command"]
        )
        self.assertTrue(all("`klt " in str(p) for p in problems))

    def test_negative_control_klayout_below_floor(self) -> None:
        self.assertEqual(self.kinds({"klayout_version": "0.29.3"}), ["klayout_floor"])

    def test_negative_control_non_numeric_klayout_version(self) -> None:
        with self.assertRaisesRegex(toolchain_pin.PinError, "0.30.14rc1"):
            self.kinds({"klayout_version": "0.30.14rc1"})

    def test_floor_is_inclusive(self) -> None:
        self.assertEqual(self.kinds({"klayout_version": "0.30"}), [])

    def test_all_problems_are_reported_not_just_the_first(self) -> None:
        problems = toolchain_pin.check_pin(
            pin(), identity(git_commit=OTHER, dirty=True), set()
        )
        self.assertEqual(len(problems), 5)


class LoadPin(unittest.TestCase):
    def write(self, tmp: Path, **overrides) -> Path:
        path = tmp / "toolchain.json"
        path.write_text(json.dumps(pin(**overrides)), encoding="utf-8")
        return path

    def test_committed_pin_loads_and_names_the_verified_build(self) -> None:
        committed = toolchain_pin.load_pin()
        self.assertIn(committed["klt_last_verified_commit"], committed["klt_install"])
        for command in ("drc", "synthesize", "place-and-route", "sta", "lvs", "erc"):
            self.assertIn(command, committed["klt_required_commands"])

    def test_negative_control_unknown_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(Path(tmp), klt_requiered_commands=["drc"])
            with self.assertRaisesRegex(
                toolchain_pin.PinError, "klt_requiered_commands"
            ):
                toolchain_pin.load_pin(path)

    def test_negative_control_missing_key(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "toolchain.json"
            value = pin()
            del value["klt_last_verified_commit"]
            path.write_text(json.dumps(value), encoding="utf-8")
            with self.assertRaisesRegex(
                toolchain_pin.PinError, "klt_last_verified_commit"
            ):
                toolchain_pin.load_pin(path)

    def test_negative_control_install_url_not_pinned_to_the_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(
                Path(tmp),
                klt_install="git+https://github.com/2AMLogic/klayout-tools@main",
            )
            with self.assertRaisesRegex(toolchain_pin.PinError, "klt_install"):
                toolchain_pin.load_pin(path)

    def test_negative_control_malformed_floor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self.write(Path(tmp), klayout_package_min="klayout==0.30.14")
            with self.assertRaisesRegex(toolchain_pin.PinError, "klayout_package_min"):
                toolchain_pin.load_pin(path)

    def test_negative_control_no_pin_file(self) -> None:
        with (
            tempfile.TemporaryDirectory() as tmp,
            self.assertRaisesRegex(toolchain_pin.PinError, "missing"),
        ):
            toolchain_pin.load_pin(Path(tmp) / "toolchain.json")


class VerifySubprocess(unittest.TestCase):
    """The real subprocess path, against a fake `klt` script."""

    def fake_klt(self, tmp: Path, identity_json: dict) -> list[str]:
        script = tmp / "klt.py"
        script.write_text(
            "import json, sys\n"
            "if sys.argv[1:] == ['version', '--format', 'json']:\n"
            f"    print(json.dumps({identity_json!r}))\n"
            "elif sys.argv[1:] == ['--help']:\n"
            f"    print({HELP_EXCERPT!r})\n"
            "else:\n"
            "    sys.exit(2)\n",
            encoding="utf-8",
        )
        return [sys.executable, str(script)]

    def test_passing_fake_klt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pin_path = tmp_path / "toolchain.json"
            pin_path.write_text(json.dumps(pin()), encoding="utf-8")
            _, found, problems = toolchain_pin.verify(
                pin_path, self.fake_klt(tmp_path, identity())
            )
            self.assertEqual(problems, [])
            self.assertEqual(found["git_commit"], COMMIT)

    def test_negative_control_fake_klt_at_another_commit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pin_path = tmp_path / "toolchain.json"
            pin_path.write_text(json.dumps(pin()), encoding="utf-8")
            _, _, problems = toolchain_pin.verify(
                pin_path, self.fake_klt(tmp_path, identity(git_commit=OTHER))
            )
            self.assertEqual([p.kind for p in problems], ["commit_mismatch"])
            self.assertIn(
                "uv tool install", toolchain_pin.format_problems(pin(), problems)
            )

    def test_negative_control_klt_that_cannot_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            pin_path = tmp_path / "toolchain.json"
            pin_path.write_text(json.dumps(pin()), encoding="utf-8")
            with self.assertRaises(toolchain_pin.PinError):
                toolchain_pin.verify(pin_path, [str(tmp_path / "not-installed")])


if __name__ == "__main__":
    unittest.main()
