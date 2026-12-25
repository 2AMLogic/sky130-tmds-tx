# DR-0003: Wording for the grid completeness check

Status: proposed

- **Status**: proposed.
- **Date**: 2026-12-25
- **Author**: builder agent (issue #36)
- **Decides**: no spec row or bound. It restates open item 4 of
  [`spec/target-spec.md`](../target-spec.md) section 6 and one consequence of
  [`DR-0001`](0001-architecture-and-voltage-domains.md).
- **Supersedes**: the text of the `DR-0001` consequence "The harness needs the
  paired grid". The decisions of `DR-0001` stand.

## Context

Both texts described the matrix check of the scaffolded `sim/harness`, which
had one supply axis at ± 10 %, and said that a harness extension was owed
before the first recorded analog run. That check was removed with the
scaffold's unused modules (issue #23). Recorded lane runs exist under
`sim/tmds-lane-pvt/records/`, produced by `sim/tmds_lane_pvt.py`.

## Decision

Both texts describe the check that exists. `grid_errors` in
`sim/tmds_lane_pvt.py` runs when a record is written, on the active and on the
disabled run separately. No record is written if a paired G45 point is missing
or duplicated, or if a point outside the paired grid is present. It does not
check the G45+ pairs.

Open item 4 stays open. Whether `grid_errors` settles it is for ratification.
G45, G45+ and every parameter row and bound are unchanged.

## Alternatives considered

- **Delete open item 4.** Rejected: that would declare the item resolved.
- **Rebuild the check in `sim/harness/`.** Rejected: issue #23 trimmed the
  harness, and the workflow that produces the records already checks the grid.

## Consequences

The check belongs to the lane workflow. Another analog workflow graded over
G45 does not inherit it and needs to call it or provide its own.

## Status notes

Proposed. `DR-0002` is taken by an open pull request (issue #5).
