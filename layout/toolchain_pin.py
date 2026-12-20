"""The one shared klt pin check: reads layout/toolchain.json and verifies it.

Every runner in this repository that is about to invoke ``klt`` imports this
module and calls :func:`verify` before doing anything else, so the runners
cannot drift apart on what "the pinned klt" means. The pin is a
**capability** list plus an exact commit, not a version number (see the
``_comment`` of ``layout/toolchain.json``):

- ``klt_last_verified_commit`` -- ``klt version --format json`` must report
  exactly this ``git_commit`` from a clean (``dirty: false``) build. The
  version string is not compared: a dev build's ``X.Y.Z.devN+g<sha>`` can
  differ for the same commit depending on where it was built from, while
  the commit cannot.
- ``klt_required_commands`` -- every entry must appear in ``klt --help``'s
  subcommand list.
- ``klayout_package_min`` -- a ``klayout>=X.Y.Z`` floor; the running
  build's KLayout engine version must satisfy it.

Any problem is reported loudly with the fix (``klt_install``), never
skipped: a missing pin file, a ``klt`` that cannot be run, a commit
mismatch, a dirty build, a missing command or an unmet floor are all
:class:`PinError`/:class:`PinProblem` conditions that the caller turns into
exit 1. Stdlib only, so the check runs on a bare host.

Which ``klt``: the ``KLT`` environment variable, split shell-style, when set
-- ``KLT=/path/to/a/pinned/env/bin/klt`` or ``KLT="uvx --from
klayout-tools@<sha> klt"`` -- else ``klt`` from ``$PATH``. A host whose
provisioned ``klt`` has moved past the pin fails the check by design; point
``KLT`` at the pinned build rather than editing the pin to match the host.

Extension point: add a pin key here only when every runner needs it, and
record the key in ``layout/toolchain.json``'s field reference first.
"""

from __future__ import annotations

import json
import os
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLCHAIN_JSON = REPO_ROOT / "layout" / "toolchain.json"

#: The pin keys this module reads. A key not listed here that is present in
#: the pin file is a typo or an unimplemented pin, and is refused.
PIN_KEYS = (
    "klt_install",
    "klt_required_commands",
    "klt_last_verified_commit",
    "klayout_package_min",
)

_COMMIT = re.compile(r"[0-9a-f]{40}")
_FLOOR = re.compile(r"^\s*klayout\s*>=\s*([0-9]+(?:\.[0-9]+)*)\s*$")

#: One subcommand row of argparse's help: four spaces, the command, then at
#: least two spaces (or the newline that ends a row whose description
#: wraps). A wrapped description line is indented past the command column,
#: so it never matches.
_HELP_ROW = re.compile(
    r"^ {4}([a-z0-9][a-z0-9-]*)[ \t]*\n|^ {4}([a-z0-9][a-z0-9-]*) {2,}\S", re.MULTILINE
)


class PinError(RuntimeError):
    """The pin cannot be checked at all: no pin file, or klt cannot be read."""


@dataclass(frozen=True)
class PinProblem:
    """One way the installed klt fails the pin."""

    kind: str  # commit_mismatch | dirty_build | missing_command | klayout_floor
    detail: str

    def __str__(self) -> str:  # pragma: no cover - trivial
        return f"{self.kind}: {self.detail}"


def load_pin(path: Path | None = None) -> dict:
    """Read and validate layout/toolchain.json (or ``path``)."""
    path = Path(path) if path is not None else TOOLCHAIN_JSON
    if not path.is_file():
        raise PinError(f"{path} is missing: the klt pin has nothing to check against")
    try:
        pin = json.loads(path.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise PinError(f"{path} is not valid JSON: {exc}") from exc
    if not isinstance(pin, dict):
        raise PinError(f"{path} must contain a JSON object")
    unknown = sorted(set(pin) - set(PIN_KEYS) - {"_comment"})
    if unknown:
        raise PinError(
            f"{path}: unknown pin key(s) {', '.join(unknown)} "
            f"(expected a subset of {', '.join(PIN_KEYS)} plus _comment)"
        )
    missing = [key for key in PIN_KEYS if key not in pin]
    if missing:
        raise PinError(f"{path}: missing pin key(s) {', '.join(missing)}")
    commit = pin["klt_last_verified_commit"]
    if not isinstance(commit, str) or not _COMMIT.fullmatch(commit):
        raise PinError(f"{path}: klt_last_verified_commit must be a 40-hex git commit")
    commands = pin["klt_required_commands"]
    if (
        not isinstance(commands, list)
        or not commands
        or not all(isinstance(command, str) and command for command in commands)
    ):
        raise PinError(
            f"{path}: klt_required_commands must be a non-empty list of strings"
        )
    install = pin["klt_install"]
    if not isinstance(install, str) or commit not in install:
        raise PinError(
            f"{path}: klt_install must be a VCS URL pinned with @{commit}; got {install!r}"
        )
    if not isinstance(pin["klayout_package_min"], str) or not _FLOOR.match(
        pin["klayout_package_min"]
    ):
        raise PinError(
            f"{path}: klayout_package_min must have the form klayout>=X.Y.Z; "
            f"got {pin['klayout_package_min']!r}"
        )
    return pin


def parse_help_commands(help_text: str) -> set[str]:
    """The subcommand names in ``klt --help``'s argparse output."""
    found = _HELP_ROW.findall(help_text)
    return {first or second for first, second in found}


def klt_command() -> list[str]:
    """The command that runs klt: ``$KLT`` (shell-split) or ``klt``."""
    configured = os.environ.get("KLT", "").strip()
    return shlex.split(configured) if configured else ["klt"]


def installed_identity(klt: list[str] | None = None) -> dict:
    """``klt version --format json`` as a dict. Raises :class:`PinError`."""
    result = _run([*(klt or klt_command()), "version", "--format", "json"])
    try:
        identity = json.loads(result)
    except ValueError as exc:
        raise PinError(
            f"`klt version --format json` emitted unparseable JSON: {exc}"
        ) from exc
    if not isinstance(identity, dict) or not isinstance(
        identity.get("git_commit"), str
    ):
        raise PinError("`klt version --format json` did not report a git_commit")
    return identity


def installed_commands(klt: list[str] | None = None) -> set[str]:
    """The subcommands the installed klt advertises in ``klt --help``."""
    return parse_help_commands(_run([*(klt or klt_command()), "--help"]))


def _run(argv: list[str]) -> str:
    try:
        result = subprocess.run(argv, capture_output=True, text=True, check=False)
    except OSError as exc:
        raise PinError(f"cannot run `{' '.join(argv)}`: {exc}") from exc
    if result.returncode != 0 or not result.stdout.strip():
        raise PinError(
            f"`{' '.join(argv)}` exited {result.returncode} with no output\n"
            f"{result.stderr.strip()}"
        )
    return result.stdout


def _version_tuple(text: str) -> tuple[int, ...]:
    try:
        return tuple(int(part) for part in text.split("."))
    except ValueError as exc:
        raise PinError(
            f"invalid KLayout version {text!r}; expected dotted integers"
        ) from exc


def check_pin(pin: dict, identity: dict, commands: set[str]) -> list[PinProblem]:
    """Compare an installed klt against the pin. An empty list means OK."""
    problems: list[PinProblem] = []
    pinned = pin["klt_last_verified_commit"]
    found = identity.get("git_commit")
    if found != pinned:
        problems.append(
            PinProblem(
                "commit_mismatch",
                f"klt reports git_commit {found!r}, the pin is {pinned}",
            )
        )
    if identity.get("dirty"):
        problems.append(
            PinProblem(
                "dirty_build", "klt reports dirty: true (built from modified sources)"
            )
        )
    for command in pin["klt_required_commands"]:
        if command not in commands:
            problems.append(
                PinProblem("missing_command", f"`klt {command}` is not installed")
            )
    floor = _FLOOR.match(pin["klayout_package_min"]).group(1)  # validated by load_pin
    engine = identity.get("klayout_version")
    if isinstance(engine, str) and _version_tuple(engine) < _version_tuple(floor):
        problems.append(
            PinProblem(
                "klayout_floor",
                f"KLayout engine {engine} is below {pin['klayout_package_min']}",
            )
        )
    return problems


def verify(
    pin_path: Path | None = None, klt: list[str] | None = None
) -> tuple[dict, dict, list[PinProblem]]:
    """Load the pin, read the installed klt, and compare. Never raises on a
    mismatch: the problems are the return value (empty == the pin holds)."""
    pin = load_pin(pin_path)
    identity = installed_identity(klt)
    commands = installed_commands(klt)
    return pin, identity, check_pin(pin, identity, commands)


def format_problems(pin: dict, problems: list[PinProblem]) -> str:
    command = " ".join(klt_command())
    lines = [f"klt pin check FAILED against {TOOLCHAIN_JSON.name} (`{command}`):"]
    lines += [f"  - {problem}" for problem in problems]
    lines += [
        "",
        "Nothing was run. Install the pinned build, then re-check:",
        f"  uv tool install '{pin['klt_install']}'",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    try:
        pin, identity, problems = verify()
    except PinError as exc:
        print(f"klt pin check FAILED: {exc}", file=sys.stderr)
        return 1
    if problems:
        print(format_problems(pin, problems), file=sys.stderr)
        return 1
    print(
        "klt pin OK: "
        f"{identity.get('version')} at {identity['git_commit'][:12]}, "
        f"KLayout {identity.get('klayout_version')}; "
        f"{len(pin['klt_required_commands'])} required commands present"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
