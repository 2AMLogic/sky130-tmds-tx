"""Unit tests for ``scripts/reuse-check.py`` (stdlib ``unittest`` only).

The script is the CI gate that fails when a vendored upstream file drifts
from ``reuse.lock.json``. A gate that cannot fail is not known to be able
to, so every test here that expects a failure is a small negative control:
the intact fixture must pass, and each single deviation from it must fail
with a message that names the offending file.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
SCRIPT = SCRIPTS_DIR / "reuse-check.py"


def _load_script() -> ModuleType:
    """Import ``scripts/reuse-check.py`` (a hyphenated name) by path."""
    spec = importlib.util.spec_from_file_location("reuse_check", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


reuse_check = _load_script()

UPSTREAM_COMMIT = "88355642da7f81456837d66e126772418f4397b6"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def make_lock(entries: list[dict]) -> dict:
    return {
        "schema": 1,
        "imports": [
            {
                "from": "example/upstream",
                "commit": UPSTREAM_COMMIT,
                "files": entries,
            }
        ],
        "adapted": [],
    }


def make_entry(path: str, data: bytes, **overrides) -> dict:
    entry = {
        "path": path,
        "upstream": path,
        "git_blob_sha1": git_blob_sha1(data),
        "sha256": sha256(data),
        "bytes": len(data),
    }
    entry.update(overrides)
    return entry


class Fixture:
    """A temporary repository root holding a lock and the files it pins."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.lock = root / "reuse.lock.json"

    def write(self, files: dict[str, bytes], entries: list[dict]) -> None:
        for rel, data in files.items():
            target = self.root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.lock.write_text(json.dumps(make_lock(entries), indent=2) + "\n")


class TestCheck(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.fx = Fixture(Path(self._tmp.name))
        self.encoder = b"module tmds_encoder; endmodule\n"
        self.serializer = b"module tmds_serializer; endmodule\n"
        self.entries = [
            make_entry("rtl/tmds_encoder.v", self.encoder),
            make_entry("rtl/tmds_serializer.v", self.serializer),
        ]
        self.fx.write(
            {"rtl/tmds_encoder.v": self.encoder, "rtl/tmds_serializer.v": self.serializer},
            self.entries,
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def check(self) -> tuple[int, str]:
        lines: list[str] = []
        rc = reuse_check.check(self.fx.lock, self.fx.root, out=lines.append)
        return rc, "\n".join(lines)

    def test_intact_copies_pass(self) -> None:
        rc, report = self.check()
        self.assertEqual(rc, 0, report)
        self.assertIn("rtl/tmds_encoder.v", report)
        self.assertIn("rtl/tmds_serializer.v", report)

    def test_content_drift_fails_and_names_the_file(self) -> None:
        (self.fx.root / "rtl" / "tmds_encoder.v").write_bytes(
            b"module tmds_encoder; wire broken; endmodule\n"
        )
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("rtl/tmds_encoder.v", report)
        self.assertIn("sha256", report)

    def test_single_byte_drift_fails(self) -> None:
        path = self.fx.root / "rtl" / "tmds_serializer.v"
        data = bytearray(path.read_bytes())
        data[-2] = ord("X")
        path.write_bytes(bytes(data))
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("rtl/tmds_serializer.v", report)

    def test_appended_newline_fails_byte_exact_pin(self) -> None:
        path = self.fx.root / "rtl" / "tmds_encoder.v"
        path.write_bytes(path.read_bytes() + b"\n")
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("rtl/tmds_encoder.v", report)

    def test_missing_file_fails(self) -> None:
        (self.fx.root / "rtl" / "tmds_serializer.v").unlink()
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("rtl/tmds_serializer.v", report)

    def test_crlf_conversion_fails(self) -> None:
        path = self.fx.root / "rtl" / "tmds_encoder.v"
        path.write_bytes(self.encoder.replace(b"\n", b"\r\n"))
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_every_drift_is_reported_not_only_the_first(self) -> None:
        (self.fx.root / "rtl" / "tmds_encoder.v").write_bytes(b"broken\n")
        (self.fx.root / "rtl" / "tmds_serializer.v").write_bytes(b"broken too\n")
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("rtl/tmds_encoder.v", report)
        self.assertIn("rtl/tmds_serializer.v", report)


class TestLockValidation(unittest.TestCase):
    """A malformed lock must fail the gate rather than check nothing."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.fx = Fixture(Path(self._tmp.name))
        self.data = b"module m; endmodule\n"
        self.entry = make_entry("rtl/m.v", self.data)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write_raw_lock(self, lock: object) -> None:
        self.fx.lock.write_text(json.dumps(lock, indent=2) + "\n")

    def check(self) -> tuple[int, str]:
        lines: list[str] = []
        rc = reuse_check.check(self.fx.lock, self.fx.root, out=lines.append)
        return rc, "\n".join(lines)

    def test_no_vendored_files_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [])
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("no", report.lower())

    def test_short_commit_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["imports"][0]["commit"] = "8835564"
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("commit", report)

    def test_branch_name_as_commit_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["imports"][0]["commit"] = "main"
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_unsupported_schema_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["schema"] = 2
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("schema", report)

    def test_malformed_digest_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["imports"][0]["files"][0]["sha256"] = "not-a-digest"
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_digests_must_agree_with_each_other(self) -> None:
        """A re-pin that updates only one of the two digests must not pass.

        ``git_blob_sha1`` is what the upstream tree API reports and
        ``sha256`` is what CI computes; both have to describe the same bytes.
        """
        other = b"module other; endmodule\n"
        self.fx.write({"rtl/m.v": self.data}, [make_entry("rtl/m.v", other)])
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_duplicate_path_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry, dict(self.entry)])
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("duplicate", report.lower())

    def test_path_escaping_the_root_fails(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [make_entry("../m.v", self.data)])
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_invalid_json_fails(self) -> None:
        self.fx.lock.write_text("{not json")
        (self.fx.root / "rtl").mkdir()
        (self.fx.root / "rtl" / "m.v").write_bytes(self.data)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_missing_lock_fails(self) -> None:
        rc, report = self.check()
        self.assertEqual(rc, 1, report)

    def test_adapted_entries_need_an_upstream_digest(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["adapted"] = [
            {"path": "verification/m/test_m.py", "upstream": "verification/m/test_m.py"}
        ]
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("verification/m/test_m.py", report)

    def test_adapted_entry_whose_local_file_is_gone_fails(self) -> None:
        """Adapted files are provenance records; a rename must update the lock."""
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        lock = json.loads(self.fx.lock.read_text())
        lock["adapted"] = [
            {
                "path": "verification/m/test_m.py",
                "upstream": "verification/m/test_m.py",
                "upstream_sha256": sha256(b"upstream bytes"),
            }
        ]
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 1, report)
        self.assertIn("verification/m/test_m.py", report)

    def test_adapted_entry_passes_when_its_local_file_exists(self) -> None:
        self.fx.write({"rtl/m.v": self.data}, [self.entry])
        (self.fx.root / "verification" / "m").mkdir(parents=True)
        (self.fx.root / "verification" / "m" / "test_m.py").write_bytes(b"adapted bytes")
        lock = json.loads(self.fx.lock.read_text())
        lock["adapted"] = [
            {
                "path": "verification/m/test_m.py",
                "upstream": "verification/m/test_m.py",
                "upstream_sha256": sha256(b"upstream bytes"),
            }
        ]
        self.write_raw_lock(lock)
        rc, report = self.check()
        self.assertEqual(rc, 0, report)
        self.assertIn("upstream_sha256=" + sha256(b"upstream bytes"), report)


class TestCommandLine(unittest.TestCase):
    """The exact CI invocation: ``python3 -I scripts/reuse-check.py``."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.data = b"module m; endmodule\n"
        self.fx = Fixture(self.root)
        self.fx.write({"rtl/m.v": self.data}, [make_entry("rtl/m.v", self.data)])

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def run_script(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--root", str(self.root), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_passes_in_isolated_mode(self) -> None:
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_fails_in_isolated_mode_on_drift(self) -> None:
        (self.root / "rtl" / "m.v").write_bytes(b"module m; wire broken; endmodule\n")
        result = self.run_script()
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("rtl/m.v", result.stdout)

    def test_report_names_the_pinned_commit(self) -> None:
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(UPSTREAM_COMMIT, result.stdout)


class TestGitBlobDigest(unittest.TestCase):
    def test_matches_git_hash_object(self) -> None:
        # "hello world\n" is git's canonical blob example; its object id is
        # well known, so this pins the digest's definition independently.
        self.assertEqual(
            reuse_check.git_blob_sha1(b"hello world\n"),
            "3b18e512dba79e4c8300dd08aeb37f8e728b8dad",
        )

    def test_blob_header_is_part_of_the_digest(self) -> None:
        empty = b""
        header = b"blob 0\0"
        self.assertEqual(reuse_check.git_blob_sha1(empty), hashlib.sha1(header).hexdigest())
        self.assertEqual(
            reuse_check.git_blob_sha1(empty), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"
        )


if __name__ == "__main__":
    unittest.main()
