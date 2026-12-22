"""Exercise the render-mode exit contract and the real pinned grader's drift check."""

import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_verdict


class RenderContract(unittest.TestCase):
    def test_fatal_exits_fail_even_with_the_committed_report(self):
        report = check_verdict.VERDICT.read_bytes()
        for code in (1, 2):
            with (
                self.subTest(code=code),
                patch(
                    "subprocess.run",
                    return_value=subprocess.CompletedProcess([], code, report),
                ),
                self.assertRaisesRegex(ValueError, f"exited {code}"),
            ):
                check_verdict.check_verdict(check_verdict.MANIFEST)

    def test_below_t1_exit_requires_a_report(self):
        for output in (b"", b"{}", b'{"error": "no report"}'):
            with (
                self.subTest(output=output),
                patch(
                    "subprocess.run",
                    return_value=subprocess.CompletedProcess([], 3, output),
                ),
                self.assertRaisesRegex(ValueError, "tier report"),
            ):
                check_verdict.check_verdict(check_verdict.MANIFEST)

    def test_t1_exit_requires_a_t1_verdict(self):
        report = b'{"tier": null, "items": [{"status": "unmet"}]}'
        with (
            patch(
                "subprocess.run",
                return_value=subprocess.CompletedProcess([], 0, report),
            ),
            self.assertRaisesRegex(ValueError, "tier.*exit"),
        ):
            check_verdict.check_verdict(check_verdict.MANIFEST)


class EvidenceDrift(unittest.TestCase):
    def test_one_changed_layout_pin_fails_comparison(self):
        manifest = json.loads(check_verdict.MANIFEST.read_bytes())
        entry = manifest["evidence"]["2.digital"]
        digest = entry["content_hash"]
        entry["content_hash"] = digest[:-1] + ("1" if digest.endswith("0") else "0")
        with tempfile.TemporaryDirectory() as tmp:
            changed = Path(tmp) / "block-manifest.json"
            changed.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "differs from"):
                check_verdict.check_verdict(changed)
