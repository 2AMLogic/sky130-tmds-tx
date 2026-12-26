# DR-0003: Wording for the grid completeness check

Status: RATIFIED

- **Status**: ratified, this record only (see Status notes).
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
scaffold's unused modules (issue #23). Lane records exist under
`sim/tmds-lane-pvt/records/`, for runs of `sim/tmds_lane_pvt.py`.

## Decision

Both texts describe the check that exists. `grid_errors` in
`sim/tmds_lane_pvt.py` runs when a record is written, on the active and on the
disabled run separately. No record is written if a paired G45 point is missing
or duplicated, or if a point outside the paired grid is present. It checks only
process, temperature, the paired supply point and the enable state, and sees no
other condition that the spec mandates. Its gaps include these, and the list is
not exhaustive:

- It does not check the G45+ pairs.
- It has no rate axis. The lane stimulus is fixed at 742.5 Mb/s (`BIT_RATE`),
  so a record passes with no 250 Mb/s result, which section 1.2 of the spec
  also requires for rows E4 to E8, W1 and W2.
- It has no load case. `sim/tmds-lane-pvt/body.spice` fixes a 1.5 pF capacitor
  on each pad, so a record passes with no light-load run, where sections 2.2
  (row E4) and 3.1 grade the 75 ps floor.

Separately, the check runs only inside `write_record`. A record written any
other way is not checked. Of the four records under
`sim/tmds-lane-pvt/records/`, only `20261220-095727-a4cb028` was written
through it. `20261220-085405-dca4619` predates the function and reads `ERROR`
because its writer's own grid check failed. `20261220-093153-13e9520` and
`20261220-102323-8639f73` are hand-written corrections of earlier runs.

Open item 4 stays open. Whether `grid_errors` settles it is for the
ratification of the spec.
G45, G45+ and every parameter row and bound are unchanged.

## Alternatives considered

- **Delete open item 4.** Rejected: that would declare the item resolved.
- **Rebuild the check in `sim/harness/`.** Rejected for this record.
  `2AMLogic/gf180-tmds-tx` keeps its equivalent, `grid_problems`, in its shared
  harness (`sim/harness/klt_envelope.py` at `bd81c5f7`), and it covers the rate
  axis. There it checks the reports of that harness's own `Testbench` grids.
  This repository has no `Testbench` or grid modules since issue #23, its one
  lane workflow builds its own `klt sim` requests, and porting the check would
  be a code change. The sibling's placement is not judged wrong, and this
  record does not decide where a rate-axis check will live.

## Consequences

The check belongs to the lane workflow. Another analog workflow graded over
G45 does not inherit it and needs to call it or provide its own.

The check also refuses G45+. A run that holds an anti-correlated supply pair
has that point reported as `unexpected`, and no record is written. The lane
workflow, which produces the safe-operating-area and disabled-state evidence,
therefore cannot record the G45+ points that rows E9, S1 and S2 need. This
record does not change the code.

## Status notes

The status line was set in the ratifying pull request (#40) before review, and
takes effect when that pull request merges. It covers only this record's
description of the check. It does not ratify `DR-0001`, the grid, or any row or
bound of the spec, which stay proposed, and it does not close open item 4.
`DR-0002` is taken by an open pull request (issue #5).
