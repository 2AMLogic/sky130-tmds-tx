# Work Plan

Backlog snapshot from current GitHub label state, maintained by the Guide role.

The body below is a snapshot of GitHub label state as of the last merged docs-maintenance PR — it may lag live labels until the next one merges. The _Generated:_ stamp at the top of the generated region dates the snapshot; `git log -1 -- WORK_PLAN.md` finds the merge that wrote it.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

<!-- guide:plan-body:start -->
_Generated: 2026-12-25T01:45:33Z (snapshot; compare against live labels)_
## Operator Attention: Merge-Risk-Hold Pileup

Judge-approved PRs under a hold (`loom:blocked` or `loom:operator`) — a human merge decision, or the prerequisite shown, is missing.

- **#28**: feat(flow): give each divider a feedback register and re-record the routed timing *(held: champion ratification hold)*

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

## PRs Awaiting Review

PRs waiting on Judge (`loom:review-requested`).

_None._

## Approved (Awaiting Merge)

PRs that passed review (`loom:pr`); unmarked PRs are queued for Champion auto-merge, PRs marked `*(held …)*` are not (the hold decides).

- **#28**: feat(flow): give each divider a feedback register and re-record the routed timing *(held: champion ratification hold)*

## Proposed

Issues carrying `loom:curated`.

- **#3**: Design 3.3 V thick-oxide TMDS CML open-drain differential driver and 2:1 mux and run 45-corner PVT eye/swing/SOA sims *(curated)* *(held)*
- **#5**: Close 720p60 SKY130 TMDS digital timing and physical sign-off *(curated)*
- **#31**: Add the two missing 1.65 V fast corners to the digital STA so it covers the spec's STA-8 set *(curated)* *(held)*

## Proposed (Architect / Hermit)

- **#23**: Remove the caller-less scaffold modules from sim/harness (2,691 of 3,108 lines) *(hermit)* *(held)*
- **#29**: Remove sim/metrics.py and its tests: no caller outside its own test file *(hermit)* *(held)*

## Epics

_None._

## Backlog Balance

| Bucket | Count |
|------|-------|
| Operator merge-risk holds | 1 |
| Very important | 0 |
| Important | 2 |
| Ready (`loom:issue`, net of holds/building/open-linked-PRs) | 0 |
| In Progress (`loom:building`) | 1 |
| Held, no other bucket | 3 |
| PRs awaiting review | 0 |
| Approved PRs awaiting merge | 1 |
| Curated | 3 |
| Architect / Hermit proposals | 2 |
| Active epics | 0 |
<!-- guide:plan-body:end -->
