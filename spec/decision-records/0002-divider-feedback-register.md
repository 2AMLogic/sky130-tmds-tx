# DR-0002: The divide-by-two's feedback register

Status: proposed

- **Status**: proposed. An implementation record that moves no limit. It
  amends row D6 of [`spec/target-spec.md`](../target-spec.md): the row said
  "one toggle flip-flop per lane", and now describes the two registers below;
  and it now also requires recovery and removal slack ≥ 0 on the feedback
  register's `RESET_B`, and the library's minimum pulse width on the clock pins
  of both divider registers, which the routed block does not meet at
  `ss_n40C_1v60` (worst -0.127 ns). D6's setup and hold limits, rate and corners, and rows
  C2 and C3, are unchanged. Because a spec row's text changes, it stays proposed until a ratifying pull
  request sets `Status: RATIFIED`, after the EE and market reviews; merging
  the pull request that adds this record does not ratify it.
- **Date**: 2026-12-24
- **Author**: builder agent (issue #5, by the operator's ruling of 2026-12-23,
  `r49-q62`: option `a`, a feedback register of each divider's own)
- **Decides**: how `rtl/tmds_serializer.v` closes its divide-by-two on
  `sky130_fd_sc_hd`, and why that file is no longer a byte-exact copy of the
  source block's.
- **Supersedes**: none. [`DR-0001`](0001-architecture-and-voltage-domains.md)
  section 6 keeps the clock contract: the block takes `clk_bit` and divides it
  by two internally.
- **Source block**: `2AMLogic/gf180-tmds-tx` at commit
  `88355642da7f81456837d66e126772418f4397b6`, whose
  `rtl/tmds_serializer.v` this repository had vendored byte-exact
  ([`REUSE.md`](../../REUSE.md)).

## Context

The source block's divide-by-two is one toggle flip-flop per lane. Its Q is
`clk_half`: it clocks the lane's half-rate registers, which makes it the root
of that lane's clock tree, and it is also an input of the NOR that drives the
flip-flop's own D. The toggle loop is a one-bit-period path at 742.5 MHz, and
it carries a clock-tree root as a load.

On sky130_fd_sc_hd at 1.6 V and -40 C that loop does not close. After the
clock-tree fix of klayout-tools#10098 and a corrected place-and-route request
(PR #25), three of the four loops miss setup at `ss_n40C_1v60`, by 0.017,
0.060 and 0.082 ns, with zero clock uncertainty and no derate
([`flow/README.md`](../../flow/README.md)). The clock-to-Q of the `dfxtp_1`
grows by about 14 ps per femtofarad on that net, and the three failing lanes
are the three whose root net has the most wire. Every other required path
passes at all six corners.

The operator chose between four ways out on 2026-12-23
([issue #5](https://github.com/2AMLogic/sky130-tmds-tx/issues/5)): a feedback
register of each divider's own (chosen), a half-rate clock supplied directly,
the divider moved into the custom analog domain, or more place-and-route runs.
The chosen option costs one register per lane, changes no port and no spec
limit, and leaves the minimum pulse-width finding on the 742.5 MHz clock pins
open; that finding is tracked in its own issue.

## Decision

Each serializer keeps `div_q`, the source block's register, as the signal that
drives `clk_half`. Its feedback comes from a second register, `div_fb_q`, and
no longer from `div_q` itself:

| Register | Reset | D | Drives |
|---|---|---|---|
| `div_q` | synchronous, `rst`, to 0 | `~(rst \| div_fb_q)`, the source block's NOR | `clk_half`, and nothing else |
| `div_fb_q` | asynchronous, `rst` on `RESET_B`, to 0 | `~div_fb_q`, one inverter | the NOR above, and its own inverter |

The toggle loop is `div_fb_q` through one inverter. `div_q` is a capture
register on a second one-bit-period path out of `div_fb_q`; it is the launch
register of none. The clock tree's root load leaves the loop.

`clk_half` is the waveform it was. Both registers leave reset at 0, so at the
first `clk_bit` edge after the release `div_q` takes 1, and it toggles at
every `clk_bit` edge after that: low in reset, a rising edge one bit period
after the release, then every two bit periods, the reset-defined phase the
block's STA constrains and [`rtl/README.md`](../../rtl/README.md) states. From
that edge on the two registers hold the same value at every edge. The
serializer's ports, the reduction and the reset contract are unchanged.

### Why the feedback register resets on `RESET_B`

Three forms were synthesized and routed while preparing this record. The
numbers are setup slack of the four loops at `ss_n40C_1v60`, the worst corner.

Only the third row is backed by committed reports. The first two rows come from
runs whose requests, netlists and reports are not committed and cannot be
reproduced from this repository, so their cell count and slacks are **not
evidence**. What rules those forms out without them is structural: cells with
identical inputs may be merged, and complementary D inputs leave a mapper free
to share a gate.

| Form | What the synthesizer built | Loops 0 / 1 / 2 / clk |
|---|---|---|
| Two registers, the same D, both reset synchronously (the option as ranked) | One register. Yosys merges cells with identical inputs, and the pinned `klt synthesize` has no setting that preserves a named register | not a route: 1013 cells, `assign div_q = div_fb_q` in the netlist |
| Both reset synchronously, `div_fb_q` to 1 and `div_q` taking `div_fb_q` | Two registers whose D inputs are each other's complement. ABC shares one gate and puts an inverter on the loop: -0.139 / -0.133 / -0.150 / -0.117 |
| **This record**: `div_fb_q` on `RESET_B` | Two registers with unrelated D: the loop is one inverter, `div_q`'s D the source block's NOR | +0.212 / +0.189 / +0.141 / +0.175 |

A synchronous reset on both registers forces the two D inputs to be each
other's complement, and a mapper is then free to build the cheaper inverter
inside the loop, which at this corner costs 0.24 to 0.34 ns against a 1.347 ns
period. With the reset on `RESET_B` the two D inputs share no gate, so no
mapper can put one between `div_fb_q` and its own D.

### The tightest required setup paths

With the loop closed, the tightest required setup path of the block at
`ss_n40C_1v60` is not in the divider. It is a half-rate register path of lane
clk, `u_ser_clk/_53_` into `u_ser_clk/_57_/D`, at **+0.019 ns** (row D5's
paths; [`flow/reports/sta.json`](../../flow/reports/sta.json)). Inside the
divider the tightest is `div_fb_q` into `div_q`'s D, at +0.041 ns, not a loop:

| Setup at `ss_n40C_1v60` (ns) | Lane 0 | Lane 1 | Lane 2 | Lane clk |
|---|---|---|---|---|
| Worst half-rate register path out of `_53_` | +0.067 | +0.040 | +0.083 | **+0.019** |
| `div_fb_q` -> `div_q` D | +0.082 | **+0.041** | +0.080 | +0.081 |

Both margins, with zero clock uncertainty and no derate, are inside the
0.076 ns by which earlier routes moved single loops (below). That spread was
measured on the loops of the previous netlist, not on these paths, so it does
not predict their movement; it does mean neither margin is **shown** to
survive another route. The result holds for the committed route and no other,
which is the standard this record applies to more place-and-route runs.

None of the slacks above is a margin once a source or derate model is applied.
[`flow/sensitivity/`](../../flow/sensitivity/) re-times the committed route
with `timing_derate` 0.95 early and 1.05 late. The 5 % is a sensitivity value
chosen here, not a figure `spec/` states.

| Path, with the 5 % derate | Lane 0 | Lane 1 | Lane 2 | Lane clk |
|---|---|---|---|---|
| Worst half-rate register path out of `_53_`, setup, `ss_n40C_1v60` (ns) | **-0.070** | **-0.085** | **-0.029** | **-0.096** |
| `div_fb_q` -> `div_q` D, setup, `ss_n40C_1v60` (ns) | +0.027 | **-0.016** | +0.025 | +0.027 |
| `rst` -> `div_fb_q` removal, `ss_n40C_1v60` (ns) | **-0.070** | +0.086 | +0.119 | **-0.071** |
| `rst` -> `div_fb_q` removal, `ss_100C_1v60` (ns) | **-0.043** | +0.128 | +0.205 | **-0.044** |

So under it the block's tightest required setup path at `ss_n40C_1v60` is
lane clk's half-rate path, at -0.096 ns, and all four lanes' half-rate paths
fail. In the divider the only setup failure is lane 1's `div_fb_q` -> `div_q`
path, at -0.016 ns. The divider rows are therefore not a block-wide derate verdict.
The derate report names the worst path of each capture clock, not every
failing endpoint: it counts 42 setup violations at `ss_n40C_1v60` against 12
without the derate. The removal miss also reaches `ss_100C_1v60`, where the
underated +0.003 and +0.004 ns cleared it.

Clock uncertainty could not be run the same way: `klt sta` applies it to the
primary clock only, so it does not reach `clk_bit`
([klayout-tools#10934](https://github.com/2AMLogic/klayout-tools/issues/10934)).
By arithmetic, a setup uncertainty comes off a single-cycle slack one for one:
any value above 0.019 ns fails the block's tightest required path, and any
above 0.041 ns also fails the divider's. Row C4's proposed 0.10 UI peak to
peak is 0.135 ns, a conservative upper bound on how much the interval between
two `clk_bit` edges can shorten; taking all of it, the four half-rate paths
(+0.019 to +0.083 ns) and the four `div_fb_q` -> `div_q` paths (+0.041 to
+0.082 ns) in the first table fail.

`rst` is the reset the half-rate registers of the same module already use
asynchronously. The release of `rst` is asynchronous to `clk_bit` in both
forms: the source block's `div_q` samples it against a one-bit-period setup
window, this record's `div_fb_q` additionally against one recovery time.
[`flow/README.md`](../../flow/README.md) records both at the slow corners
under the block's stated reset arrival, 0.5 ns after the `clk_pix` edge.

## Alternatives considered

- **Keep the RTL and try more place-and-route runs.** Rejected by the
  operator: three routes on the same netlist moved single loops by up to
  0.076 ns in both directions, so a pass would be placement luck with zero
  clock uncertainty.
- **Take a half-rate clock directly and drop the divider.** Removes the loops
  and the minimum pulse-width finding together, but changes the block's clock
  ports and spec rows D6 and C2, and needs a decision record and a tighter
  duty cycle (row C3). Not chosen at this stage.
- **Move the divide-by-two into the custom analog domain.** Also removes both
  findings, but adds a 742.5 MHz custom cell to the analog issue, which is
  itself waiting on a ruling. This is what the source block ratified for the
  same divide-by-two at 720p60
  ([gf180-tmds-tx DR-0014](https://github.com/2AMLogic/gf180-tmds-tx/blob/88355642da7f81456837d66e126772418f4397b6/spec/decisions/0014-serializer-rate-ceiling-and-microarchitecture.md),
  whose status line reads: "**Status: Accepted.** *DR-0017 (Proposed) makes
  the 480p / 135 MHz case below the only live operating point; the 720p60
  finding is dormant (deferred, no clock path).*"): its 10:1→2:1 reduction
  missed the half-rate period by 1.618 ns, and the divider moved with it
  because the two share a clock-tree root. So the source block's live answer
  is to run at a lower rate. This record keeps D6 at 742.5 MHz: the rate is
  this block's own target (row R1, from the README), DR-0001 rejected lowering
  it to fit an available clock, and retreating it is a spec change that this
  record does not make. The sibling's second reason applies here too: no clock
  source for the 742.5 MHz input is specified
  ([`spec/target-spec.md`](../target-spec.md) section 2.6). The sibling's
  timing miss was a liberty-arc floor estimate on `gf180mcu_fd_sc_mcu9t5v0` at
  `ss_125C_3v00`. On `sky130_fd_sc_hd` the routed block does not show it: the
  pixel-to-half-rate handoff has +0.371 ns of setup at `ss_n40C_1v60`
  ([`flow/README.md`](../../flow/README.md)) and the tightest half-rate
  register path +0.019 ns. Both are nonnegative without uncertainty or derate,
  so on that basis the reduction gives no reason to move the divider with it;
  under the 5 % derate above the half-rate paths fail. Neither shows the
  divider itself closes: its removal check fails and its tightest setup margin
  is +0.041 ns.
- **Two registers with the same D.** The option as ranked. Not buildable
  through the pinned flow: see the table above.
- **Both registers reset synchronously, with complementary D.** Built and
  routed in an uncommitted run (not evidence): the loop was one gate and one
  inverter and missed setup on all four lanes at `ss_n40C_1v60`.
- **A stronger divider (`dfxtp_2`) alone.** Leaves the worst lane at about
  zero, with the tree root still in the loop.
- **Retime the release of `rst` onto `clk_bit` inside the block.** This moves
  the removal check off the divider and onto a synchronizer that is not a
  clock-tree root. A delay of two bit periods is one whole `clk_half` period,
  so it would keep the odd-bit-period phase. One form was synthesized, routed
  and timed: a two-flop synchronizer per lane (asynchronous set by `rst`,
  synchronous release, `dfstp_2`), its output resetting both divider
  registers. No reset pin violated removal at any of the six corners, but
  setup failed at `ss_n40C_1v60`: by 0.394 to 0.420 ns from the synchronizer
  output into `div_q`'s D, and by 0.078 to 0.083 ns between the two
  synchronizer flops. **That form is ruled out.** It does not rule out others
  (another cell, placement or fan-out), which were not tried. Any such form
  still samples an asynchronous `rst` with `clk_bit` in its first flop: a miss
  there would no longer be one gate from the clock root, but could still move
  the release by one bit period. The route was a scratch run on a modified
  RTL, not simulated; its reports are not committed, so these numbers are not
  evidence.

## Consequences

- **`rtl/tmds_serializer.v` is an adapted copy, not a vendored file.** The
  entry moved from the vendored list of `reuse.lock.json` to `adapted`, and
  [`REUSE.md`](../../REUSE.md) records what changed. Every statement in the
  file's own header about the source block's library and decision records
  still describes that block.
- **Two one-bit-period paths per lane instead of one.** The loop through
  `div_fb_q`, and `div_fb_q` into `div_q`. Both are required paths of the
  timing gate, at all six corners.
- **One more reset check per lane, and it is the open one.** `div_fb_q` is
  clocked by `clk_bit`, which never stops, so the recovery and removal of its
  `RESET_B` are real checks against `clk_bit`. On the routed block the release
  of `rst` clears recovery by 0.841 ns or more (the least is lane 2 at
  `ss_100C_1v60`; 0.849 ns at `ss_n40C_1v60`) and misses removal by 0.020
  and 0.021 ns on two lanes at `ss_n40C_1v60`, under the block's stated reset
  arrival of 0.5 ns after the `clk_pix` edge; it clears removal by 0.003 and
  0.004 ns on the same lanes at `ss_100C_1v60`. The source block's `div_q`
  needed `rst` stable for a setup and a hold time around each `clk_bit` edge;
  this record's register needs it to stay high (the cell's `RESET_B` low)
  for a removal time after a rising one.
  Closing it is a change to the reset contract or to the partition, and is
  the operator's ([issue #5](https://github.com/2AMLogic/sky130-tmds-tx/issues/5)).
  Until then row D6 is not met and the timing gate of issue #5 does not pass.
- **The removal clause is timed at one arrival, not over the release rule.**
  [`rtl/README.md`](../../rtl/README.md) lets `rst` fall anywhere after `R_0`
  and settle by `R_0 + T`, so the earliest release it permits is `R_0` itself,
  an arrival of 0 ns. The constraints of record time 0.5 ns, so -0.020 and
  -0.021 ns are one point of that window, not its worst. Re-timed with `rst`'s
  earliest arrival at 0 ns
  ([`flow/sensitivity/`](../../flow/sensitivity/), `early-release`), removal
  fails on all four lanes at both slow corners:

  | Removal at 0 ns arrival (ns) | Lane 0 | Lane 1 | Lane 2 | Lane clk |
  |---|---|---|---|---|
  | `ss_n40C_1v60` | -0.520 | -0.353 | -0.316 | -0.521 |
  | `ss_100C_1v60` | -0.496 | -0.315 | -0.233 | -0.497 |

  On the committed route, row D6's removal clause at these two corners needs
  an earliest arrival of at least 0.522 ns after `R_0`. This record states the
  gap and does not change the release rule, which is part of the reset
  contract and the operator's (issue #5).
- **One more register per lane.** 1025 cells against 1013, 10 657.7 um²
  against 10 527.6 um², before place and route.
- **The minimum pulse-width finding stays open, on twice the pins.** The
  742.5 MHz clock pins of both divider registers miss the library's minimum
  pulse width at `ss_n40C_1v60`: eight pins, worst -0.127 ns, where the source
  block's single register had four. Row D6 requires this check, so it is a
  second reason D6 is not met; the timing gate does not test it. At that corner
  the 0.673 ns half period leaves at most 0.123 ns over the library's low-pulse
  minimum at its first table point (0.550 ns, `dfrtp_1`), not the 0.219 ns of the
  `ss_100C_1v60` budget, and the routed slack is -0.127 ns. The library's
  required width grows with the clock transition at the pin, and how much of
  the miss is that transition and how much is narrowing in the `clk_bit` tree
  is not analysed, so a clock-tree fix is not ruled out. Of the alternatives in
  this record, only the partition ones remove it. It is tracked in
  [issue #27](https://github.com/2AMLogic/sky130-tmds-tx/issues/27).
- **A removal miss on `div_fb_q` is a clock-root hazard, not only a phase
  shift.** The measured miss is removal. A release of `rst` that violates it
  can leave `div_fb_q` metastable, not merely at a clean old or new value.
  `div_fb_q` drives the NOR into `div_q`'s D, and `div_q` is the root of the
  lane's clock tree. If the metastability has not resolved in time for that
  capture, `div_q` can be disturbed in turn, and the worst case is a runt or
  late `clk_half` edge that corrupts any or all of the lane's half-rate
  registers. No metastability resolution or failure-rate analysis has been
  done, so this record puts no probability on it and the hazard is
  **unbounded**: neither an MTBF nor a design that removes it is offered.
- **A clean wrong value realigns the registers, not the phase.** If
  `div_fb_q` resolves cleanly but misses the first toggle, both registers take
  functions of its previous value: `clk_half` holds one half period for two
  bit periods and the two registers agree again at the next edge.
  `clk_half`'s phase relative to `clk_pix` stays shifted by one bit period
  until the next reset, which puts the block in the phase
  [`rtl/README.md`](../../rtl/README.md) records as outside the contract and
  unverified.

## Status notes

Proposed. Every number above is a reading of a committed report under
[`flow/reports/`](../../flow/reports/) or
[`flow/sensitivity/`](../../flow/sensitivity/), arithmetic on one, or of a
route taken while preparing this record and stated as such. The form with two
synchronous resets was
routed on the same pin, floorplan, seed and constraints as this record; its
reports are not committed, so its numbers, recorded here and in
[`flow/README.md`](../../flow/README.md), are not evidence.
