"""Record-id reservation and evidence-bundle bookkeeping.

Record id shape: ``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``. sim/ results are
append-only evidence: a new run gets a new id, and a correction names the
record it replaces instead of editing it. A recorded run reserves its id
*before* simulating (:func:`reserve_record_id`, an atomic ``mkdir`` of
``corners/<record-id>/``) so its artifacts land in a bundle no other run can
share. Rendering the record is the experiment script's job.
"""

from __future__ import annotations

import datetime as _dt
import re
import subprocess
from pathlib import Path

#: Subdirectories of ``sim/<experiment-slug>/`` this module writes into.
SNAPSHOT_DIR = "netlist-snapshots"
RECORDS_DIR = "records"
#: Per-record evidence bundles: ``corners/<record-id>/`` holds each run's
#: requests, reports and simulator artifacts.
EVIDENCE_DIR = "corners"
#: Present in a bundle until its record is written; see reserve_record_id.
INCOMPLETE_MARKER = "INCOMPLETE"


def _git(*args: str, cwd: Path) -> str:
    try:
        out = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, check=False
        )
        return out.stdout.strip()
    except OSError:  # pragma: no cover - git always present in a scaffolded repo
        return ""


def git_provenance(repo_root: Path) -> dict:
    commit = _git("rev-parse", "HEAD", cwd=repo_root)
    dirty = bool(_git("status", "--porcelain", cwd=repo_root))
    return {
        "commit": commit or "unknown",
        "short": (commit[:7] if commit else "unknown"),
        "branch": _git("rev-parse", "--abbrev-ref", "HEAD", cwd=repo_root) or "unknown",
        "dirty": dirty,
    }


def format_record_id(short_sha: str, when: _dt.datetime) -> str:
    """``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``."""
    return f"{when.strftime('%Y%m%d-%H%M%S')}-{short_sha}"


#: Shape of a record id as :func:`format_record_id` mints it. The sha part is
#: the 7-char short sha from :func:`git_provenance`, or the literal
#: ``unknown`` when git is unavailable. Anchored, with no path separators or
#: dots, so a value that matches can be joined onto a path safely.
RECORD_ID_RE = re.compile(r"^\d{8}-\d{6}-[0-9A-Za-z]+$")


def record_exists(experiment_dir: Path, record_id: str) -> bool:
    """Does ``record_id`` name a finished Markdown record in this experiment?

    For validating a reference to a prior record (``supersedes``), not for
    reservation: unlike :func:`_id_taken`, a netlist snapshot or an evidence
    bundle alone does not count -- only ``records/<record-id>.md`` as a
    regular file. A value not matching :data:`RECORD_ID_RE` is rejected before
    any path is built from it. Record contents are not parsed.
    """
    if not RECORD_ID_RE.fullmatch(record_id):  # fullmatch: no trailing "\n"
        return False
    return (experiment_dir / RECORDS_DIR / f"{record_id}.md").is_file()


def _id_taken(experiment_dir: Path, record_id: str) -> bool:
    return (experiment_dir / RECORDS_DIR / f"{record_id}.md").exists() or (
        experiment_dir / SNAPSHOT_DIR / f"{record_id}.spice"
    ).exists()


def reserve_record_id(
    repo_root: Path,
    experiment_dir: Path,
    when: _dt.datetime | None = None,
    git: dict | None = None,
) -> tuple[str, Path]:
    """Exclusively reserve a fresh ``<record-id>`` and its evidence bundle.

    Ownership is claimed by atomically creating
    ``<experiment_dir>/corners/<record-id>/`` (``mkdir`` without
    ``exist_ok``): of any number of concurrent callers, exactly one creates a
    given directory, and the others advance the timestamp and try the next
    id. The id shape stays ``<YYYYMMDD>-<HHMMSS>-<short-git-sha>``.

    The new bundle starts with an :data:`INCOMPLETE_MARKER` file; it is only
    removed by :func:`finalize_bundle` once the record has been written, so
    an interrupted or failed run leaves its diagnostics in place, explicitly
    marked as not a finished record. Returns ``(record_id, bundle_dir)``.
    """
    when = when or _dt.datetime.now(_dt.timezone.utc)
    short_sha = (git or git_provenance(repo_root))["short"]
    evidence_root = experiment_dir / EVIDENCE_DIR
    evidence_root.mkdir(parents=True, exist_ok=True)
    while True:
        record_id = format_record_id(short_sha, when)
        when += _dt.timedelta(seconds=1)
        if _id_taken(experiment_dir, record_id):
            continue
        bundle = evidence_root / record_id
        try:
            bundle.mkdir()
        except FileExistsError:
            continue
        (bundle / INCOMPLETE_MARKER).write_text(
            f"Evidence bundle reserved for record {record_id} at "
            f"{_dt.datetime.now(_dt.timezone.utc).isoformat()}.\n"
            "No finished record has been written for it; the files here are "
            "diagnostics only, not evidence.\n"
        )
        return record_id, bundle


def mark_incomplete(bundle_dir: Path, reason: str) -> None:
    """Record why a reserved bundle never became a finished record. Keeps
    every diagnostic already in the bundle; only appends to the marker."""
    marker = bundle_dir / INCOMPLETE_MARKER
    with marker.open("a") as fh:
        fh.write(f"{_dt.datetime.now(_dt.timezone.utc).isoformat()}: {reason}\n")


def finalize_bundle(bundle_dir: Path) -> None:
    """Drop the :data:`INCOMPLETE_MARKER` once the record has been written."""
    (bundle_dir / INCOMPLETE_MARKER).unlink(missing_ok=True)
