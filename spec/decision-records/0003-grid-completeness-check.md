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
or duplicated, or if a point outside the paired grid is present. It has two
gaps:

- It does not check the G45+ pairs.
- It has no rate axis. The lane stimulus is fixed at 742.5 Mb/s (`BIT_RATE`),
  so a record passes with no 250 Mb/s result, which section 1.2 of the spec
  also requires for rows E4 to E8, W1 and W2.

Open item 4 stays open. Whether `grid_errors` settles it is for ratification.
G45, G45+ and every parameter row and bound are unchanged.

## Alternatives considered

- **Delete open item 4.** Rejected: that would declare the item resolved.
- **Rebuild the check in `sim/harness/`.** Rejected: issue #23 trimmed the
  harness, and the workflow that produces the records already checks the grid.

## Consequences

The check belongs to the lane workflow. Another analog workflow graded over
G45 does not inherit it and needs to call it or provide its own.

The check also refuses G45+. A run that holds an anti-correlated supply pair
has that point reported as `unexpected`, and no record is written. The lane
workflow, which produces the safe-operating-area and disabled-state evidence,
therefore cannot record the G45+ points that rows E9, S1 and S2 need. This
record does not change the code.

## Status notes

Proposed. `DR-0002` is taken by an open pull request (issue #5).
