"""Re-render the T1 checklist and compare it with the committed verdict."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "signoff/block-manifest.json"
VERDICT = ROOT / "signoff/verdict.json"

sys.path.insert(0, str(ROOT / "layout"))
import toolchain_pin


def check_verdict(manifest: Path) -> None:
    result = subprocess.run(
        [
            *toolchain_pin.klt_command(),
            "signoff",
            "--manifest",
            str(manifest),
            "--format",
            "json",
        ],
        cwd=ROOT,
        check=False,
        stdout=subprocess.PIPE,
    )
    if result.returncode not in (0, 3):
        raise ValueError(f"klt signoff exited {result.returncode}")

    try:
        report = json.loads(result.stdout)
    except ValueError as exc:
        raise ValueError(
            f"klt signoff did not render a JSON tier report: {exc}"
        ) from exc
    if not (
        isinstance(report, dict)
        and "tier" in report
        and isinstance(report.get("items"), list)
        and report["items"]
    ):
        raise ValueError("klt signoff did not render a tier report")
    expected_tier = "T1" if result.returncode == 0 else None
    if report["tier"] != expected_tier:
        raise ValueError(
            f"tier {report['tier']!r} disagrees with grader exit {result.returncode}"
        )
    if result.stdout != VERDICT.read_bytes():
        raise ValueError("Fresh klt signoff report differs from signoff/verdict.json")


def main() -> int:
    if toolchain_pin.main([]):
        return 1
    try:
        check_verdict(MANIFEST)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    print("Fresh klt signoff report matches signoff/verdict.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
