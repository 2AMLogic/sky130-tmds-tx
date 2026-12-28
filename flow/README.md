# flow

Synthesis, place-and-route and sign-off of the digital top
(`rtl/tmds_tx_digital.v`) at the 720p60 operating point, driven end to end
through `klt`. Every stage is a committed request document; every result is
the JSON envelope klt printed for it, unedited, under `reports/`.

**Read this first: the physical gates are closed and the timing gate is
not.** The block routes, is DRC-clean, matches its gate-level netlist including
power, and has one electrical island per supply. Every divide-by-two path has
setup to spare at all six corners, after the operator's ruling of 2026-12-23
gave each divider a feedback register of its own
(`../spec/decision-records/0002-divider-feedback-register.md`): the four
toggle loops, three of which missed setup on the previous record, have
+0.141 ns or more at `ss_n40C_1v60`. What fails is new with that register: its
reset. The release of `rst` onto the feedback register's `RESET_B` misses the
library's removal time by 0.020 and 0.021 ns on two lanes at `ss_n40C_1v60`,
and clears it by 0.003 and 0.004 ns on the same lanes at `ss_100C_1v60`,
under the block's stated reset arrival. Every other required path passes at
all six corners, with zero clock uncertainty and no derate. Nothing in this
directory relaxes a clock or a spec value to get there, and what to do about
that reset goes back to the operator (issue #5).

## What is here

| File | Stage | What it is |
|---|---|---|
| `request-synth-tmds_tx_digital.json` | `klt synthesize` | Yosys + ABC mapping to `sky130_fd_sc_hd`, both input clocks declared |
| `request-par.json` | `klt place-and-route` | OpenROAD floorplan to route, PDN on met1/met4/met5, the four generated half-rate clocks declared so each gets a clock tree, the reset's arrival declared so its release is timed, repaired at the slowest corner to a 0.1 ns margin |
| `request-sta-tmds_tx_digital.json` | `klt sta` | One routed DEF at six corners, propagated clocks, the four generated half-rate clocks, no timing exception; `report_instances` measures the handoff and the divider loops |
| `request-sta-divider-inputs.json` | `klt sta` | The same constraints on the same DEF and SPEF at the two slow corners, plus one path selection per startpoint of each divider's D (its toggle loop, and `rst`), so neither path hides the other |
| `tmds_tx_digital.sdc` | (compared by `klt sta`) | The constraints of record; `sdc_check` compares every line but the generated-clock and propagated-clock commands |
| `request-lvs-tmds_tx_digital.json` | `klt lvs` | Gate-level LVS against the as-built netlist, with the power/ground half of the compare |
| `request-drc-tmds_tx_digital.json` | `klt drc` | klt's curated sky130 rule deck on the routed GDS |
| `reports/erc-supply-spec.json` | `klt erc` | Supply spec generated from the P&R report by `klt erc --pnr-response` |
| `run_flow.py` | driver | Runs the stages in order, writes `reports/`, refuses to run on the wrong klt, stale selectors, a netlist in which a divider has lost a register or has its `clk_half` register back inside the toggle loop, a P&R request that declares other clocks or another reset arrival than the STA request, or a divider-input probe that is not the STA request plus its selections |
| `check_reports.py` | gate | Reads the committed reports and both committed netlists and asserts each gate, the divider's structure in the synthesized and the routed netlist included; stdlib, no klt, no PDK (runs in CI) |
| `reports/*.json`, `reports/*.json.gz` | evidence | The envelopes. LVS and ERC are klt-written deterministic gzip (megabytes of per-net and per-gate tables) |

The physical artifacts the later stages read are committed under
`../layout/` (see `../layout/README.md`), so every report names a committed
file and `klt <stage> --check` can re-verify it by hash.

## Running it

```bash
export KLT="uvx --from $(jq -r .klt_install layout/toolchain.json) klt" PDK=sky130A
python3 flow/run_flow.py                # everything, ~8 minutes
python3 flow/run_flow.py --from sta     # reuse flow/build/ and layout/
python3 flow/run_flow.py --timing-gate  # also exit 1 on the timing verdict
python3 flow/run_flow.py --check        # klt --check over the reports, no re-run
python3 flow/check_reports.py           # the gate, on the committed reports (no klt)
```

`--check` is the cheap verification: each `klt <stage> --check` re-hashes the
committed inputs its report names and compares them with what was recorded,
with no engine re-run. It works from a clean checkout (it stages the
committed synthesized netlist where the P&R report expects its input), and
at the commit this record was taken on all seven reports read `match`.
`check_reports.py` needs no klt at all and is what CI runs.

`run_flow.py` checks the `klt` pin first (`layout/toolchain_pin.py`) and
stops if the build on `$PATH` is not the pinned commit. The pin is the klt
`v0.10.10` release (`a798840becfa`), and the lines above build that commit in
a throwaway `uvx` environment rather than use the host's provisioned `klt`,
which is a later development build. A host whose `klt` has moved on is the
case the pin guards: point `KLT` at the pinned build rather than editing the
pin.

If `$PDK_ROOT` is unset the driver resolves it the way `klt` will and
exports it, because the containerised `openroad` only sees that mount
(klayout-tools#1868).

Exit codes of `run_flow.py`: `0` the flow ran and the evidence is intact,
`1` a structural gate or the evidence check failed (`2` with
`--timing-gate` if a required timing class fails too), `2` a stage, the
toolchain or the selectors could not run.

## The verdict of this record

Toolchain: klt `a798840becfa` (`v0.10.10`, `layout/toolchain.json`), OpenROAD
`26Q3-1510-g6cb3f2b704`, Yosys `0.67+post`, open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (sky130A, recorded in every
report's `provenance.pdk`; this repository pins the klt commit, not the PDK).

| Gate | Where it is read | Result |
|---|---|---|
| Synthesis maps cleanly | `reports/synthesize.json` | 1025 cells, 10 657.7 um² (5 905.7 um² sequential), 280 registers; no latches, loops or multi-driven nets; both registers of every divider present, the loop through the feedback register and the `clk_half` register outside it |
| P&R with a PDN, and with the generated clocks | `power.pdn`, `power.tapcell_master`, `generated_clocks[]`, `stages[cts].feedback_paths`, `timing_coverage` in `reports/place-and-route.json` | `true`, `sky130_fd_sc_hd__tapvpwrvgnd_1` at 14 um pitch, 275 tapcells, 1859 fillers; die 23 716 um², core 21 021.4 um²; four generated clocks of 2.6936 ns with 14 registers each, 0 registers no declared clock reaches; no generated clock root with a load on a path back into its own register; routing DRC 0, antenna 0 |
| Timing, six corners | `reports/sta.json`, `reports/sta-divider-inputs.json` | With zero clock uncertainty and no timing derate, **fails at `ss_n40C_1v60`** (the feedback registers' reset removal, below) and is nonnegative at the five other corners |
| Gate-level LVS | `status` and `power_connectivity.status` in `reports/lvs.json.gz` | `match` and `match`; `expected_nets` VPWR to VDD and VGND to VSS, nothing unchecked; both divider registers of every lane in the routed netlist, in the same structure |
| DRC | `status` in `reports/drc.json` | `clean`, 0 violations, 106 rules over 20 layers (klt's curated deck, a partial transcription of the PDK's) |
| ERC supply read | `erc_status`, `nets[]`, `erc_coverage` in `reports/erc.json.gz` | `clean`, 0 findings; VDD, VSS, VPWR and VGND each one island; `erc.missing_tie:["nwell_tap"]` checked; stackup li1 to met5 covers every strap layer |

Against the previous record (PR #25, on the same klt pin) the route has
24 324 um of wire (was 23 938), 64.9 % utilization (was 66.2), 3.42 mW
estimated (was 3.49) and 280 registers (was 276).

### Timing, corner by corner

All numbers are nanoseconds of slack from `reports/sta.json`, with
propagated clocks on the routed DEF and its OpenRCX SPEF, taken after
`read_spef` with no timing exception. "Handoff" is the pixel-to-half-rate
handoff: the worst path out of each of the thirty `tmds` character bit
registers (three data lanes x ten bits; the clock lane has none) into its
lane's `sh` register, timed single-cycle against the first `clk_half` edge
one bit period after the `clk_pix` edge, which is tighter than the design
needs since `sh` loads on the second edge. "Divider input" is the worst
required check that ends at an input of a divide-by-two register: a path
into either register's D (the toggle loop, the feedback register into the
`clk_half` register, or the reset release into either), or on the feedback
register's `RESET_B` its recovery or removal.

| Corner | Handoff setup / hold | Divider input setup / hold | Failing endpoints on required paths |
|---|---|---|---|
| `ss_n40C_1v60` | +0.371 / +1.642 | +0.041 / **-0.021** | **2**: the reset removal of the feedback registers of lanes 0 and clk |
| `ss_100C_1v60` | +0.571 / +1.644 | +0.152 / +0.003 | 0 |
| `tt_025C_1v80` | +0.947 / +1.493 | +0.725 / +0.273 | 0 |
| `tt_100C_1v80` | +0.966 / +1.498 | +0.741 / +0.270 | 0 |
| `ff_n40C_1v95` | +1.105 / +1.437 | +0.778 / +0.266 | 0 |
| `ff_100C_1v95` | +1.111 / +1.444 | +0.791 / +0.275 | 0 |

The six corners are every `sky130_fd_sc_hd` corner the ratified supply and
temperature range maps onto (1.8 V +/- 10 %, -40 to 125 C): slow, typical and
fast process at two points each. `ss_n40C_1v60` is the worst one; at 1.6 V
this library is slower cold than hot.

**Every path into each divider.** Each lane's divide-by-two is two
registers, so a worst-path report names only one of the paths that end at
each. `reports/sta-divider-inputs.json` measures each of them after
`read_spef` at both slow corners: sixteen per corner. Where a row ends at a
reset pin it carries two numbers, its recovery and its removal.

| Lane | Path | `ss_n40C_1v60` | `ss_100C_1v60` |
|---|---|---|---|
| 0 | `_66_` loop | +0.212 | +0.320 |
| 0 | `rst` -> `_66_/RESET_B` (recovery, removal) | +1.110, **-0.020** | +1.141, +0.004 |
| 0 | `_66_` -> `_51_/D` | +0.082 | +0.185 |
| 0 | `rst` -> `_51_/D` | +0.488 | +0.608 |
| 1 | `_66_` loop | +0.189 | +0.302 |
| 1 | `rst` -> `_66_/RESET_B` (recovery, removal) | +0.954, +0.147 | +0.966, +0.185 |
| 1 | `_66_` -> `_51_/D` | +0.041 | +0.152 |
| 1 | `rst` -> `_51_/D` | +0.532 | +0.646 |
| 2 | `_66_` loop | +0.141 | +0.261 |
| 2 | `rst` -> `_66_/RESET_B` (recovery, removal) | +0.849, +0.184 | +0.841, +0.267 |
| 2 | `_66_` -> `_51_/D` | +0.080 | +0.168 |
| 2 | `rst` -> `_51_/D` | +0.577 | +0.675 |
| clk | `_66_` loop | +0.175 | +0.288 |
| clk | `rst` -> `_66_/RESET_B` (recovery, removal) | +1.113, **-0.021** | +1.144, +0.003 |
| clk | `_66_` -> `_51_/D` | +0.081 | +0.178 |
| clk | `rst` -> `_51_/D` | +0.502 | +0.617 |

**The divider, and what the route shows.** Each serializer's divide-by-two
is two registers on `clk_bit`: `u_ser_x/_51_` is the source block's register
and drives `clk_half_x`, the root of that lane's clock tree; `u_ser_x/_66_`
is the feedback register that
`../spec/decision-records/0002-divider-feedback-register.md` added. The
toggle loop is `_66_` through one inverter. `_51_` takes
`~(rst | div_fb_q)`, the source block's NOR, from `_66_`, and launches no
one-bit-period path. `check_reports.py` reads that from both committed
netlists, the synthesized one and the routed one (`divider_registers`), and
the P&R report's `stages[cts].feedback_paths` is empty: klt found no load on
any generated clock's root net that starts a path back into its own
register. The previous record listed one per divider there and kept it off
the tree.

- *What the loops were.* Each loop closed through the register that drives
  `clk_half`, so its launch flop also drove the root buffer of the lane's
  clock tree: -0.017, -0.060 and -0.082 ns at `ss_n40C_1v60`, and the loops
  passed or failed on where the root buffer landed. With that load off the
  loop they have +0.141 to +0.212 ns there. The tightest required setup path
  is now the feedback register into the `clk_half` register's D, +0.041 ns on
  lane 1 at `ss_n40C_1v60`.
- *Three forms of the divider were routed on this pin*, with the same
  floorplan, seed and sign-off constraints. Setup slack of the four loops at
  `ss_n40C_1v60`:

  | Form | Loops 0 / 1 / 2 / clk | Committed |
  |---|---|---|
  | Two registers with the same D, both reset synchronously (the option as ranked) | not a route: synthesis merged them into one register, 1013 cells | no, not evidence |
  | Both reset synchronously, so the two D inputs are each other's complement | -0.139 / -0.133 / -0.150 / -0.117 | no, not evidence |
  | Feedback register reset on `RESET_B` (**this record**) | +0.212 / +0.189 / +0.141 / +0.175 | yes |

  The second form is why the feedback register resets asynchronously. With a
  synchronous reset on both registers their D inputs are complements, and the
  mapper builds one gate and an inverter, which it leaves on the loop: 0.24
  to 0.34 ns at this corner, against 0.10 to 0.20 ns on the other path out of
  the same gate. `../spec/decision-records/0002-divider-feedback-register.md`
  has the arithmetic. The first two forms were routed while preparing this
  record; their requests and reports are not committed, so their cell count and
  slacks are not evidence and cannot be reproduced from this repository.

**What still fails, and why it is held.** The feedback register is clocked by
`clk_bit`, which never stops, so its reset is checked against real clock
edges: recovery, which has +0.849 ns or more, and removal. Under the block's
stated reset arrival, 0.5 ns after the `clk_pix` edge, and with `clk_bit`'s
edges aligned to `clk_pix`'s, `RESET_B` rises 0.5 ns and one inverter after a
`clk_bit` edge. On lanes 0 and clk at `ss_n40C_1v60` that is 0.020 and
0.021 ns too soon for the library's removal time; on lanes 1 and 2 it clears
it by 0.147 and 0.184 ns, on the clock latency each lane's `clk_bit` leaf
happens to add. The check is real: a feedback register that left reset at
that earlier edge would put the first `clk_half` edge one bit period late.
Fixing it is not another run of this flow. Either the block states a later
earliest release for `rst` (the path has +0.849 ns of recovery to spend),
which is a change to the reset contract and the integrator's to make, or the
divider leaves the standard-cell domain, which also removes the minimum
pulse-width finding below. The P&R request's `hold_margin_ns` does not reach
it: the in-flow route stage reports +0.186 ns of worst hold slack, so its
hold repair found nothing to fix, and whether it times removal at all is not
analysed here. Both choices are the operator's (issue #5).

**One electrical check fails and is reported, not gated.** At
`ss_n40C_1v60` the library's minimum pulse width is violated on the eight
divider clock pins, both registers of each lane (worst `u_ser_1/_66_/CLK`,
-0.127 ns); the previous record had four. Row D6 requires this check, so it is
not met there; `--timing-gate` does not test it. The 742.5 MHz clock gives those
pins a 0.673 ns half period. At this corner the library's low-pulse minimum at
its first table point is 0.542 ns (`dfxtp_1`) and 0.550 ns (`dfrtp_1`), which
leaves at most 0.123 ns for duty distortion and buffer skew (the 0.219 ns of
`spec/target-spec.md`'s first-order budget is the `ss_100C_1v60` figure). The
routed block has -0.127 ns. How much of the difference is input transition and
how much is narrowing in the `clk_bit` tree is not analysed here, so a
clock-tree fix is not ruled out.
`max_transition`, `max_capacitance` and `min_period`
are clean against the library limits at every corner.

## What the STA constrains, and how to read it

**Clocks.** `clk_bit` (742.5 MHz, 1.3468013468 ns) and `clk_pix`
(74.25 MHz, 13.468013468 ns) are the two edge-aligned inputs, declared
ratio-exact (`clk_pix` = 10 x `clk_bit`) in every request. `clk_pix` is the
primary clock, so the I/O budgets are referenced to it.

**The generated clocks.** Each serializer derives `clk_half_x` on its
register that drives it (`u_ser_x/_51_`), declared as `generated_clocks` on
those four Q pins with `-source clk_bit` in both the P&R and the STA
request; `run_flow.py` refuses to route if the two requests declare
different clocks. The phase is the reset-defined one from
`rtl/tmds_tx_digital.v`: `rst` falls after a `clk_pix` edge, so the first
`clk_bit` edge that sees it low is one bit period later and every `clk_half`
rises at odd multiples of T. OpenSTA numbers source-clock edges **from 1**:
edge 1 is the first rising edge at time 0, so the phase is `edges: [3, 5, 7]`:
rising at T, falling at 2T, next rising at 3T, period 2.693602694 ns. Two
neighbouring spellings are wrong and were measured to be: `edges [2, 4, 6]`
puts the rising edge at T/2, and `divide_by: 2` is the coincident-edge
variant that the RTL's reset contract excludes. The P&R report confirms the
declaration took (`generated_clocks[]`, `timing_coverage.unclocked_registers:
0`) and the STA report confirms the result per corner: four generated
clocks, each 2.693603 ns with 14 clocked registers, every register clocked.

**Each generated clock carries its traced source insertion.** OpenSTA
propagates `clk_bit` through the divider, so each half-rate clock starts at
its divider's `clk_bit` insertion plus clock-to-Q. Every `generated_clocks`
row has `warnings: []` (no `STA-1062`). This record sets no
`source_latency_ns` and needs none.

**The handoff is timed conservatively, and the request carries no timing
exception.** The `sh` register loads on the second `clk_half` edge after the
`clk_pix` edge, because the edge detector's `pix_edge` is its load enable;
STA cannot see the enable and times the path to the first edge, one bit
period after launch. That tighter check passes at all six corners, so no
multicycle exception is taken on it. The handoff and the divider loops are
measured through `report_instances` instead: the worst path out of each of
the thirty character bit registers is the handoff into its shift register,
and the worst required check into each divide-by-two register is a path into
its D or, on the feedback register, its reset recovery or removal.
`check_reports.py` gates on those numbers, setup and hold, and `run_flow.py` refuses any `multicycle_paths` entry in this request.

**The divider-input probe is a second request for that reason.** klt has no
read-only query for one startpoint into one endpoint
(klayout-tools#10679), so `request-sta-divider-inputs.json` selects each path
with a single-cycle `multicycle_paths` entry (`setup: 1, hold: 1`). The
number read is `setup_slack_ns.without`, from a session where that entry was
never applied, and on a reset pin `hold_slack_ns.without`, its removal.
`run_flow.py` refuses the probe if anything but the corners, the reporting
fields and those sixteen entries differs from the STA request.
`check_reports.py` requires `sdc_check` to find exactly those entries as the
difference from the SDC of record. The hold numbers of the data paths in that
session are relaxed by the entries and are not read.

**I/O budgets are assumptions, not ratified requirements.** Nothing in
`spec/` says when the pixel inputs arrive or what the final multiplexer of
issue #3 needs, so the flow assumes, and states in the SDC of record:

- `data_*`, `ctrl_*`, `de_*`: valid 2.0 ns after the `clk_pix` edge (one
  value for min and max: the source's clock latency is unknown, and a
  separate early-arrival figure would only measure that unknown against
  this block's own `clk_pix` tree).
- `rst`: deasserts 0.5 ns after the `clk_pix` edge, the release rule of
  `rtl/README.md` (a `clk_pix`-domain register driving it).
- `ser_*`: each word settles within 90 % of its bit period of the `clk_half`
  edge that launched it, which is the tightest pairing against `clk_pix`.
- `clk_half_*`: each forwarded edge lags its ideal time by at most half a
  bit period.

With those, the report has **no unconstrained endpoint** at any corner.
Without them there are 51: the registers fed by the pixel inputs and the
twelve outputs.

**Two classes of reported violation are properties of the model, and
neither is a path the design relies on.** Both are listed by
`check_reports.py` under `dont-care` and excluded from the timing verdict:

- *The sampler's coincident sample.* `pix_d` samples `clk_pix` on every
  `clk_half` edge. Five bit periods after each `clk_pix` edge, a `clk_half`
  edge coincides with `clk_pix`'s falling edge, and STA reports a hold
  violation on `clk_pix -> u_ser_x/_52_/D` at every corner (-0.34 to -1.24)
  because the data transition lands in the capture window by construction.
  That sample is a functional don't-care: `pix_edge` is `pix_d & ~pix_dd`,
  and at that edge `pix_dd` is already 1, so whatever `pix_d` captures
  there, the next load still happens on the correct edge. The samples the
  design does rely on (one and three bit periods after the `clk_pix` edge,
  a full bit period from the nearest transition) pass: setup is never
  violated, and reset recovery on the same registers has +0.834 ns or more
  (+0.600 ns or more on every half-rate register).
  A sign-off SDC would except the coincident pair alone; the pinned klt can
  (`false_path_edges`, klayout-tools#10036), and this record does not,
  because that is a change to the constraints of record outside the scope
  of the re-run.
- *Reset removal against a stopped clock.* The removal check on the
  half-rate registers' `RESET_B` (-0.01 to -0.07 at `ss_n40C_1v60`) is
  taken against a `clk_half` edge that STA's periodic clock places just
  after the release. No such edge exists: the divider holds `clk_half` low
  while `rst` is asserted. Recovery on the same pins, the check that
  matters, is the number quoted above. The feedback register's own removal is
  not in this class: `clk_bit` never stops, and that check counts.

**Clock margins: the decision.** This record uses zero clock uncertainty,
no on-chip-variation timing derate, and no clock transition override, and
that is a decision with a stated basis, not an omission.
`reports/sta.json` records `applied: false` for `clock_uncertainty`,
`timing_derate` and `clock_transition`, and `check_reports.py` prints all
three.

- *Jitter.* `spec/target-spec.md` section 2.6 states that, until a source
  meets rows C1 to C8, this block is verified with ideal clocks and
  identifies them in each evidence record; this is that identification. The
  proposed C4 bound on the source (0.10 UI peak to peak) maps to no STA
  uncertainty yet, because it bounds time-interval error over an unstated
  observation length, not edge-to-edge deviation, and `klt sta` applies an
  uncertainty to the primary clock alone. The margins above are therefore
  the whole budget a source and a derate model have to fit in: at
  `ss_n40C_1v60` the handoff has +0.371 ns of setup and +1.642 ns of hold,
  and the smallest divider-input **setup** margin on a required path is
  +0.041 ns (the feedback register into lane 1's `clk_half` register at
  `ss_n40C_1v60`).
- *Derates.* No OCV or on-chip-variation derate is stated anywhere in
  `spec/`, so none is applied. Whether this block needs one is an EE
  decision this record cannot take: the request takes `timing_derate`
  (`set_timing_derate -early/-late`) and the rerun is one command.
- *Clock transition.* The clocks are propagated, so every clock pin sees the
  slews of the routed tree; `clock_transition_ns` is an ideal-clock override
  that `klt sta` refuses together with `propagated_clock`, and there is
  nothing to assume.
- *Sensitivity, not the record.* `sensitivity/` re-times the divider paths of
  the committed DEF and SPEF with `timing_derate` 0.95 early / 1.05 late (a
  value chosen for the sensitivity, not one `spec/` states). Lane 1's
  `div_q` setup goes to -0.016 ns at `ss_n40C_1v60`, and the reset removal
  miss reaches -0.071 ns there and -0.044 ns at `ss_100C_1v60`. The gate does
  not read it; `spec/decision-records/0002` tabulates it. Re-run with
  `klt sta flow/sensitivity/request-sta-divider-inputs-derate.json --format
  json` on the pinned klt.
- *Earliest permitted release, not the record.* The constraints of record time
  `rst` 0.5 ns after the `clk_pix` edge, but the release rule of
  `rtl/README.md` permits it to fall right after that edge.
  `sensitivity/request-sta-divider-inputs-early-release.json` re-times the
  divider paths with `rst`'s earliest arrival at 0 ns (no derate, no
  `sdc_check`, since it differs from the SDC by design). Removal on the
  feedback registers then fails on all four lanes at both slow corners, down to
  -0.521 ns at `ss_n40C_1v60` and -0.497 ns at `ss_100C_1v60`. Re-run as above.

**Endpoint coverage.** Before classifying paths, the checker requires
`violating_endpoints.status: ok` and untruncated setup and hold lists whose
lengths agree with the reported violation counts at every corner. A corner
with an incomplete list makes the timing verdict unavailable and fails the
evidence check in both modes. The P&R report is held to the same standard
for its clocks: `generated_clocks[]` must name the four dividers at the
phase of record with 14 registers each, `timing_coverage.unclocked_registers`
must be 0, and `stages[cts].feedback_paths` must be empty: no generated
clock's root may carry a load on a path back into its own register. The
divider-input probe must carry all sixteen setup slacks and the four removal
checks, or the timing verdict is unavailable.

**Reported, not gated.** The `ser_*` outputs miss their assumed budget at
every corner (-0.62 to -2.60). In STA's model the word settles 0.9 ns after
its ideal `clk_half` edge at `ff`, 1.3 ns at `tt` and 2.7 ns at
`ss_n40C_1v60`: that clock's insertion (the divider's own, then its tree),
the output register's clock-to-Q and the wire to the pin. The final
multiplexer of issue #3 has to know that; whether it is a failure is that
multiplexer's requirement to state, which is why the checker lists these
paths as `budgeted` and keeps them out of the verdict. The forwarded
`clk_half_*` outputs lag their ideal edge by 1.1 to 1.3 ns at the two `ss`
corners, which reads as -0.42 to -0.61 against the half-bit budget, and pass
at the four others. A lag is a latency, not a distortion: the output still
toggles once per bit period.

**In-flow slack is not this block's timing.** `reports/place-and-route.json`
reports a worst setup slack of -0.35 ns and 28 violating endpoints at its
`route` stage. klt times that stage, its corner sweep and `spef_sta` with
ideal clocks although a clock tree exists (klayout-tools#10681): `klt sta` on
the same DEF and SPEF with `propagated_clock: false` returns the same worst
slack and count as `spef_sta`. The worst path there is reset recovery, which
passes with propagated clocks in the record above.

## Tool gaps this record ran into

All filed against `2AMLogic/klayout-tools`. The first six are closed in the
pinned release and are what this record is built on:

- [#10034](https://github.com/2AMLogic/klayout-tools/issues/10034), closed:
  `klt place-and-route` could not declare generated clocks, so the four
  half-rate domains had no CTS and no timing repair.
- [#10035](https://github.com/2AMLogic/klayout-tools/issues/10035), closed:
  source latency on a divider's generated clock. The engine traces it here.
- [#10036](https://github.com/2AMLogic/klayout-tools/issues/10036), closed:
  edge-specific timing exceptions (`false_path_edges`), not applied in this
  record, and port selectors on `multicycle_paths`, which the divider-input
  probe uses.
- [#10037](https://github.com/2AMLogic/klayout-tools/issues/10037), closed:
  `sdc_check` compares the bus-bit I/O lines. `check_reports.py` fails on
  any I/O line left unchecked.
- [#10097](https://github.com/2AMLogic/klayout-tools/issues/10097), closed:
  `klt sta` measured `multicycle_paths` slack before `read_spef`. It now
  measures after it, so the probe's slacks carry the extracted parasitics.
- [#10098](https://github.com/2AMLogic/klayout-tools/issues/10098), closed:
  CTS on a generated clock buffered the divider's own feedback path, and no
  pass timed or repaired the loop afterwards. The previous record's four
  failing loops were this.
- [#10908](https://github.com/2AMLogic/klayout-tools/issues/10908), open:
  `klt synthesize` merges two registers with the same D and the request has
  no field that preserves one. The option as ranked on issue #5 was not
  buildable through it.
- [#10909](https://github.com/2AMLogic/klayout-tools/issues/10909), open:
  `klt synthesize` cannot keep its area recovery from putting an inverter on
  a register's own feedback path. The second form of the divider was this.
- [#10910](https://github.com/2AMLogic/klayout-tools/issues/10910), open:
  the `route` stage reports a positive worst hold slack while sign-off STA
  finds a negative removal on a reset pin. The one failing path of this
  record is that check.
- [#10678](https://github.com/2AMLogic/klayout-tools/issues/10678), open:
  `klt place-and-route` takes one input delay for every port, relative to its
  first clock, where `klt sta` takes per-port budgets.
- [#10679](https://github.com/2AMLogic/klayout-tools/issues/10679), open:
  `klt sta` has no read-only query for a named startpoint to endpoint, so the
  probe declares single-cycle `multicycle_paths` entries and reads the slack
  measured without them.
- [#10681](https://github.com/2AMLogic/klayout-tools/issues/10681), open:
  the `route` stage of `klt place-and-route` times a design that has a clock
  tree with ideal clocks.
- [#10330](https://github.com/2AMLogic/klayout-tools/issues/10330), closed
  after the pinned release: two `klt sta` runs in one directory overwrite
  each other's scripts and lose path data. `run_flow.py` runs them in turn;
  do not run the two STA requests here at the same time.

## Structural power delivery (T1 item 11)

**Every `klt place-and-route` request in this directory carries a `power`
block, and every digital claim built on one is gated on three reads, not
one.** Without `request.power`, `klt place-and-route` still reaches
`target_stage: "route"` and reports `status: "ok"` having run no `tapcell`,
no `global_connect`, no `pdngen` and no filler placement — the routed DEF
has no `SPECIALNETS` section at all, and gate-level LVS still reports
`match`, because a signal-only compare has nothing to say about power. That
is the exact shape `sky130-fpga#41` and `sky130-usb2-phy#59` shipped with.

**`power.row_rail.emitted: true` in a response is not evidence of a PDN
either.** It is a `sky130_fd_sc_hd`-only routing-obstruction fallback
(klayout-tools issue #1442): a real, drawn row-rail shape that keeps the
router from treating a standard cell's own `VPWR`/`VGND` rail as open space
even when `request.power` was omitted entirely. It draws no strap grid, runs
no `tapcell`, and inserts no filler — `emitted: true` only means the
fallback fired, never that a PDN exists.

The three gates, and where each is read:

1. **`power.pdn: true`** in the P&R response, with a named tapcell master.
2. **`power_connectivity.status: "match"`** in a `klt lvs` response — which
   requires `reference.form: "gate-level-verilog"`, the only reference form
   for which `klt lvs` runs the power/ground half of the compare at all.
   Gate on **both** `status` and `power_connectivity.status`; the exit code
   reflects the signal verdict only.
3. **A `klt erc` supply read** declaring `power_net`/`ground_net` as
   `"kind": "supply"` over every strap layer, reporting one electrical
   island per supply and zero `missing_tie`.

`request-par.json` carries this PDK's default PDN strap geometry in its
`power` block (`VDD`/`VSS` plus `straps[]`: met1 followpins, met4 and met5,
listed bottom-to-top) — gate 1 above. The block needs no per-block edits to
it. Gate 2 is `request-lvs-tmds_tx_digital.json`: the reference is the
P&R's own as-built netlist (`write_verilog`, CTS buffers and resizes
included, never the pre-CTS synthesis netlist), and `expected_nets` maps the
cells' `VPWR`/`VGND` pins to the rails the PDN was drawn with. Gate 3 is
`reports/erc-supply-spec.json`: `klt erc --pnr-response` generates it from
the P&R report (every standard cell a supply pin alias away from the rail
name is declared with `same_net_as`, and the n-well tap is declared with a
dedicated licon1 to li1 on `VDD`), the driver validates it with
`klt erc --validate-spec` and runs it against the routed GDS with the
sky130 antenna table. `check_reports.py` re-reads all three from the
committed reports on every run.

On the ERC envelope's overall `status: "clean_partial"`: the `_partial` is
the antenna half, not the supply read. `sky130` publishes antenna ratios for
li1, met1 and met2 only, so those levels are graded (every gate passes; the
worst ratio is 29 % of its limit) and poly, met3, met4 and met5 have no
limit to grade against. The supply findings are `erc_status: "clean"`.
