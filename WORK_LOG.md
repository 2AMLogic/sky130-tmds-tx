# Work Log

Chronological record of completed work in this repository, maintained by the Guide role.

Entries are grouped by date, newest first. Each entry references the merged PR or closed issue.

<!-- Maintained automatically by the Guide triage agent. Manual edits are fine but may be overwritten. -->

## Archives

## Entries

### 2026-12-31

- **PR #60**: Remove the SDF runner's archive-to-build round trip
- **Issue #58** (closed): Remove the SDF runner’s archive-to-build round trip

### 2026-12-29

- **PR #56**: Run the top digital tests on the routed netlist with SDF delays
- **PR #55**: Check the digital layout with the PDK's own DRC and density decks
- **PR #51**: Share the TMDS device walk and generate SOA measurements once per request
- **Issue #52** (closed): Run the top digital tests on the routed netlist with SDF delays
- **Issue #53** (closed): Check the digital layout with the PDK's own DRC and density decks
- **Issue #48** (closed): Share the TMDS device walk and generate SOA measurements once per request
- **PR #49**: Record blocked output-stage retries and correct provisional SOA comparison

### 2026-12-26

- **PR #44**: sim(study): output-stage comparison for #3 (PDK finding, candidates, 28-corner evidence partial on fleet capacity)
- **PR #40**: docs(spec): update wording that describes the removed sim/harness modules
- **Issue #36** (closed): Update spec, roadmap, REUSE and #3 wording that still describes the removed sim/harness modules

### 2026-12-25

- **PR #42**: Remove the uncalled record_exists() helper from sim/harness/report.py
- **PR #34**: refactor(sim): remove unused waveform metric module and its tests
- **Issue #39** (closed): Remove the uncalled record_exists() helper from sim/harness/report.py
- **Issue #29** (closed): Remove sim/metrics.py and its tests: no caller outside its own test file
- **PR #37**: test(verification): run the top-level bench on the as-built gate netlist
- **PR #38**: refactor(sim): remove the caller-less scaffold modules from sim/harness
- **Issue #32** (closed): Run the top-level digital test suite on the as-built gate netlist
- **Issue #23** (closed): Remove the caller-less scaffold modules from sim/harness (2,691 of 3,108 lines)

### 2026-12-23

- **PR #25**: feat(flow): re-route on klt 0.10.10 and measure every path into the dividers

### 2026-12-22

- **PR #22**: feat(signoff): grade the TMDS block evidence in CI
- **Issue #21** (closed): Add a T1 signoff manifest that cites the committed DRC, LVS, ERC and STA reports, and grade it in CI

### 2026-12-21

- **PR #19**: docs: write the roadmap
- **PR #17**: feat(flow): clock-tree the generated half-rate clocks and re-record the sign-off on klt 0.10.9

### 2026-12-20

- **Issue #13** (closed): Retire the local ngspice grid executor after the klt lane workflow lands
- **PR #16**: refactor(sim): retire the local ngspice CLI and grid executor
- **PR #14**: feat: record the digital top's physical sign-off evidence and gate it
- **PR #9**: feat(sim): add sky130 TMDS lane driver schematic with 45-corner PVT evidence
- **Issue #1** (closed): Draft target specification, 1.8 V/3.3 V partitioning decision record, and porting plan from gf180-tmds-tx
- **PR #10**: docs: add proposed target spec, DR-0001 and reuse record
- **Issue #8** (closed): rtl/README.md clock table does not render: delimiter row has 5 cells, header has 4
- **PR #12**: docs: fix clock table delimiter row in rtl/README.md
- **PR #7**: feat: add pinned TMDS encoder/serializer and verified SKY130 digital top
- **Issue #4** (closed): Pin GF180 TMDS RTL and verify the four-lane digital handoff in CI
