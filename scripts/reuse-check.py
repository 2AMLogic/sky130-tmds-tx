#!/usr/bin/env python3
"""Fail when a vendored upstream file drifts from ``reuse.lock.json``.

``rtl/tmds_encoder.v`` and ``rtl/tmds_serializer.v`` are byte-exact copies
of files in ``2AMLogic/gf180-tmds-tx`` at one pinned commit (see
``REUSE.md``). Every claim this repository makes about that RTL -- "it is
the verified encoder", "the serializer emits the lower-indexed bit in
``ser[0]``" -- is a claim about *those upstream bytes*, so the copy has to
stay identical, not merely equivalent. This script is the gate: CI runs

    python3 -I scripts/reuse-check.py

on every pull request and fails the job if any pinned file differs from the
lock in even one byte.

What "drift" means here
-----------------------
The lock records two digests of each file, and both must match:

``sha256``
    What this script computes from the local file.
``git_blob_sha1``
    ``sha1("blob <size>\\0" + bytes)``, the object id the upstream tree
    reports, so the lock can be checked against the upstream repository
    independently of this script (``gh api repos/<owner>/<repo>/git/trees/
    <commit>?recursive=1``).

Because the pin is byte-exact, a reformat, a CRLF conversion, a trailing
newline, or a well-meant comment edit inside a vendored file all fail the
check. That is deliberate: there is no "update the hash" flag. Re-pinning
is a deliberate act -- edit the lock *and* record the new commit, the
reason, and the verification that was re-run, in ``REUSE.md``.

The lock also lists files that were *adapted* from upstream (the ported
benches). Their local bytes are expected to differ, so only the shape of
those entries is validated and that the local file still exists; the
recorded ``upstream_sha256`` says which upstream bytes the adaptation
started from.

Standard library only, so it runs under ``python3 -I`` with nothing
installed. Exit status: 0 when every pinned file matches, 1 otherwise
(including a missing or malformed lock).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections.abc import Callable
from pathlib import Path

SCHEMA = 1

#: Where ``check`` sends its report; ``print`` by default.
Out = Callable[[str], None]


class LockError(Exception):
    """The lock is missing, unreadable or malformed -- nothing was checked."""


def git_blob_sha1(data: bytes) -> str:
    """Git's blob object id for ``data``: ``sha1("blob <size>\\0" + data)``."""
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def _is_relative_path(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return False
    path = Path(value)
    return not path.is_absolute() and ".." not in path.parts


def _require_hex(value: object, length: int, what: str) -> None:
    if not isinstance(value, str) or not re.fullmatch(f"[0-9a-f]{{{length}}}", value):
        raise LockError(f"{what} must be {length} lowercase hex digits, got {value!r}")


def load_lock(lock_path: Path) -> dict:
    """Parse and validate ``lock_path``. Raises :class:`LockError`."""
    try:
        text = lock_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise LockError(f"{lock_path} not found -- the vendored files are unpinned") from None
    except OSError as exc:
        raise LockError(f"cannot read {lock_path}: {exc}") from exc
    try:
        lock = json.loads(text)
    except json.JSONDecodeError as exc:
        raise LockError(f"{lock_path} is not valid JSON: {exc}") from exc
    if not isinstance(lock, dict):
        raise LockError(f"{lock_path} must be a JSON object")

    schema = lock.get("schema")
    if schema != SCHEMA:
        raise LockError(
            f"unsupported lock schema {schema!r}; this script implements schema {SCHEMA}"
        )

    imports = lock.get("imports")
    if not isinstance(imports, list) or not imports:
        raise LockError(
            "lock pins no vendored files -- nothing to check ('imports' is missing or empty)"
        )

    seen: set[str] = set()
    for index, imp in enumerate(imports):
        where = f"imports[{index}]"
        if not isinstance(imp, dict):
            raise LockError(f"{where} must be an object")
        source = imp.get("from")
        if not isinstance(source, str) or not source:
            raise LockError(f"{where}.from must be a non-empty 'owner/repo' string")
        commit = imp.get("commit")
        if not isinstance(commit, str) or not re.fullmatch(r"[0-9a-f]{40}", commit):
            raise LockError(
                f"{where}.commit must be a full 40-hex-digit commit id, got {commit!r} "
                "-- a branch or tag name is not a pin"
            )
        files = imp.get("files")
        if not isinstance(files, list) or not files:
            raise LockError(f"{where}.files must be a non-empty list")
        for findex, entry in enumerate(files):
            fwhere = f"{where}.files[{findex}]"
            if not isinstance(entry, dict):
                raise LockError(f"{fwhere} must be an object")
            for key in ("path", "upstream", "git_blob_sha1", "sha256", "bytes"):
                if key not in entry:
                    raise LockError(f"{fwhere} is missing '{key}'")
            path = entry["path"]
            if not _is_relative_path(path):
                raise LockError(
                    f"{fwhere}.path must be a relative path inside the repository, got {path!r}"
                )
            if path in seen:
                raise LockError(f"duplicate lock entry for {path}")
            seen.add(path)
            if not _is_relative_path(entry["upstream"]):
                raise LockError(
                    f"{fwhere}.upstream must be a relative path, got {entry['upstream']!r}"
                )
            _require_hex(entry["git_blob_sha1"], 40, f"{fwhere}.git_blob_sha1")
            _require_hex(entry["sha256"], 64, f"{fwhere}.sha256")
            size = entry["bytes"]
            if not isinstance(size, int) or isinstance(size, bool) or size < 0:
                raise LockError(f"{fwhere}.bytes must be a non-negative integer, got {size!r}")

    adapted = lock.get("adapted", [])
    if not isinstance(adapted, list):
        raise LockError("'adapted' must be a list when present")
    for aindex, entry in enumerate(adapted):
        if not isinstance(entry, dict):
            raise LockError(f"adapted[{aindex}] must be an object")
        where = f"adapted[{aindex}] ({entry.get('path', '?')})"
        for key in ("path", "upstream", "upstream_sha256"):
            if key not in entry:
                raise LockError(f"{where} is missing '{key}'")
        if not _is_relative_path(entry["path"]) or not _is_relative_path(entry["upstream"]):
            raise LockError(f"{where}: paths must be relative")
        _require_hex(entry["upstream_sha256"], 64, f"{where}.upstream_sha256")

    return lock


def check(lock_path: Path, root: Path, out: Out = print) -> int:
    """Compare every pinned file under ``root`` with ``lock_path``.

    Returns 0 only when the lock is well-formed and every pinned file is
    byte-identical to it. Every deviation is reported, not just the first.
    """
    root = root.resolve()
    try:
        lock = load_lock(lock_path)
    except LockError as exc:
        out(f"FAIL: {exc}")
        return 1

    failures: list[str] = []
    pinned = 0

    for imp in lock["imports"]:
        source = imp["from"]
        commit = imp["commit"]
        for entry in imp["files"]:
            pinned += 1
            rel = entry["path"]
            local = root / rel
            origin = f"{source}@{commit}:{entry['upstream']}"
            try:
                data = local.read_bytes()
            except OSError as exc:
                failures.append(
                    f"{rel}: cannot read ({exc.strerror or exc}) -- expected from {origin}"
                )
                continue
            problems = []
            if len(data) != entry["bytes"]:
                problems.append(f"size {len(data)} bytes, lock says {entry['bytes']}")
            digest = hashlib.sha256(data).hexdigest()
            if digest != entry["sha256"]:
                problems.append(f"sha256 {digest}, lock says {entry['sha256']}")
            blob = git_blob_sha1(data)
            if blob != entry["git_blob_sha1"]:
                problems.append(f"git_blob_sha1 {blob}, lock says {entry['git_blob_sha1']}")
            if problems:
                failures.append(f"{rel}: DRIFTED from {origin} -- " + "; ".join(problems))
            else:
                out(
                    f"ok    {rel}  sha256={digest}  git_blob_sha1={blob}  {len(data)} bytes  <- {origin}"
                )

    for entry in lock.get("adapted", []):
        rel = entry["path"]
        local = root / rel
        if not _is_relative_path(rel) or not local.resolve().is_relative_to(root):
            failures.append(f"{rel}: adapted path escapes the repository root")
        elif not local.is_file():
            failures.append(
                f"{rel}: listed as adapted from {entry['upstream']} but missing locally"
            )
        else:
            out(
                f"info  {rel}  adapted (local bytes intentionally differ)  "
                f"upstream_sha256={entry['upstream_sha256']}  <- {entry['upstream']}"
            )

    if failures:
        out("")
        for line in failures:
            out(f"FAIL  {line}")
        out("")
        out(
            f"RESULT: FAIL -- {len(failures)} problem(s) across {pinned} pinned file(s). "
            "A vendored file must stay byte-identical to the pinned upstream commit; "
            "re-pin deliberately (edit reuse.lock.json and record it in REUSE.md), "
            "never edit the vendored file in place."
        )
        return 1

    out("")
    out(
        f"RESULT: PASS -- {pinned} pinned file(s) byte-identical to "
        f"{', '.join(sorted({f'{imp['from']}@{imp['commit']}' for imp in lock['imports']}))}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Fail when a vendored upstream file drifts from reuse.lock.json."
    )
    parser.add_argument(
        "--lock", type=Path, default=None, help="lock file (default: <root>/reuse.lock.json)"
    )
    parser.add_argument(
        "--root", type=Path, default=repo_root, help="repository root (default: the script's repo)"
    )
    args = parser.parse_args(argv)

    lock = args.lock if args.lock is not None else args.root / "reuse.lock.json"
    return check(lock, args.root, out=print)


if __name__ == "__main__":
    sys.exit(main())
