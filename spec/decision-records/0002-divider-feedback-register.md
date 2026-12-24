# DR-0002: The divide-by-two's feedback register

Status: proposed

- **Status**: proposed. An implementation record: it decides no row of
  [`spec/target-spec.md`](../target-spec.md) and changes no bound. D6, C2 and
  C3 read the same before and after it. It stays proposed until a ratifying pull
  request sets `Status: RATIFIED`, after the EE review; merging the pull
  request that adds this record does not ratify it.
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
row, and leaves the minimum pulse-width finding on the 742.5 MHz clock pins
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

### The binding required path

With the loop closed, the tightest required setup path at `ss_n40C_1v60` is
not a loop but `div_fb_q` into `div_q`'s D:

| Path at `ss_n40C_1v60` | Lane 0 | Lane 1 | Lane 2 | Lane clk |
|---|---|---|---|---|
| `div_fb_q` -> `div_q` D, setup (ns) | +0.082 | **+0.041** | +0.080 | +0.081 |

+0.041 ns, with zero clock uncertainty and no derate, is inside the 0.076 ns
by which earlier routes moved single loops (below). That spread was measured
on the loops of the previous netlist, not on this path, so it does not predict
this path's movement; it does mean the margin is **not** shown to survive
another route. The result holds for the committed route and no other, which is
the standard this record applies to more place-and-route runs.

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
  Accepted): its 10:1→2:1 reduction missed the half-rate period by 1.618 ns,
  and the divider moved with it because the two share a clock-tree root. That
  miss was a liberty-arc floor estimate on `gf180mcu_fd_sc_mcu9t5v0` at
  `ss_125C_3v00`. On `sky130_fd_sc_hd` the routed block does not show it: the
  pixel-to-half-rate handoff has +0.371 ns of setup at `ss_n40C_1v60`
  ([`flow/README.md`](../../flow/README.md)), so the reduction gives no reason
  to move the divider with it. That does not show the divider itself closes:
  its removal check fails and its binding setup margin is +0.041 ns.
- **Two registers with the same D.** The option as ranked. Not buildable
  through the pinned flow: see the table above.
- **Both registers reset synchronously, with complementary D.** Built and
  routed; the loop is one gate and one inverter and misses setup on all four
  lanes at `ss_n40C_1v60`. Kept as the measured reason for `RESET_B`.
- **A stronger divider (`dfxtp_2`) alone.** Leaves the worst lane at about
  zero, with the tree root still in the loop.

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
  of `rst` clears recovery by 0.849 ns or more and misses removal by 0.020
  and 0.021 ns on two lanes at `ss_n40C_1v60`, under the block's stated reset
  arrival of 0.5 ns after the `clk_pix` edge; it clears removal by 0.003 and
  0.004 ns on the same lanes at `ss_100C_1v60`. The source block's `div_q`
  needed `rst` stable for a setup and a hold time around each `clk_bit` edge;
  this record's register needs it to stay low for a removal time after one.
  Closing it is a change to the reset contract or to the partition, and is
  the operator's ([issue #5](https://github.com/2AMLogic/sky130-tmds-tx/issues/5)).
  Until then the timing gate of issue #5 does not pass.
- **One more register per lane.** 1025 cells against 1013, 10 657.7 um²
  against 10 527.6 um², before place and route.
- **The minimum pulse-width finding stays open, on twice the pins.** The
  742.5 MHz clock pins of both divider registers miss the library's minimum
  pulse width at `ss_n40C_1v60`: eight pins, worst -0.127 ns, where the source
  block's single register had four. Only the partition alternatives remove
  it; it is tracked in
  [issue #27](https://github.com/2AMLogic/sky130-tmds-tx/issues/27).
- **A removal miss on `div_fb_q` is a clock-root hazard, not only a phase
  shift.** The measured miss is removal. A release of `rst` that violates it
  can leave `div_fb_q` metastable, not merely at a clean old or new value.
  `div_fb_q` drives the NOR into `div_q`'s D, and `div_q` is the root of the
  lane's clock tree. If the metastability has not resolved in time for that
  capture, `div_q` can be disturbed in turn, and the worst case is a runt or
  late `clk_half` edge that corrupts any or all of the lane's half-rate
  registers. No metastability resolution or failure-rate analysis has been
  done, so this record puts no probability on it.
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
[`flow/reports/`](../../flow/reports/) or of a route taken while preparing
this record and stated as such. The form with two synchronous resets was
routed on the same pin, floorplan, seed and constraints as this record; its
reports are not committed, and its numbers are recorded here and in
[`flow/README.md`](../../flow/README.md).
