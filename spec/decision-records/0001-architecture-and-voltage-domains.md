# DR-0001: Architecture and voltage domains

Status: proposed

- **Status**: proposed. Ratifies only with the pull request that carries it
  and `spec/target-spec.md`, after the EE and market reviews.
- **Date**: 2026-12-20
- **Author**: builder agent (issue #1)
- **Decides**: how the block is partitioned and why, for the rows of
  [`spec/target-spec.md`](../target-spec.md) that depend on it: E1, S1 to S3,
  D3 to D7, C1 to C8, and the operating conditions of its section 1.
- **Supersedes**: none
- **Source block**: `2AMLogic/gf180-tmds-tx` at commit
  `88355642da7f81456837d66e126772418f4397b6`, read for its architecture (its
  decision records DR-0002, DR-0003, DR-0012 and DR-0014) and for nothing
  device-level; see [`REUSE.md`](../../REUSE.md).

## Context

The source block is a TMDS transmitter with one 3.3 V supply: the encoder and
the serializer are synthesized on a 3.3 V standard-cell library, and a
current-steering 2:1 multiplexer and a current-steering driver, also on
3.3 V, follow them. At 720p60 its serializer could not close timing in that
library at 371.25 MHz and moved into the custom domain (its DR-0014).

sky130 offers different devices and the README fixes a different supply
split:

- a 1.8 V core, `sky130_fd_sc_hd` and the thin-oxide `sky130_fd_pr__*_01v8`
  family, for the digital partition (`VDD1V8`, 1.8 V ± 10 %);
- the 5 V thick-oxide family, `sky130_fd_pr__nfet_g5v0d10v5` and
  `pfet_g5v0d10v5`, for anything a pad can raise above the core rail;
- a high-voltage standard-cell library, `sky130_fd_sc_hvl`, whose output
  stage runs on a 3.3 V or 5 V rail.

The DVI termination is 50 Ω per leg to a 3.3 V rail, here `AVCC` at 3.3 V ±
5 %. An open-drain lane sinks its tail current through the sink's pull-ups, so
the pad of the conducting leg sits near `AVCC` − 0.4 V and the other at
`AVCC`. No thin-oxide terminal can be there: `CLAUDE.md` forbids exposing a
`sky130_fd_pr__nfet_01v8` drain to the 3.3 V pull-up and names the
thick-oxide output or cascode devices as the alternative.

Three facts decide the partition. Each is a reading or arithmetic, not a
simulation.

| Fact | Reading | Where it was read |
|---|---|---|
| The thin-oxide register floor is small enough for the half-rate clock | clock-to-Q 0.566 ns + setup 0.260 ns = 0.826 ns at the slow library corner; plus one `mux2_1` level 0.563 ns = 1.389 ns, against a 2.694 ns period at 371.25 MHz | `sky130_fd_sc_hd__ss_100C_1v60.lib`, first table point |
| The stock level shifter is too slow and too skewed for the data path | `sky130_fd_sc_hvl__lsbuflv2hv_1`, `A`→`X`: 2.314 ns rise, 0.681 ns fall, at its slow corner | `sky130_fd_sc_hvl__ss_100C_3v00_lowhv1v65_lv1v60.lib`, first table point |
| A thick-oxide gate can be driven from the core rail | gate oxide 11.6 nm, threshold 0.842 V at `tt` at zero body bias. The switch's overdrive is its gate voltage minus its source (the tail node) minus the threshold, so it is fixed by the tail-node voltage, which the driver design sets | the installed model `sky130_fd_pr__nfet_g5v0d10v5.pm3.spice`, `tt` corner |

All three were read on 2026-12-20 from the sky130A install built by
open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.

## Decision

### 1. Two voltage domains

| Domain | Rail | Range | What it holds |
|---|---|---|---|
| Core | `VDD1V8` | 1.62 V to 1.98 V | every synthesized cell, the 2:1 multiplexer and the buffer that drives the output device gates |
| Driver | `AVCC` | 3.135 V to 3.465 V | the pad-facing output switch pair and the tail current source |

`AVCC` is the sink's termination rail. It reaches this block through the
output pads, whether or not the block also has an `AVCC` supply pin for its
bias.

### 2. The partition boundary

> Everything from the pixel inputs through the three encoders, the clock-lane
> pattern, the 10:1→2:1 serializers and the divide-by-two that derives the
> half-rate clock is synthesized `sky130_fd_sc_hd` logic on `VDD1V8`; the
> 2:1 double-data-rate multiplexer is custom thin-oxide logic, also on
> `VDD1V8`; and the open-drain output switch pair, the tail current source and
> the pad-facing protection are custom analog, with thick-oxide devices
> between the pads and the core.

This differs from the source block in where the boundary falls. There, the
2:1 multiplexer is custom on the 3.3 V rail and the serializer joins it at
720p60. Here the serializer stays synthesized, because `sky130_fd_sc_hd`
closes the half-rate clock on the first-order budget (D5), and the 2:1
multiplexer stays on the core rail.

### 3. Device flavour per domain

| Devices | Flavour | Domain | Why |
|---|---|---|---|
| Encoder, clock pattern, serializers, divider | `sky130_fd_sc_hd` cells | `VDD1V8` | README: the digital core is `sky130_fd_sc_hd` |
| 2:1 multiplexer and the gate buffers | `sky130_fd_pr__nfet_01v8`, `pfet_01v8` | `VDD1V8` | only thin-oxide devices switch fast enough at 742.5 Mb/s with rail-to-rail 1.8 V outputs, and they never touch a pad |
| Output switch pair | `sky130_fd_pr__nfet_g5v0d10v5` | `AVCC` at the drains | the drains sit at up to 3.465 V |
| Tail current source | `sky130_fd_pr__nfet_g5v0d10v5` | `AVCC` through the lane | its drain is the switch pair's common source, the tail node. With switch gates at 1.62 V to 1.98 V and a threshold of 0.84 V or more (body effect raises it), that node must sit well below the gate voltage for the switches to conduct, so the tail device has little drain headroom; the voltage is left to the driver design (#3) |
| Tail-current bias | to be designed (#3): thin-oxide reference, mirrored into the thick-oxide tail device | `VDD1V8`, or `AVCC` if the block has that pin | — |

### 4. No level shifter and no current-steering stage in the data path

The 2:1 multiplexer is custom thin-oxide CMOS and drives the gates of the
thick-oxide output devices directly, at the `VDD1V8` level. A stock level
shifter would cost 2.3 ns on one edge, more than a whole unit interval at
742.5 Mb/s. A current-steering multiplexer on `AVCC` would add a static
current per lane to a power row that the four tail currents already fill
(`spec/target-spec.md`, section 2.4).

### 5. The output stage

An NMOS open-drain pair, steered by a tail current source in series, per lane:

- **Tail current.** The swing row sets a window of 8 mA to 12 mA through 50 Ω
  per leg. Where the nominal sits in that window is bounded by the power row
  and is left to the driver design, with the arithmetic of the spec's
  section 2.4 in view.
- **Bias.** A reference and mirror network generates the tail device's gate
  voltage. A reference built from thin-oxide devices can give the thick-oxide
  tail gate at most about 1.98 V, so the tail device is sized for that
  overdrive.
- **Disable.** `enable` at 0 turns the tail source and both switches off. The
  pads then rise to `AVCC` through the termination.
- **Fail-safe.** With the bias off, the series tail device interrupts the
  intended drive-current path. Check the pad-facing devices with the sink
  termination live in the unpowered test (spec section 3.7).

### 6. Clock contract

- **Inputs.** The pinned digital top takes a bit-rate clock and a pixel clock
  at exactly one tenth of it as inputs, and divides the bit-rate clock by two
  internally; the half-rate clock is 5× the pixel clock. Two alternatives are
  **not in the pinned RTL** and need implementation and their own decision
  record: a half-rate clock supplied directly to the serializers, and a pixel
  clock derived inside the top.
- **Double data rate.** The 2:1 multiplexer samples on both edges of the
  half-rate clock, so that clock's duty cycle is a timing parameter (C3). The
  block's own divide-by-two makes it 50 % by construction.
- **Reset.** The serializers and the multiplexers stay in reset until the
  clock source reports lock (C6).
- **Source.** The clock source is a sibling block and is not designed here.
  The interface is specified in C1 to C8 and compared against
  `2AMLogic/sky130-pll` at a commit; its RMS period jitter is not comparable
  with this block's peak-to-peak time-interval allocation (C4). Until a sibling meets it, the block is
  verified with an ideal clock source and every evidence record says so.

### 7. Operating conditions

- **Analog rows: G45.** Five process sections, three temperatures, three
  supply points, full factorial. The supply point is a pair: both rails at
  their minimum, nominal or maximum together.
- **G45+.** Rows that depend on both rails at once add the two
  anti-correlated pairs at the condition that was worst for the row.
- **Digital rows: STA-8.** Eight published Liberty corners, named in the
  spec, with the three gaps of the published set stated.
- **No Monte Carlo is mandated.**

### 8. Safe-operating-area ceilings

Every thin-oxide device stays within the signed ranges of S1 (1.98 V) and
every thick-oxide device within the signed ranges of S2 (5.5 V at the gate
and bulk, 10.5 V drain to source), with the polarity-correct sign of each
quantity, in the active, disabled, transition and unpowered states. These are
project limits, kept distinct from the published model-validity ranges, and a
result reports both and any excursion. The basis of each
figure is stated under the rows in the spec. No thin-oxide terminal connects
to a pad or to a net the pull-up can raise above `VDD1V8` (S3). The audit
lists every device, with transient overshoot included.

## Alternatives considered

- **One 3.3 V domain, as in the source block**, with the digital partition on
  `sky130_fd_sc_hvl`. Rejected: the README fixes the digital core at
  `VDD1V8`, its thick-oxide cells are slower than the core library's and
  371.25 MHz has not been shown to close in it, and every output would still
  cross into the core rail.
- **A current-steering 2:1 multiplexer on `AVCC`.** Rejected on power: a
  static steering current of 2 to 3 mA per lane adds 7 to 10 mW per lane to
  W1, which the four tail currents already fill.
- **A thick-oxide multiplexer with level-shifted inputs.** Rejected: the
  stock shifter's 2.3 ns rise exceeds a unit interval, and a custom shifter
  is a new block with its own mismatch and jitter, placed at the worst point
  to add either.
- **A thin-oxide switch pair under a thick-oxide cascode**, which `CLAUDE.md`
  also allows. Not chosen now: two devices in series spend headroom that the
  tail needs at the low end of `AVCC` and add a biased cascode node per leg.
  Kept as the fallback if the directly driven thick-oxide switch turns out
  too weak at 1.62 V gate drive on the slow corner.
- **A push-pull output with a pull-up device.** Rejected: DVI is open-drain
  current mode into the sink's termination; a pull-up would fight it and
  change what the swing row measures.
- **A supply axis on `AVCC` alone**, with `VDD1V8` at nominal. Rejected: the
  multiplexer's delay and the thin-oxide stress depend on `VDD1V8`.
- **A fully crossed grid, 135 conditions.** Rejected: the issue sets a
  45-corner analog matrix, and G45+ covers the pairs the pairing omits for
  the rows that need them.
- **Counting W1 only as power dissipated on chip.** Not decided here. Both
  readings are set out in the spec and the choice is a finding for
  ratification.
- **Lowering the target rate to fit the sibling PLL's band.** Rejected: the
  spec is not relaxed to match an available clock, and C1 states the lower
  endpoint already.

## Consequences

- **Wide output devices and tail headroom.** A thick-oxide switch gate driven
  at 1.62 V to 1.98 V, against a threshold near 0.84 V, leaves less overdrive
  than a 3.3 V gate would, and the overdrive shrinks as the tail node rises.
  The switch overdrive and the tail source's headroom are computed from the
  same tail-node voltage, which this record does not estimate. The switch
  pair is wide, its drain capacitance counts against P2, and its sizing and
  the tail-node voltage are the driver design's first task (#3).
- **Power is the binding row.** Four tail currents at `AVCC` nearly fill W1
  on their own. The nominal tail current sits at the bottom of the swing
  window under the literal reading of W1, which leaves little room above the
  swing floor across G45. The spec records this as finding 1.
- **The divide-by-two is the tightest standard-cell path.** At 742.5 MHz its
  clock has 0.219 ns between the half period and the library's minimum pulse
  width. A half-rate clock supplied directly would remove that path, but needs
  implementation, as section 6 states.
- **The clock source is a gap.** The external bit clock is 250 MHz at
  the lower endpoint and 742.5 MHz at 720p60. Both exceed `sky130-pll`’s
  200 MHz draft ceiling. The integrator must also supply the aligned pixel
  clock on the second input (C2).
- **The paired grid needs its own completeness check.** Each point sets both
  rails, and the mandated matrix is this grid. The lane workflow's
  `grid_errors` (`sim/tmds_lane_pvt.py`) checks a run against it when the
  record is written
  ([`DR-0003`](0003-grid-completeness-check.md)).
- **Timing evidence is post-route.** The handoff across the pixel-to-half-rate
  boundary is closed under extracted parasitics with the capture
  relationship the spec's section 3.9 defines (D7), not by the first-order
  budget.
- **The pad ring decides one open case.** With local supplies at 0 V and
  the sink termination live, the pad cell’s protection diode may back-power
  the local `AVCC` rail. Check that path when the pad cell from
  `2AMLogic/sky130-io-ring` is chosen.

## Status notes

Proposed. Every number above is a reading from a published library or model
file or arithmetic from the spec's rows; nothing is simulated. The
first-order timing budget is not an STA result: fan-out, clock-tree skew, wire
and clock uncertainty are not in it. Re-read the three facts if the PDK pin
changes.
