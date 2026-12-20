# flow

Synthesis, place-and-route and sign-off of the digital top
(`rtl/tmds_tx_digital.v`) at the 720p60 operating point, driven end to end
through `klt`. Every stage is a committed request document; every result is
the JSON envelope klt printed for it, unedited, under `reports/`.

**Read this first: the physical gates are closed and the timing gate is
not.** The block routes, is DRC-clean, matches its gate-level netlist
including power, and has one electrical island per supply. Timing closes at
five of the six corners. At `ss_n40C_1v60` eleven paths fail, all in the two
domains this library can barely serve at 742.5 Mb/s; they are listed below
with the numbers that show why. Nothing in this directory relaxes a clock or
a spec value to get there.

## What is here

| File | Stage | What it is |
|---|---|---|
| `request-synth-tmds_tx_digital.json` | `klt synthesize` | Yosys + ABC mapping to `sky130_fd_sc_hd`, both input clocks declared |
| `request-par.json` | `klt place-and-route` | OpenROAD floorplan to route, PDN on met1/met4/met5, repaired at the slowest corner |
| `request-sta-tmds_tx_digital.json` | `klt sta` | One routed DEF at six corners, propagated clocks, the four generated half-rate clocks |
| `tmds_tx_digital.sdc` | (compared by `klt sta`) | The constraints of record; `sdc_check` proves the request still says the same thing |
| `request-lvs-tmds_tx_digital.json` | `klt lvs` | Gate-level LVS against the as-built netlist, with the power/ground half of the compare |
| `request-drc-tmds_tx_digital.json` | `klt drc` | klt's curated sky130 rule deck on the routed GDS |
| `reports/erc-supply-spec.json` | `klt erc` | Supply spec generated from the P&R report by `klt erc --pnr-response` |
| `run_flow.py` | driver | Runs the stages in order, writes `reports/`, refuses to run on the wrong klt or stale selectors |
| `check_reports.py` | gate | Reads the committed reports and asserts each gate; stdlib, no klt, no PDK (runs in CI) |
| `reports/*.json`, `reports/*.json.gz` | evidence | The envelopes. LVS and ERC are klt-written deterministic gzip (megabytes of per-net and per-gate tables) |

The physical artifacts the later stages read are committed under
`../layout/` (see `../layout/README.md`), so every report names a committed
file and `klt <stage> --check` can re-verify it by hash.

## Running it

```bash
PDK=sky130A python3 flow/run_flow.py               # everything, ~6 minutes
PDK=sky130A python3 flow/run_flow.py --from sta    # reuse flow/build/ and layout/
PDK=sky130A python3 flow/run_flow.py --timing-gate # also exit 1 on the timing verdict
PDK=sky130A python3 flow/run_flow.py --check       # klt --check over the reports, no re-run
python3 flow/check_reports.py                      # the gate, on the committed reports
```

`--check` is the cheap verification: each `klt <stage> --check` re-hashes the
committed inputs its report names and compares them with what was recorded,
with no engine re-run. It works from a clean checkout (it stages the
committed synthesized netlist where the P&R report expects its input), and
at the commit this record was taken on all six stages report `match`.
`check_reports.py` needs no klt at all and is what CI runs.

`run_flow.py` checks the `klt` pin first (`layout/toolchain_pin.py`) and
stops if the build on `$PATH` is not the pinned commit. A host whose
provisioned `klt` has moved on is the case this guards: point `KLT` at the
pinned build rather than editing the pin to match the host.

```bash
KLT=/path/to/pinned/env/bin/klt PDK=sky130A python3 flow/run_flow.py
```

If `$PDK_ROOT` is unset the driver resolves it the way `klt` will and
exports it, because the containerised `openroad` only sees that mount
(klayout-tools#1868).

Exit codes of `run_flow.py`: `0` the flow ran and the evidence is intact,
`1` a structural gate or the evidence check failed (`2` with
`--timing-gate` if a required timing class fails too), `2` a stage, the
toolchain or the selectors could not run.

## The verdict of this record

Toolchain: klt `fb14bda6818d` (`layout/toolchain.json`), OpenROAD
`26Q3-1510-g6cb3f2b704`, Yosys `0.67+post`, open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (sky130A, recorded in every
report's `provenance.pdk`; this repository pins the klt commit, not the PDK).

| Gate | Where it is read | Result |
|---|---|---|
| Synthesis maps cleanly | `reports/synthesize.json` | 1013 cells, 10 527.6 um² (5 805.6 um² sequential), 276 registers; no latches, loops or multi-driven nets |
| P&R with a PDN | `power.pdn`, `power.tapcell_master` in `reports/place-and-route.json` | `true`, `sky130_fd_sc_hd__tapvpwrvgnd_1` at 14 um pitch, 270 tapcells, 1861 fillers; die 23 441.1 um², core 20 494.7 um²; routing DRC 0, antenna 0 |
| Timing, six corners | `reports/sta.json` | With zero clock uncertainty and no timing derate, **fails at `ss_n40C_1v60`** (11 paths, below) and is nonnegative at `ss_100C_1v60`, both `tt` and both `ff` corners |
| Gate-level LVS | `status` and `power_connectivity.status` in `reports/lvs.json.gz` | `match` and `match`; 3465 instances, `expected_nets` VPWR to VDD and VGND to VSS, nothing unchecked |
| DRC | `status` in `reports/drc.json` | `clean`, 0 violations, 106 rules over 20 layers (klt's curated deck, a partial transcription of the PDK's) |
| ERC supply read | `erc_status`, `nets[]`, `erc_coverage` in `reports/erc.json.gz` | `clean`, 0 findings; VDD, VSS, VPWR and VGND each one island; `erc.missing_tie:["nwell_tap"]` checked; stackup li1 to met5 covers every strap layer |

### Timing, corner by corner

All numbers are nanoseconds of slack from `reports/sta.json`, with
propagated clocks on the routed DEF, its OpenRCX SPEF, and the margin model
below. "Handoff" is the pixel-to-half-rate handoff, the thirty `tmds` to
`sh` paths (three data
lanes x ten bits; the clock lane has none), timed single-cycle against the
first `clk_half` edge one bit period after the `clk_pix` edge — tighter than
the design needs, since `sh` loads on the second edge. "Toggle" is the
divider's own loop, the only path on the 742.5 MHz clock.

| Corner | Toggle setup / hold | Handoff setup / hold | Paths the RTL or the clocks require that fail |
|---|---|---|---|
| `ss_n40C_1v60` | +0.220 / +0.832 | +0.157 / +1.622 | **11**: 8 half-rate register-to-register, 3 reset-release |
| `ss_100C_1v60` | +0.358 / +0.797 | +0.337 / +1.629 | 0 |
| `tt_025C_1v80` | +0.889 / +0.397 | +0.853 / +1.483 | 0 |
| `tt_100C_1v80` | +0.894 / +0.395 | +0.862 / +1.488 | 0 |
| `ff_n40C_1v95` | +1.062 / +0.253 | +1.047 / +1.431 | 0 |
| `ff_100C_1v95` | +1.062 / +0.253 | +1.044 / +1.438 | 0 |

The six corners are every `sky130_fd_sc_hd` corner the ratified supply and
temperature range maps onto (1.8 V +/- 10 %, -40 to 125 C): slow, typical
and fast process at two points each. `ss_n40C_1v60` is the worst one; at
1.6 V this library is slower cold than hot.

**The failing paths at `ss_n40C_1v60`.** The worst of each kind, as klt
names them:

- `u_ser_clk/_49_/Q -> u_ser_clk/_50_/D`, setup **-0.260** (eight such
  paths, -0.260 to -0.230, on all four lanes): `pix_dd` through the edge
  detector's `nor2b_1`, a fanout `buf_4` and the load multiplexer's select
  input into the next `sh` bit — a 2T = 2.694 ns register-to-register path.
  Its stage delays at this corner are 0.81 (clk-to-Q) + 0.25 to 0.33 + 0.37
  + 0.85 + 0.36 (setup), about 2.64 ns: 98 % of the period in cells alone,
  before any wire. What tips it over is clock skew: the launch register's
  `clk_half` arrives 1.63 ns after its edge and the capture register's
  1.33 ns, 0.29 ns against the path, because that clock has no tree (see
  the first tool gap below).
- `rst -> u_ser_0/_47_/D`, setup **-0.105** (three dividers, -0.105 to
  -0.080): the reset release reaching the divider's D pin within one bit
  period, which is the release rule `rtl/README.md` states. With `rst`
  arriving 0.5 ns after the `clk_pix` edge (this flow's assumption, below),
  0.85 ns remain for the reset tree, the NOR and the setup time, and they
  need about 0.95.

Both sit on floors of `sky130_fd_sc_hd` at 1.6 V and -40 C, which is why
they are recorded rather than iterated away: from the library's own tables
a `dfrtp_1` clock-to-Q is 0.86–0.91 ns there and a `mux2_2` select-to-output
0.61–0.92 ns, so the select path is 1.9 to 2.5 ns in cells alone depending
on edge polarity, and the divider's release path has one bit period to
share between an external register's clock-to-Q and its own logic. A tree
on the half-rate clock (the first tool gap below) would remove the 0.29 ns
of skew and might recover the first kind; the second needs a different cell
mix, or a change to the partition or the RTL — `rtl/` work, outside this
record's scope.

## What the STA constrains, and how to read it

**Clocks.** `clk_bit` (742.5 MHz, 1.3468013468 ns) and `clk_pix`
(74.25 MHz, 13.468013468 ns) are the two edge-aligned inputs, declared
ratio-exact (`clk_pix` = 10 x `clk_bit`) in every request. `clk_pix` is the
primary clock, so the I/O budgets are referenced to it.

**The generated clocks.** Each serializer derives `clk_half_x` on its
divide-by-two register (`u_ser_x/_47_`), declared in the STA request as
`generated_clocks` on those four Q pins with `-source clk_bit`. The phase
is the reset-defined one from `rtl/tmds_tx_digital.v`: `rst` falls after a
`clk_pix` edge, so the first `clk_bit` edge that sees it low is one bit
period later and every `clk_half` rises at odd multiples of T. OpenSTA
numbers source-clock edges **from 1** — edge 1 is the first rising edge at
time 0 — so the phase is `edges: [3, 5, 7]`: rising at T, falling at 2T,
next rising at 3T, period 2.693602694 ns. Two neighbouring spellings are
wrong and were measured to be: `edges [2, 4, 6]` puts the rising edge at
T/2, and `divide_by: 2` is the coincident-edge variant that the RTL's reset
contract excludes. The report confirms the result per corner: four
generated clocks, each 2.693603 ns with 14 clocked registers, and every
register in the design clocked (`unclocked_registers` 0).

**The handoff is timed conservatively.** The `sh` register loads on the
second `clk_half` edge after the `clk_pix` edge, because the edge detector's
`pix_edge` is its load enable; STA cannot see the enable and times the path
to the first edge, one bit period after launch. That tighter check passes
at all six corners, so no multicycle exception is taken on it.

**The two `multicycle_paths` entries change no setup check.** Both have
`setup: 1`, the default relationship. They exist because klt then reports
the worst setup and hold slack of exactly the selected paths, per corner:
entry 0 is the handoff measurement, entry 1 the divider toggle loop, which
is the only path on `clk_bit` and would otherwise be visible only as "no
violation". Their `hold: 1` moves each selection's hold check back by one
capture period; the check of record is the entry's `without` number, and
`check_reports.py` reads only that. `run_flow.py` refuses any other
multiplier, and the checker fails if `with` and `without` setup differ.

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
  violation on `clk_pix -> u_ser_x/_48_/D` at every corner (-0.32 to -1.01)
  because the data transition lands in the capture window by construction.
  That sample is a functional don't-care: `pix_edge` is `pix_d & ~pix_dd`,
  and at that edge `pix_dd` is already 1, so whatever `pix_d` captures
  there, the next load still happens on the correct edge. The samples the
  design does rely on — one and three bit periods after the `clk_pix` edge,
  a full bit period from the nearest transition — pass: setup is never
  violated and reset recovery on the same registers has +0.88 ns or more.
  A sign-off SDC would except the coincident pair alone; `klt sta` cannot
  express that (klayout-tools#10036).
- *Reset removal against a stopped clock.* The removal check on the
  half-rate registers' `RESET_B` (-0.11 to -0.49 at the `ss` corners) is
  taken against a `clk_half` edge that STA's periodic clock places just
  after the release. No such edge exists: the divider holds `clk_half` low
  while `rst` is asserted. Recovery on the same pins, the check that
  matters, has +0.88 ns or more at every corner.

**One limitation makes every cross-domain number optimistic or pessimistic
by the same amount.** OpenSTA cannot trace the master clock through the
divider's clock-to-Q arc (`STA-1062`, klayout-tools#10035), so each
generated clock carries no source latency: the `clk_bit` tree's delay to the
divider and the divider's own clock-to-Q are absent from its arrival: the
`clk_bit` tree is up to 0.24 ns at `tt` and 0.54 ns at `ss_n40C`, and the
divider's clock-to-Q (`dfxtp_1`, from the library's tables) adds 0.39–0.42
and 0.72–0.88. Setup into the half-rate domain
(the handoff, the sampler) is therefore reported more pessimistic than
silicon, hold into it less pessimistic, by that amount. The checks that
cross into the domain and count against the verdict have more than a bit
period of hold margin against this source-latency omission. The common
source latency cancels on same-clock paths such as the divider toggle loop
and the half-rate register-to-register paths.

**Clock margins.** This record uses zero clock uncertainty, no on-chip
variation (OCV) timing derate, and no explicit clock transition override.
`reports/sta.json` records `applied: false` for `clock_uncertainty`,
`timing_derate`, and `clock_transition`, and `check_reports.py` prints
all three settings. The +0.157 ns handoff setup and +0.220 ns divider
toggle setup at `ss_n40C_1v60` are slacks under that model. An uncertainty
budget for jitter and any required derates could change which corners have
nonnegative slack.

**Endpoint coverage.** Before classifying paths, the checker requires
`violating_endpoints.status: ok` and untruncated setup and hold lists whose
lengths agree with the reported violation counts at every corner. A corner
with an incomplete list makes the timing verdict unavailable and fails the
evidence check in both modes.

**Reported, not gated.** The `ser_*` outputs miss their assumed budget at
every corner (-0.52 to -2.02). In STA's model the word settles 1.0 ns after
its `clk_half` edge at `tt`, 0.7 ns at `ff` and 2.1 ns at the `ss` corners —
the half-rate clock's latency to the output register, that register's
clock-to-Q and the wire to the pin — and 2.1 ns is past the whole bit
period. The final multiplexer of issue #3 has to know that; whether it is
a failure is that multiplexer's requirement to state, which is why the
checker lists these paths as `budgeted` and keeps them out of the verdict.
The forwarded `clk_half_*` outputs lag their ideal edge by 0.4 ns at `ff`,
0.64 ns at `tt` and 1.3 ns — one bit period — at the `ss` corners, which
reads as -0.58 to -0.67 against the half-bit budget. A lag is a latency,
not a distortion: the output still toggles once per bit period.

## Tool gaps this record ran into

All filed against `2AMLogic/klayout-tools`, none worked around by leaving
the pinned request surface:

- [#10034](https://github.com/2AMLogic/klayout-tools/issues/10034) —
  `klt place-and-route` cannot declare generated clocks, so the four
  half-rate domains get no CTS and no timing repair and are absent from the
  in-flow corner sweep. This is the direct cause of the skew on the failing
  half-rate paths. The request compensates as far as it can: `pdk.corner`
  is the slowest corner so `repair_timing` sizes the two root-clock domains
  for it, `max_fanout: 10` and `max_transition_ns: 0.35` give
  `repair_design` a reason to buffer and strengthen the half-rate nets, and
  50 % utilization shortens wires. Those are the only knobs the request has
  for a domain it cannot name; the in-flow `corners[]` in the P&R report
  cover the root clocks alone and must not be read as this block's timing.
- [#10035](https://github.com/2AMLogic/klayout-tools/issues/10035) — a
  generated clock on a divider register's output has no source latency.
- [#10036](https://github.com/2AMLogic/klayout-tools/issues/10036) — no
  edge-specific multicycle or false path, and exception selectors cannot
  name top-level ports, so the sampler's coincident pair cannot be excepted
  on its own. (`klt sta` also rejects a `_comment` key that the other
  request documents accept, which is why the request's notes live in the
  SDC and here.)
- [#10037](https://github.com/2AMLogic/klayout-tools/issues/10037) —
  `sdc_check` cannot read a bus bit inside `[get_ports X[N]]`, so the 76
  bus-bit I/O lines of the SDC of record come back `unchecked` while
  `status` says `match`. `check_reports.py` asserts that exactly those
  lines are unchecked, so a scalar line dropping out of the comparison is
  caught rather than read as agreement.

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
