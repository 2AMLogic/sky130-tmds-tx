# flow

Synthesis, place-and-route and sign-off of the digital top
(`rtl/tmds_tx_digital.v`) at the 720p60 operating point, driven end to end
through `klt`. Every stage is a committed request document; every result is
the JSON envelope klt printed for it, unedited, under `reports/`.

**Read this first: the physical gates are closed and the timing gate is
not.** The block routes, is DRC-clean, matches its gate-level netlist including
power, and has one electrical island per supply. Clock trees on the four
generated half-rate clocks closed the eight half-rate select paths that
previously failed at `ss_n40C_1v60`. Recovery of the other three paths
(reset release into the dividers) is unverified at the two slow corners.
Timing closes at the four `tt` and `ff` corners. At `ss_n40C_1v60` and
`ss_100C_1v60` the four divide-by-two loops fail setup. Each generated
clock tree buffers its divider's feedback gate, and at 1.6 V the two
inserted stages exceed the loop's timing budget.
Nothing in this directory relaxes a clock or a spec value to get there.

## What is here

| File | Stage | What it is |
|---|---|---|
| `request-synth-tmds_tx_digital.json` | `klt synthesize` | Yosys + ABC mapping to `sky130_fd_sc_hd`, both input clocks declared |
| `request-par.json` | `klt place-and-route` | OpenROAD floorplan to route, PDN on met1/met4/met5, the four generated half-rate clocks declared so each gets a clock tree, repaired at the slowest corner |
| `request-sta-tmds_tx_digital.json` | `klt sta` | One routed DEF at six corners, propagated clocks, the four generated half-rate clocks, no timing exception; `report_instances` measures the handoff and the divider loops |
| `tmds_tx_digital.sdc` | (compared by `klt sta`) | The constraints of record; `sdc_check` compares every line but the generated-clock and propagated-clock commands |
| `request-lvs-tmds_tx_digital.json` | `klt lvs` | Gate-level LVS against the as-built netlist, with the power/ground half of the compare |
| `request-drc-tmds_tx_digital.json` | `klt drc` | klt's curated sky130 rule deck on the routed GDS |
| `reports/erc-supply-spec.json` | `klt erc` | Supply spec generated from the P&R report by `klt erc --pnr-response` |
| `run_flow.py` | driver | Runs the stages in order, writes `reports/`, refuses to run on the wrong klt, stale selectors, or a P&R request that declares other clocks than the STA request |
| `check_reports.py` | gate | Reads the committed reports and asserts each gate; stdlib, no klt, no PDK (runs in CI) |
| `reports/*.json`, `reports/*.json.gz` | evidence | The envelopes. LVS and ERC are klt-written deterministic gzip (megabytes of per-net and per-gate tables) |

The physical artifacts the later stages read are committed under
`../layout/` (see `../layout/README.md`), so every report names a committed
file and `klt <stage> --check` can re-verify it by hash.

## Running it

```bash
KLT="uvx --from klayout-tools==0.10.9 klt" PDK=sky130A python3 flow/run_flow.py   # everything, ~7 minutes
KLT="uvx --from klayout-tools==0.10.9 klt" PDK=sky130A python3 flow/run_flow.py --from sta  # reuse flow/build/ and layout/
KLT="uvx --from klayout-tools==0.10.9 klt" PDK=sky130A python3 flow/run_flow.py --timing-gate  # also exit 1 on the timing verdict
KLT="uvx --from klayout-tools==0.10.9 klt" PDK=sky130A python3 flow/run_flow.py --check  # klt --check over the reports, no re-run
python3 flow/check_reports.py                      # the gate, on the committed reports
```

`--check` is the cheap verification: each `klt <stage> --check` re-hashes the
committed inputs its report names and compares them with what was recorded,
with no engine re-run. It works from a clean checkout (it stages the
committed synthesized netlist where the P&R report expects its input), and
at the commit this record was taken on all six stages report `match`.
`check_reports.py` needs no klt at all and is what CI runs.

`run_flow.py` checks the `klt` pin first (`layout/toolchain_pin.py`) and
stops if the build on `$PATH` is not the pinned commit. The pin is the klt
`0.10.9` release (`af4268097dde`), and the lines above run it from a
throwaway `uvx` environment rather than the host's provisioned `klt`, which is
a later development build. A host whose `klt` has moved on is the case the
pin guards: point `KLT` at the pinned build rather than editing the pin.

If `$PDK_ROOT` is unset the driver resolves it the way `klt` will and
exports it, because the containerised `openroad` only sees that mount
(klayout-tools#1868).

Exit codes of `run_flow.py`: `0` the flow ran and the evidence is intact,
`1` a structural gate or the evidence check failed (`2` with
`--timing-gate` if a required timing class fails too), `2` a stage, the
toolchain or the selectors could not run.

## The verdict of this record

Toolchain: klt `af4268097dde` (`0.10.9`, `layout/toolchain.json`), OpenROAD
`26Q3-1510-g6cb3f2b704`, Yosys `0.67+post`, open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (sky130A, recorded in every
report's `provenance.pdk`; this repository pins the klt commit, not the PDK).

| Gate | Where it is read | Result |
|---|---|---|
| Synthesis maps cleanly | `reports/synthesize.json` | 1013 cells, 10 527.6 um² (5 805.6 um² sequential), 276 registers; no latches, loops or multi-driven nets |
| P&R with a PDN, and with the generated clocks | `power.pdn`, `power.tapcell_master`, `generated_clocks[]`, `timing_coverage` in `reports/place-and-route.json` | `true`, `sky130_fd_sc_hd__tapvpwrvgnd_1` at 14 um pitch, 270 tapcells, 1838 fillers; die 23 441.1 um², core 20 494.7 um²; four generated clocks of 2.6936 ns with 14 registers each, 0 registers no declared clock reaches; routing DRC 0, antenna 0 |
| Timing, six corners | `reports/sta.json` | With zero clock uncertainty and no timing derate, **fails at `ss_n40C_1v60` and `ss_100C_1v60`** (the four divider loops at each, below) and is nonnegative at both `tt` and both `ff` corners |
| Gate-level LVS | `status` and `power_connectivity.status` in `reports/lvs.json.gz` | `match` and `match`; `expected_nets` VPWR to VDD and VGND to VSS, nothing unchecked |
| DRC | `status` in `reports/drc.json` | `clean`, 0 violations, 106 rules over 20 layers (klt's curated deck, a partial transcription of the PDK's) |
| ERC supply read | `erc_status`, `nets[]`, `erc_coverage` in `reports/erc.json.gz` | `clean`, 0 findings; VDD, VSS, VPWR and VGND each one island; `erc.missing_tie:["nwell_tap"]` checked; stackup li1 to met5 covers every strap layer |

The routed block is larger than the previous record by what the clock trees
cost: 23 538 um of wire (was 21 526), 3454 placed components (was 3465, the
fillers give up their rows to the tree buffers), 64.7 % utilization and
3.42 mW estimated (was 3.33).

### Timing, corner by corner

All numbers are nanoseconds of slack from `reports/sta.json`, with
propagated clocks on the routed DEF and its OpenRCX SPEF, taken after
`read_spef` with no timing exception. "Handoff" is the pixel-to-half-rate
handoff: the worst path out of each of the thirty `tmds` character bit
registers (three data lanes x ten bits; the clock lane has none) into its
lane's `sh` register, timed single-cycle against the first `clk_half` edge
one bit period after the `clk_pix` edge, which is tighter than the design
needs since `sh` loads on the second edge. "Divider input" is the worst path
into each divide-by-two register's D pin: its own toggle loop (`Q -> NOR ->
D`, the only logic on the 742.5 MHz clock) or the reset release into the same
pin, whichever is worse.

| Corner | Handoff setup / hold | Divider input setup / hold | Reported failing endpoints on required paths |
|---|---|---|---|
| `ss_n40C_1v60` | +0.552 / +1.382 | **-0.465** / +0.678 | **4**: the divider toggle loops |
| `ss_100C_1v60` | +0.747 / +1.416 | **-0.250** / +0.640 | **4**: the divider toggle loops |
| `tt_025C_1v80` | +1.042 / +1.374 | +0.435 / +0.571 | 0 |
| `tt_100C_1v80` | +1.062 / +1.378 | +0.457 / +0.561 | 0 |
| `ff_n40C_1v95` | +1.166 / +1.359 | +0.577 / +0.419 | 0 |
| `ff_100C_1v95` | +1.175 / +1.363 | +0.594 / +0.425 | 0 |

At the four corners that pass, the worst path into a divider's D is the reset
release (`rst -> u_ser_2/_47_/D`), so each toggle loop there has at least
that much setup margin. The six corners are every `sky130_fd_sc_hd` corner
the ratified supply and temperature range maps onto (1.8 V +/- 10 %, -40 to
125 C): slow, typical and fast process at two points each. `ss_n40C_1v60` is
the worst one; at 1.6 V this library is slower cold than hot.

**The failing paths: the divider toggle loops.** `u_ser_2/_47_/Q ->
u_ser_2/_47_/D`, setup **-0.465** at `ss_n40C_1v60` (-0.465 to -0.289 on the
four lanes; -0.250 to -0.114 at `ss_100C_1v60`). The loop is Q through the
NOR that combines it with `rst` back into its own D, one bit period long. The
clock tree the flow now builds on `clk_half_2` starts at that Q, and the
NOR's input is a load on the clock net like any other, so TritonCTS buffers
it: the routed netlist reads `Q -> clkbuf_0_clk_half_2 -> clkbuf_1_0__f_clk_half_2
-> nor2_1 -> D`, two `buf_4` stages for a single gate input. The stage
delays at `ss_n40C_1v60` are 0.667 (clock-to-Q) + 0.306 + 0.269 + 0.356 (NOR)
+ 0.214 (setup) = 1.812 ns against a 1.347 ns period. Without the two
buffers the loop has +0.110 ns; with them, -0.465. No buffer in the library
recovers it: from the library's own tables at this corner the smallest,
`buf_1` and `clkbuf_1`, still cost 0.17 to 0.31 ns each for a 2 fF load
depending on the input slew, against the 0.110 ns the loop has to spare. The
flow cannot repair it either: `repair_timing` for setup runs before CTS, when
the loop has no tree in it, and the `cts` stage runs only `repair_timing
-hold`. The fix is in the RTL or the partition (a divider whose feedback
does not ride the clock net, or a clock tree that leaves that one load
unbuffered, klayout-tools#10098), which is why it is recorded and returned,
not iterated.

**Recovery of the eleven previous setup failures at `ss_n40C_1v60`.**

- The eight half-rate register-to-register select paths (`u_ser_x/_49_/Q ->
  u_ser_x/_5?_/D`, -0.260 to -0.230 before) now have setup margin of at least **+0.022** at
  `ss_n40C_1v60`, +0.416 at `ss_100C_1v60`. The 0.29 ns of skew that tipped
  them over came from a clock with no tree; the skew across all six clocks
  is now 0.035 ns at that corner, and `repair_timing`, seeing the domain for
  the first time, sizes its cells for the slow corner.
- The three reset-release paths ran from `rst` to `u_ser_0/_47_/D`,
  `u_ser_2/_47_/D` and `u_ser_clk/_47_/D` (-0.105 to -0.080 ns before).
  At both slow corners, klt reports the feedback loop as the worst setup
  path into each of those pins. Both `instance_paths` and
  `violating_endpoints` select that loop. Recovery of the three reset paths
  remains unverified until post-SPEF setup slack is measured from `rst` to
  each pin at both corners.

**One electrical check fails and is reported, not gated.** At
`ss_n40C_1v60` the library's minimum pulse width is violated on the four
divider clock pins (4 pins, worst `u_ser_1/_47_/CLK`, -0.120 ns); it was
already so in the previous record and went unmentioned there. The 742.5 MHz
clock gives those pins a 0.673 ns half period against a 0.454 ns minimum,
and `spec/target-spec.md`'s first-order budget leaves the 0.219 ns between
them for duty distortion and buffer skew. Which stage of the `clk_bit` tree
spends it is not analysed here. `max_transition`, `max_capacitance` and
`min_period` are clean against the library limits at every corner.

## What the STA constrains, and how to read it

**Clocks.** `clk_bit` (742.5 MHz, 1.3468013468 ns) and `clk_pix`
(74.25 MHz, 13.468013468 ns) are the two edge-aligned inputs, declared
ratio-exact (`clk_pix` = 10 x `clk_bit`) in every request. `clk_pix` is the
primary clock, so the I/O budgets are referenced to it.

**The generated clocks.** Each serializer derives `clk_half_x` on its
divide-by-two register (`u_ser_x/_47_`), declared as `generated_clocks` on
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
propagates `clk_bit` through the divider: the launch line of every toggle
path at `ss_n40C_1v60` reads `clock source latency 1.038582`, which is the
`clk_bit` tree's 0.371 ns to that divider plus its 0.667 ns clock-to-Q, and
every `generated_clocks` row has `warnings: []` (no `STA-1062`). The
previous record stated that these clocks carried no source insertion
(klayout-tools#10035, since closed with an explicit `source_latency_ns`);
this record sets none and needs none.

**The handoff is timed conservatively, and the request carries no timing
exception.** The `sh` register loads on the second `clk_half` edge after the
`clk_pix` edge, because the edge detector's `pix_edge` is its load enable;
STA cannot see the enable and times the path to the first edge, one bit
period after launch. That tighter check passes at all six corners, so no
multicycle exception is taken on it. The handoff and the divider loops are
measured through `report_instances` instead: the worst path out of each of
the thirty character bit registers is the handoff into its shift register,
and the worst path into each divide-by-two register's D is its own loop or
the reset release. `check_reports.py` gates on those numbers, setup and
hold, and `run_flow.py` refuses any `multicycle_paths` entry. The previous
record selected the same paths with two such entries; klt measures an
entry's slack before `read_spef`, so those numbers carried no wire
parasitics (klayout-tools#10097), and the entries' hold multiplier relaxed
the very hold checks they were there to report.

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
  violation on `clk_pix -> u_ser_x/_48_/D` at every corner (-0.39 to -1.28)
  because the data transition lands in the capture window by construction.
  That sample is a functional don't-care: `pix_edge` is `pix_d & ~pix_dd`,
  and at that edge `pix_dd` is already 1, so whatever `pix_d` captures
  there, the next load still happens on the correct edge. The samples the
  design does rely on (one and three bit periods after the `clk_pix` edge,
  a full bit period from the nearest transition) pass: setup is never
  violated, and reset recovery on the same registers has +0.945 ns or more.
  A sign-off SDC would except the coincident pair alone; the pinned klt can
  (`false_path_edges`, klayout-tools#10036), and this record does not,
  because that is a change to the constraints of record outside the scope
  of the re-run.
- *Reset removal against a stopped clock.* The removal check on the
  half-rate registers' `RESET_B` (-0.02 to -0.82 at the `ss` corners) is
  taken against a `clk_half` edge that STA's periodic clock places just
  after the release. No such edge exists: the divider holds `clk_half` low
  while `rst` is asserted. Recovery on the same pins, the check that
  matters, is the number quoted above.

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
  `ss_n40C_1v60` the handoff has +0.552 ns of setup and +1.382 ns of hold,
  and the smallest divider-input **setup** margin among the four passing
  corners is +0.435 ns (`rst -> u_ser_2/_47_/D` at `tt_025C_1v80`).
- *Derates.* No OCV or on-chip-variation derate is stated anywhere in
  `spec/`, so none is applied. Whether this block needs one is an EE
  decision this record cannot take: the request takes `timing_derate`
  (`set_timing_derate -early/-late`) and the rerun is one command.
- *Clock transition.* The clocks are propagated, so every clock pin sees the
  slews of the routed tree; `clock_transition_ns` is an ideal-clock override
  that `klt sta` refuses together with `propagated_clock`, and there is
  nothing to assume.

**Endpoint coverage.** Before classifying paths, the checker requires
`violating_endpoints.status: ok` and untruncated setup and hold lists whose
lengths agree with the reported violation counts at every corner. A corner
with an incomplete list makes the timing verdict unavailable and fails the
evidence check in both modes. The P&R report is held to the same standard
for its clocks: `generated_clocks[]` must name the four dividers at the
phase of record with 14 registers each, and `timing_coverage.unclocked_registers`
must be 0, which a klt build without klayout-tools#10034 cannot report.

**Reported, not gated.** The `ser_*` outputs miss their assumed budget at
every corner (-0.71 to -2.65). In STA's model the word settles 0.9 ns after
its ideal `clk_half` edge at `ff`, 1.3 ns at `tt` and 2.8 ns at
`ss_n40C_1v60`: that clock's insertion, 1.97 ns at the slow corner (the
divider's own 1.04 ns source insertion, then its tree), the output
register's clock-to-Q and the wire to the pin. The final multiplexer of
issue #3 has to know that; whether it is a failure is that multiplexer's
requirement to state, which is why the checker lists these paths as
`budgeted` and keeps them out of the verdict. The forwarded `clk_half_*`
outputs lag their ideal edge by 0.4 ns at `ff`, 0.6 ns at `tt` and 1.1 to
1.2 ns at the two `ss` corners, which reads as -0.51 to -0.56 against the
half-bit budget at `ss_n40C_1v60`, -0.42 to -0.46 at `ss_100C_1v60`, and
passes at the four others. A lag is a latency, not a distortion: the output
still toggles once per bit period. In flow, the sweep in
`reports/place-and-route.json` (a global-route RC estimate, not extracted
parasitics) reports 24 setup violating endpoints at `ss_n40C_1v60` and none
at the other five corners (`ss_100C_1v60` at +0.001 ns); in-flow numbers are
not this block's timing, the `klt sta` record above is.

## Tool gaps this record ran into

All filed against `2AMLogic/klayout-tools`. The first four are closed in the
pinned release and are what this re-run is built on:

- [#10034](https://github.com/2AMLogic/klayout-tools/issues/10034), closed:
  `klt place-and-route` could not declare generated clocks, so the four
  half-rate domains had no CTS and no timing repair. `request-par.json` now
  declares them.
- [#10035](https://github.com/2AMLogic/klayout-tools/issues/10035), closed:
  source latency on a divider's generated clock. The engine traces it here.
- [#10036](https://github.com/2AMLogic/klayout-tools/issues/10036), closed:
  edge-specific timing exceptions (`false_path_edges`), not applied in this
  record.
- [#10037](https://github.com/2AMLogic/klayout-tools/issues/10037), closed:
  `sdc_check` compares the bus-bit I/O lines. `check_reports.py` now fails on
  any I/O line left unchecked.
- [#10097](https://github.com/2AMLogic/klayout-tools/issues/10097):
  `klt sta` measures `multicycle_paths` slack before `read_spef`. This is
  why the request carries no such entry and the handoff is measured through
  `report_instances` instead.
- [#10098](https://github.com/2AMLogic/klayout-tools/issues/10098): CTS on
  a generated clock buffers the divider's own feedback path, and no pass
  times or repairs the loop afterwards. This is the direct cause of the
  failing divider loops, and the reason the remainder goes back to the
  operator.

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
