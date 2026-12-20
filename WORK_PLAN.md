# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The _Generated:_ stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-20T09:43:09Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

- **#1**: Draft target specification, 1.8 V/3.3 V partitioning decision record, and porting plan from gf180-tmds-tx

## Important

`loom:important`; taken before unlabelled work.

_None._

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#1**: Draft target specification, 1.8 V/3.3 V partitioning decision record, and porting plan from gf180-tmds-tx
- **#3**: Design 3.3 V thick-oxide TMDS CML open-drain differential driver and 2:1 mux and run 45-corner PVT eye/swing/SOA sims
- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off
- **#8**: rtl/README.md clock table does not render: delimiter row has 5 cells, header has 4

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#10**: docs: add proposed target spec, DR-0001 and reuse record

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

_None._

## Proposed

Issues carrying `loom:curated`.

- **#1**: Draft target specification, 1.8 V/3.3 V partitioning decision record, and porting plan from gf180-tmds-tx *(curated)*
- **#3**: Design 3.3 V thick-oxide TMDS CML open-drain differential driver and 2:1 mux and run 45-corner PVT eye/swing/SOA sims *(curated)*
- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off *(curated)*
- **#8**: rtl/README.md clock table does not render: delimiter row has 5 cells, header has 4 *(curated)*

## Proposed (Architect / Hermit)

_None._

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 1 |
| Important | 0 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 4 |
| Held, no other bucket | 1 |
| PRs awaiting review | 1 |
| Approved PRs awaiting merge | 0 |
| Curated | 4 |
| Architect / Hermit proposals | 0 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
