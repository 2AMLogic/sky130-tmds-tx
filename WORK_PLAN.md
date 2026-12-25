# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The _Generated:_ stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-25T14:30:51Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

_None._

## Very Important

`loom:very-important` (one counts per workspace); every stage takes these first.

_None._

## Important

`loom:important`; taken before unlabelled work.

- **#3**: Design 3.3 V thick-oxide TMDS CML open-drain differential driver and 2:1 mux and run 45-corner PVT eye/swing/SOA sims *(held)*
- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off

## Ready

Human-approved issues (`loom:issue`) ready for implementation — excluding held (`loom:blocked`/`loom:operator`/`loom:frozen`), `loom:building`, and issues with an open linked PR (native admission `OPEN_PR`; listed under Issues with Open PRs).

_None._

## Issues with Open PRs (Not Dispatchable)

`loom:issue` issues an open linked PR already holds — native admission would refuse them (`OPEN_PR`); listed with the PR and its stage, not counted above.

_None._

## In Progress

Issues currently being built (`loom:building`).

- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off
- **#29**: Remove sim/metrics.py and its tests: no caller outside its own test file
- **#36**: Update spec, roadmap, REUSE and #3 wording that still describes the removed sim/harness modules

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

- **#40**: docs(spec): update wording that describes the removed sim/harness modules

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

_None._

## Proposed

Issues carrying `loom:curated`.

- **#3**: Design 3.3 V thick-oxide TMDS CML open-drain differential driver and 2:1 mux and run 45-corner PVT eye/swing/SOA sims *(curated)* *(held)*
- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off *(curated)*
- **#31**: Add the two missing 1.65 V fast corners to the digital STA so it covers the spec's STA-8 set *(curated)* *(held)*
- **#36**: Update spec, roadmap, REUSE and #3 wording that still describes the removed sim/harness modules *(curated)*

## Proposed (Architect / Hermit)

- **#39**: Remove the uncalled record_exists() helper from sim/harness/report.py *(hermit)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 0 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 3 |
| Held, no other bucket | 3 |
| PRs awaiting review | 1 |
| Approved PRs awaiting merge | 0 |
| Curated | 4 |
| Architect / Hermit proposals | 1 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
