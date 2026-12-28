# sky130-tmds-tx target specification

Status: proposed

- **Status**: **proposed, not ratified.** Agents do not ratify their own
  spec. This document and its decision record `DR-0001`
  ([`decision-records/0001-architecture-and-voltage-domains.md`](decision-records/0001-architecture-and-voltage-domains.md))
  land marked *proposed*, and this draft stays proposed. Ratification is a
  merged pull request. When the draft is ready, the status line above is
  changed to `Status: RATIFIED` and pushed in the ratifying pull request
  **before** any review is requested. A separate EE review and a separate
  market review are then recorded against that head, the operator ratifies
  that reviewed head, and it is merged. A later push repeats the reviews on
  the new head.
- **Date**: 2026-12-20 (drafted from issue #1)
- **Written by**: builder agent (issue #1)
- **Block class**: mixed-signal. A synthesized `sky130_fd_sc_hd` digital
  partition (three DVI encoders, the clock-lane pattern and the 10:1→2:1
  serializers) on the 1.8 V core rail, and a custom thick-oxide open-drain
  current-mode driver on the 3.3 V rail.

| Ratification record | |
|---|---|
| Ratified by (human) | not yet |
| Date | not yet |
| Pull request | not yet |

This block is a **DVI-mode TMDS transmitter**. TMDS/DVI signaling is
unencumbered; the HDMI Adopter Agreement covers only the connector and
trademark. Nothing in this repository is HDMI-certified, HDMI-branded, or to
be described as an HDMI block.

## How to read this file

Every row has a target, a verification method, the PVT set it is graded over,
and whether it is deterministic or statistical. `—` means no value is set for
that column, not that one is implied.

- **Where the numbers come from.** Rows marked **README** restate a row of the
  `README.md` target table without change; those bounds are not relaxed here.
  Rows marked **proposed** are not in the README: each says how its number was
  derived or which sibling record it is carried from, and the reviewers decide
  whether it stands. Where arithmetic shows two README rows interacting, that
  is recorded in section 6 as a finding, not resolved by editing a number.
- **A row is a requirement, not a result.** No claim without a testbench.
  Verification methods: *bench* is cocotb + Icarus Verilog; *sim* is ngspice
  through `klt sim`; *sta* is `klt sta`; *layout* is `klt drc` / `klt lvs` /
  `klt extract`; *analysis* is arithmetic from stated inputs; *silicon* is a
  measurement in `measurements/`. An eye diagram is simulated and labelled so.
- **Published and unpublished numbers.** Where the PDK or a sibling does not
  publish a figure, the row says so and names how it will be obtained. Section
  2.3 gives the signed model-validity ranges from SkyWater’s device tables.
- **What was read of the standard.** DVI 1.0 (Digital Display Working Group,
  1 April 1999) is the citation for the signaling definition (DC-coupled,
  50 Ω per leg to 3.3 V) and for the encoding algorithm (section 3.3). The
  electrical row values are this repository's README targets. They are not
  transcriptions from the DVI text, which was not re-read for this draft.
- **Spec changes go through a decision record.** A result that misses a row
  is recorded as a miss; the row is not edited to match.

## 1. Operating conditions

### 1.1 Supplies and temperature

| Rail | Nominal | Tolerance | Range | What it powers |
|---|---|---|---|---|
| `VDD1V8` | 1.80 V | ±10 % | 1.62 V to 1.98 V | the synthesized digital partition and the custom 2:1 multiplexer |
| `AVCC` | 3.30 V | ±5 % | 3.135 V to 3.465 V | the rail the sink's 50 Ω termination returns to, and the rail the pad-facing thick-oxide devices are rated against |
| Temperature | — | — | −40 °C to 125 °C, sampled at −40, 27 and 125 °C | every row |

`AVCC` is the name for the 3.3 V rail in both of its roles: the sink's
termination rail, which feeds each lane's tail current through the external
50 Ω pull-ups, and the rail the driver's thick-oxide devices see. Whether the
block also brings `AVCC` onto a supply pin of its own, for the tail-current
bias, is the driver design's choice (`DR-0001`); if it does, that pin's
current is counted in row W1.

### 1.2 The analog grid, G45

Every simulated analog row is graded over **G45**: five process sections ×
three temperatures × three supply points = 45 conditions, as a full
factorial.

| Axis | Values | Source |
|---|---|---|
| Process | `tt`, `ff`, `ss`, `fs`, `sf` | the installed `sky130A` corner files `sky130_fd_pr__*__<corner>.corner.spice` |
| Temperature | −40, 27, 125 °C | README row "Supplies" |
| Supply point | **lo** (`VDD1V8` 1.62 V, `AVCC` 3.135 V), **nom** (1.80 V, 3.300 V), **hi** (1.98 V, 3.465 V) | both rails at their minimum, nominal or maximum **together** |

The supply axis is a pair: this block has two rails and a 45-point grid has a
three-point supply axis, so each point moves both rails together (`DR-0001`,
decision 7). The two anti-correlated pairs (`VDD1V8` lo with `AVCC` hi, and
the reverse) are therefore not in G45. Rows whose result depends on both
rails at once are marked **G45+** and additionally run those two pairs at the
G45 condition that was worst for the row.

**Rate axis.** Every analog row is graded at **742.5 Mb/s**, the top of the
range. Rows whose physics depends on the rate (E4 to E8, W1, W2) are also
graded at **250 Mb/s**. A result at one rate is not evidence for the other.

A fully crossed grid over both rails (three `VDD1V8` × three `AVCC`) would be
135 conditions. It is not mandated; G45+ covers the pairs that the pairing
omits.

### 1.3 The digital timing set, STA-8

The digital rows are graded with `klt sta` at eight published `sky130_fd_sc_hd`
Liberty corners: the nominal, the hottest published, and those that sit at or
beyond an edge of the `VDD1V8` window (section 1.1):

| Corner | Library | Role |
|---|---|---|
| `tt_025C_1v80` | `sky130_fd_sc_hd__tt_025C_1v80.lib` | nominal |
| `tt_100C_1v80` | `sky130_fd_sc_hd__tt_100C_1v80.lib` | typical, hottest published |
| `ss_100C_1v60` | `sky130_fd_sc_hd__ss_100C_1v60.lib` | slow, hot, low supply: the setup corner |
| `ss_n40C_1v60` | `sky130_fd_sc_hd__ss_n40C_1v60.lib` | slow, cold, low supply |
| `ff_100C_1v65` | `sky130_fd_sc_hd__ff_100C_1v65.lib` | fast, hot |
| `ff_n40C_1v65` | `sky130_fd_sc_hd__ff_n40C_1v65.lib` | fast, cold |
| `ff_100C_1v95` | `sky130_fd_sc_hd__ff_100C_1v95.lib` | fast, hot, high supply: the hold corner |
| `ff_n40C_1v95` | `sky130_fd_sc_hd__ff_n40C_1v95.lib` | fast, cold, high supply |

Three limits of the published set are stated, not hidden:

- **125 °C is not published.** The Liberty set stops at 100 °C. A 125 °C
  timing claim comes from SPICE or from a stated derate of the 100 °C
  libraries, and a result says which.
- **1.62 V and 1.98 V are not published.** The slow libraries sit at 1.60 V
  and the fast ones at 1.65 V and 1.95 V. 1.60 V is below the window floor
  and is conservative for setup; the `ff` libraries are within the window.
- **Typical is characterised at 25 °C**, not 27 °C.

### 1.4 Statistical rows

No Monte Carlo is mandated by this spec. Every row is deterministic over its
stated set. A mismatch-sensitive row (E2 swing, E5 intra-pair skew) may be
supported by a local-mismatch Monte Carlo run, which is labelled supporting
evidence and does not replace the G45 verdict.

## 2. Target tables

### 2.1 Rate, lanes and serialization

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| R1 | Rate per lane and pixel clock (**README**) | 250 Mb/s to 742.5 Mb/s per lane (UI 4.000 ns to 1.347 ns); pixel clock 25 MHz to 74.25 MHz at 10:1 | 1.485 Gb/s (1080p60, 148.5 MHz pixel clock); evaluated in section 5 | bench at both endpoints; sim at both endpoints; `sta` at the top of the range | G45 × rate; STA-8 | det. |
| R2 | Lanes (**README**) | 3 data lanes and 1 clock lane. The clock lane transmits the fixed DVI 1.0 clock-channel character `1111100000`, bit 0 first, which is a 50 % duty pattern at the pixel-clock rate | same | structural: netlist and LVS instance count; bench reconstructs the clock lane | n/a | det. |
| R3 | Serialization (**README**) | 10:1. A 10:1→2:1 loadable shift register in `sky130_fd_sc_hd`, then a custom 2:1 double-data-rate multiplexer | same | bench: bit 0 first, five ordered pairs per pixel period; design review | n/a | det. |

The VESA VGA 60 Hz timing (640×480, 25.175 MHz pixel clock, 251.75 Mb/s) lies
inside the R1 range, whose endpoints are stated as 250 Mb/s and 25 MHz.

### 2.2 Electrical: the driver

All outputs are measured into the test load of section 3.1: each pad loaded
with 50 Ω to `AVCC` and 1.5 pF to ground.

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| E1 | Supplies (**README**) | `VDD1V8` 1.8 V ± 10 %; `AVCC` 3.3 V ± 5 %; −40 °C to 125 °C (section 1.1) | — | defines G45; supply currents recorded in every sim | G45 | det. |
| E2 | Differential output swing `V_swing,diff` (**README**) | 800 mVpp to 1200 mVpp (400 mV to 600 mV single-ended) into 50 Ω per leg to `AVCC` | — | sim (section 3.2) | G45 | det. |
| E3 | Output high level and common mode (**proposed**) | the off leg sits at `AVCC` − 50 mV or higher; the common mode is `AVCC` − `V_se`/2 within ± 50 mV, where `V_se` is the single-ended swing | same | sim (section 3.2) | G45 | det. |
| E4 | Rise and fall time, 20 % to 80 % (**README**) | 75 ps ≤ `t_r`, `t_f` ≤ 0.40 UI (≤ 538 ps at 742.5 Mb/s) at `C_load` ≤ 1.5 pF. Both bounds are graded on both polarities: the minimum and the maximum of `t_r` and the minimum and the maximum of `t_f`, each over the pattern. The 75 ps floor is graded at the light-load case and the 0.40 UI ceiling at the 1.5 pF case (section 3.1) | ≤ 0.30 UI (≤ 404 ps at 742.5 Mb/s) | sim (section 3.3) | G45 × rate | det. |
| E5 | Intra-pair skew (**README**) | ≤ 0.15 UI (≤ 200 ps at 742.5 Mb/s) | ≤ 0.10 UI (≤ 135 ps at 742.5 Mb/s) | sim (section 3.4) | G45 × rate | det. |
| E6 | Inter-pair skew, lane to lane (**proposed**) | ≤ 0.20 UI (≤ 269 ps at 742.5 Mb/s) between any two lanes, data to data and data to clock | ≤ 0.15 UI | sim (section 3.4), all four lanes driven with aligned patterns | G45 × rate | det. |
| E7 | Simulated eye at the pad (**proposed**, carried) | with PRBS-7 on the data lanes: eye width at 0 V differential ≥ 0.75 UI, and eye height at the unit-interval centre ≥ 400 mV (half the E2 floor) | the same two figures at 1.485 Gb/s | sim eye diagram, labelled simulated (section 3.5) | G45 | det. |
| E8 | Jitter allocation (**proposed**, carried, informative) | at the pad, total time-interval error ≤ 0.25 UI peak to peak: clock source ≤ 0.10 UI (C4) and this block's own contribution ≤ 0.15 UI | — | this block's own part: sim with an ideal clock source, time-interval error against the ideal crossing grid (section 3.6) | G45 × rate | det. |
| E9 | Output disable state, high impedance (**proposed**) | with `enable` at 0 on a lane, its output devices and tail source are off and the pads rise to `AVCC` through the termination. Pad current into the lane: \|I_pad\| ≤ 10 µA per pad at 27 °C and ≤ 100 µA per pad over G45+, in every case of section 3.7: both pads swept together 0 V to `AVCC`, and a differential bias in both directions (one pad at `AVCC` with the other swept 0 V to `AVCC`, and the reverse) | same | sim, DC sweep per lane | G45+ | det. |

Provenance of the proposed rows:

- **E3** is derived from the open-drain topology. The off leg carries only
  residual current, and its level is `AVCC` less the drop that current makes
  in 50 Ω. 50 mV at 50 Ω is 1 mA, one eighth of the tail current at the E2
  floor.
- **E6** is an engineering proposal, 0.20 UI. It is not derived from the
  README's 0.15 UI intra-pair figure (E5), which it exceeds by a third, and
  not from a DVI 1.0 citation; the reviewers decide whether it stands. The four lanes run the same digital pipeline with the same latency
  (D3), so lane-to-lane skew comes from the analog lanes and the clock
  distribution, not from logic depth.
- **E7 and E8** carry the eye criterion and the jitter split of the source
  block, `2AMLogic/gf180-tmds-tx` (its decision records DR-0004 and DR-0013
  row 6) at commit `88355642da7f81456837d66e126772418f4397b6`. **E7 is a local
  adaptation**: the source row requires 200 mV of eye height across a 0.75 UI
  window that may sit anywhere in the unit interval. E7 here requires 400 mV
  at the fixed unit-interval centre and grades the 0.75 UI width separately
  at 0 V differential. 0.75 UI is 1 − 0.25 UI seen from the other side. The 0.25 UI total is a
  DVI-class figure that block records as informative, not re-derived from the
  DVI text.

E2 fixes the tail current: with 50 Ω per leg, `V_swing,diff` = 2 × 50 Ω ×
`I_tail`, so the swing window is a tail-current window of 8 mA to 12 mA. How
that window and the power row W1 fit together is set out under W1.

The picosecond figures of rows E4 and E5 are the README's: the UI bounds
rounded down at 742.5 Mb/s, where 0.40 UI is 538.7 ps and 0.15 UI is 202.0 ps.
At that rate a result is graded against the rounded figure; at every other
rate, against the UI bound.

### 2.3 Safe operating area

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| S1 | Thin-oxide devices (**proposed**) | on every `sky130_fd_pr__*_01v8` device, in every state (active, disabled, the transitions between them, and unpowered with the sink's termination live), as signed minima and maxima, where `V_XY` means the voltage at terminal X minus the voltage at terminal Y. NMOS: `V_GS`, `V_GD` in [−1.98, +1.98] V, `V_DS` in [0, +1.98] V, `V_BS` in [−1.98, 0] V. PMOS: `V_GS`, `V_GD` in [−1.98, +1.98] V, `V_DS` in [−1.98, 0] V, `V_BS` in [0, +1.98] V. Any excursion outside the range, including the sign, is reported with its device and state | — | per-device table of signed minima and maxima for each state (section 3.7), including transient overshoot | G45+ | det. |
| S2 | Thick-oxide devices (**proposed**) | on every `sky130_fd_pr__nfet_g5v0d10v5` and `pfet_g5v0d10v5` device, in the same states and with the same signed convention. NMOS: `V_GS`, `V_GD` in [−5.5, +5.5] V, `V_DS` in [0, +10.5] V, `V_BS` in [−5.5, 0] V. PMOS: `V_GS`, `V_GD` in [−5.5, +5.5] V, `V_DS` in [−10.5, 0] V, `V_BS` in [0, +5.5] V. Any excursion is reported as for S1 | — | same | G45+ | det. |
| S3 | No thin-oxide device at a pad (**CLAUDE.md**) | no `*_01v8` terminal connects to an output pad, or to any net that the 50 Ω pull-up to `AVCC` can raise above `VDD1V8` | — | structural: netlist review and LVS connectivity | n/a | det. |

S1 and S2 are project limits. The table below gives the signed operating
ranges in which SkyWater specifies each SPICE model as valid. SkyWater lists
three source-referenced voltages. For `V_GD`, record both extrema and grade
them against the project limit only. [SkyWater device tables](https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html)

| Device | `V_GS` (V) | `V_DS` (V) | `V_BS` (V) |
|---|---|---|---|
| `nfet_01v8` | [0, +1.95] | [0, +1.95] | [−1.95, +0.3] |
| `pfet_01v8` | [−1.95, 0] | [−1.95, 0] | [−0.1, +1.95] |
| `nfet_g5v0d10v5` | [0, +5.5] | [0, +11.0] | [−5.5, 0] |
| `pfet_g5v0d10v5` | [−5.5, 0] | [−11.0, 0] | [0, +5.5] |

S1 uses the 1.98 V upper end of the core rail. A thin-oxide NMOS at
`V_GS` = +1.98 V meets S1 but exceeds the published model range by 30 mV.
Record that excursion even when the device voltage follows the rail. S2 uses
the 10.5 V drain limit from the device class. The published drain range
extends to +11.0 V for NMOS and −11.0 V for PMOS. A thick-oxide NMOS with
`V_BS` = +1 V exceeds both upper limits of 0 V. The device tables give no
gate-oxide lifetime or SOA curve.

### 2.4 Power

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| W1 | Active total power (**README**) | ≤ 120 mW with 4 lanes active at 742.5 Mb/s, `tt`, 27 °C, nominal supplies, including driver tail currents | ≤ 85 mW | sim (section 3.8) | `tt`, 27 °C, nominal supplies, as the row states; reported over G45 | det. |
| W2 | Disable power (**proposed**) | with `enable` at 0 on all four lanes: the `AVCC`-sourced power, defined in section 3.8 as `AVCC` × (the `AVCC` pin current, if any, plus the sum of the lane termination currents), is ≤ 1 mW at `tt`, 27 °C, nominal supplies, and ≤ 10 mW at any G45 condition. The `VDD1V8` power in disable, including the digital core, is reported separately and not bounded | — | sim (section 3.8) | `tt`, 27 °C; G45 | det. |

W2 leaves `VDD1V8` unbounded in disable because the pinned digital RTL has no
clock gate: with the clocks running, its power in disable equals its power in
active video minus whatever clock gating an integrator adds. The proposed
figures are estimates from the off-state leakage of thick-oxide devices at
3.465 V; there is no README number behind them.

**Budget arithmetic for W1, which is not a result.** The row counts each
lane's tail current at `AVCC`, because that is the rail which supplies it
through the termination, wherever the 50 Ω physically sits. With `AVCC` at
3.3 V, four lanes draw 13.2 mW per milliampere of tail current:

| Tail current per lane (`tt`, 27 °C) | 8.0 mA | 8.5 mA | 9.0 mA | 9.09 mA | 10.0 mA | 12.0 mA |
|---|---|---|---|---|---|---|
| `V_swing,diff` (mVpp) | 800 | 850 | 900 | 909 | 1000 | 1200 |
| Four lanes at `AVCC` (mW) | 105.6 | 112.2 | 118.8 | 120.0 | 132.0 | 158.4 |
| Left for `VDD1V8`, the 2:1 multiplexers and the bias (mW) | 14.4 | 7.8 | 1.2 | 0 | −12.0 | −38.4 |

Three consequences, recorded for ratification in section 6:

- **The swing window is centred on 10 mA and the power row is not.** 800 to
  1200 mVpp is 1000 mVpp ± 20 %, and 1000 mVpp is 10 mA. At 10 mA the four
  tails alone draw 132 mW, above the 120 mW target.
- **The target pins the nominal tail current to the bottom of the swing
  window.** Leaving 10 mW for everything else allows at most 8.33 mA per lane,
  a nominal swing of 833 mVpp, 4 % above the E2 floor. E2 must then still hold
  ≥ 800 mVpp at every G45 condition, so the tail current may not fall more
  than about 4 % below nominal anywhere on the grid.
- **The 85 mW stretch is below the floor the E2 row sets.** Four lanes at the
  swing floor (8 mA) already draw 105.6 mW at `AVCC`. Counting only the power
  dissipated on chip, which leaves out the sink's resistors, the floor is
  92.8 mW (4 × 8 mA × 2.9 V). The stretch is below both.

### 2.5 Digital partition

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| D1 | Encoding function (**proposed**) | each data lane's encoder implements DVI 1.0 section 3.3, transition minimization then DC balancing, and emits the four control characters in blanking. Exhaustive against an independent golden model: 256 data words × 9 disparity states = 2304 vectors, and the 4 control tokens | — | bench | n/a | det. |
| D2 | DC-balance disparity compliance (**proposed**) | (a) on active video the encoder adds the number of ones minus the number of zeros in the emitted 10-bit character to the running disparity. The accumulator takes only the values −8, −6, −4, −2, 0, 2, 4, 6, 8 and is 0 in blanking and after reset; (b) at most 3 transitions among the 8 data-derived bits of every data character; (c) 460 distinct data characters, none equal to a control character; (d) the transmitted stream's cumulative disparity is reported against the bench's 5·√n sanity bound, with no fixed limit claimed | — | bench | n/a | det. |
| D3 | Serializer function and latency (**proposed**) | bit 0 first; five ordered 2-bit pairs per pixel period, the first pair on `ser` five bit periods after the launching pixel edge; the encoder's latency is 4 pixel clocks; all four lanes have the same latency | — | bench | n/a | det. |
| D4 | Encoder timing, pixel clock (**proposed**) | setup and hold slack ≥ 0 at 74.25 MHz (13.468 ns period), post-route with extracted parasitics | 148.5 MHz | `sta` | STA-8 | det. |
| D5 | Serializer timing, half-rate clock (**proposed**) | setup and hold slack ≥ 0 at 371.25 MHz (2.694 ns period), post-route with extracted parasitics | does not close at 742.5 MHz (below) | analysis now, `sta` when routed | STA-8 | det. |
| D6 | Divide-by-two, bit-rate clock (**proposed**) | `rtl/tmds_tx_digital.v` divides by two once per lane, with a toggle loop closed through a feedback register and a second register that repeats it and drives `clk_half` ([DR-0002](decision-records/0002-divider-feedback-register.md)): setup and hold slack ≥ 0 on each lane's divider at 742.5 MHz (1.347 ns period), post-route with extracted parasitics; and recovery and removal slack ≥ 0, against `clk_bit`, on the `RESET_B` of each lane's feedback register; and the library's minimum pulse width met on the `CLK` pins of both divider registers of each lane (**not met** on the routed block at `ss_n40C_1v60`: eight pins, worst −0.127 ns, [#27](https://github.com/2AMLogic/sky130-tmds-tx/issues/27)) | does not close at 1.485 GHz (below) | analysis now, `sta` when routed | STA-8 | det. |
| D7 | Pixel-to-half-rate handoff (**proposed**) | every path from the pixel-clock domain into the half-rate domain is timed as a related-clock path, with zero unconstrained paths. The half-rate clock is **5×** the pixel clock and the bit-rate clock 10×. After a pixel rising edge the half-rate rising edges fall at 1, 3, 5, 7 and 9 bit periods. (a) **Character load**: the capture is the half-rate edge at 3 bit periods, with setup and hold slack ≥ 0 against that capture and the 1-bit-period edge. (b) **Boundary detector**: the pixel clock is sampled on every half-rate edge; its rising edge is sampled 1 bit period later, and its falling edge, at 5 bit periods for a 50 % pixel clock, **coincides with a sampling edge**. That path is not claimed to have positive slack: it is a stated exception with its functional argument (section 3.9) | — | `sta` | STA-8 | det. |

D1 to D3 restate what the ported benches under `verification/` verify
(`verification/README.md`), pinned from `2AMLogic/gf180-tmds-tx` at commit
`88355642da7f81456837d66e126772418f4397b6` (`REUSE.md`). The three
figures in D2 were re-derived for this spec from the vendored golden model
`verification/tmds_encoder/tmds_model.py` on 2026-12-20: the reachable
accumulator has nine states, the largest transition count within bits 7
through 0 is three, and there are 460 distinct data characters. From
disparity −8, for example, byte `0x00` emits `1111111111` and advances
the accumulator by 10 to +2. Each blanking symbol clears
the accumulator. Its control character still contributes to the line's
cumulative disparity in D2(d), including the control codes with disparity
−2 and +2.

**First-order timing budget, which is analysis and not an STA result.** Read
on 2026-12-20 from `sky130_fd_sc_hd__ss_100C_1v60.lib` (the sky130A install
built by open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`), first table
point: input transition 0.01 ns, load 0.5 fF.

| Item | Cell and arc | Value |
|---|---|---|
| Clock-to-Q | `dfxtp_1`, `CLK`→`Q`, worse of rise and fall | 0.566 ns |
| Setup | `dfxtp_1`, `D` against `CLK`, worse of rise and fall | 0.260 ns |
| One multiplexer level | `mux2_1`, `A0`→`X`, worse of rise and fall | 0.563 ns |
| Register-to-register floor | clock-to-Q + setup, no logic between | 0.826 ns |
| Floor plus one multiplexer | the serializer's shift-or-load path | 1.389 ns |
| Minimum clock pulse width | `dfxtp_1`, `CLK` | 0.454 ns low, 0.375 ns high |

| Clock | Period | Against | Slack |
|---|---|---|---|
| 371.25 MHz, serializer | 2.694 ns | 1.389 ns | + 1.305 ns (48 %) |
| 742.5 MHz, divide-by-two | 1.347 ns | 0.826 ns | + 0.521 ns (39 %) |
| 742.5 MHz, serializer (stretch) | 1.347 ns | 1.389 ns | **− 0.042 ns: does not close** |
| 1.485 GHz, divide-by-two (stretch) | 0.673 ns | 0.826 ns | **− 0.153 ns: does not close** |

Fan-out, clock-tree skew, wire and clock uncertainty are not in these numbers.
At 742.5 MHz the divider's clock sees a half period of 0.673 ns against a
minimum pulse width of 0.454 ns, which leaves 0.219 ns for duty distortion and
buffer skew on that pin. That is the `ss_100C_1v60` figure and not the worst
corner. At `ss_n40C_1v60`, at the same first table point, the low-pulse minimum
is 0.542 ns for `dfxtp_1` and 0.550 ns for `dfrtp_1` (the divider now has one of
each, [DR-0002](decision-records/0002-divider-feedback-register.md)), which
leaves 0.123 ns. On the routed block there is no headroom left at that corner:
the worst minimum pulse-width slack is **−0.127 ns**
([`flow/reports/sta.json`](../flow/reports/sta.json), row D6). The pixel-clock
domain has a 13.468 ns period against
the same 0.826 ns floor; its four-stage pipeline was cut for a library whose
floor was 3.12 ns, so no first-order risk is identified there and STA decides.
The stretch rate needs a split architecture, as the source block found for its
own library: neither a standard-cell divide-by-two at 1.485 GHz nor the
one-multiplexer serializer at 742.5 MHz closes.

### 2.6 Clock interface

This block specifies its clocks; it does not design the clock source
(`DR-0001`, decision 6). The comparison is against `2AMLogic/sky130-pll` at
`0fc541bd5a0455ff3db9e08406bbf848a8613946` (`spec/target-spec.md`, rows 2 to
4, 9, 14 to 16) and, as the alternative, `2AMLogic/sky130-adpll` at
`7a2bb5b4121bdfff86ae0fb633181db6ad494abf` (`README.md`). The comparison is
repeated when either sibling's band or jitter row is ratified or changes.

| ID | Requirement | This block: target / lower endpoint / stretch | `sky130-pll` at the cited commit | `sky130-adpll` at the cited commit | Fit |
|---|---|---|---|---|---|
| C1 | Frequencies | pixel clock 74.25 MHz / 25 MHz / 148.5 MHz. High-speed clock: bit-rate 742.5 MHz / 250 MHz / 1.485 GHz, which the pinned top divides by two; a half-rate clock 371.25 MHz / 125 MHz / 742.5 MHz supplied directly is an alternative that needs implementation (C2) | row 2: 10 to 200 MHz, draft, "not assumed to hold" | 200 MHz target, 400 MHz stretch | Both pixel frequencies fall in the PLL's draft band. The required bit clock exceeds its 200 MHz ceiling by 542.5 MHz at 720p60 and 50 MHz at the lower endpoint. With a direct half-rate input, 125 MHz would be in band and 371.25 MHz would still be above it. The ADPLL’s 400 MHz stretch is below 742.5 MHz. |
| C2 | Relationship | The pinned top (`rtl/tmds_tx_digital.v`) takes `clk_bit` and `clk_pix` from one source at an exact 10:1 ratio, with aligned rising edges and no cycle slips. Each serializer divides `clk_bit` by two internally (5× the pixel clock). A direct half-rate input or an internal pixel-clock divider would require an interface change and a decision record | one `CLK` output; a divided or doubled output is proposed work there (its #332, #339) | not specified | Open. The current top requires two related inputs. A single PLL output needs external clock generation or division to supply both ports with the specified phase |
| C3 | Duty cycle at the 2:1 multiplexer | 50 ± 2.5 %, a duty-cycle distortion of at most 0.05 UI (67 ps at 742.5 Mb/s). With a bit-rate clock supplied, the block's own divide-by-two makes this by construction and the input needs only 45 to 55 % | row 14: 45 to 55 %, draft | not specified | Fits through the divide-by-two. A half-rate clock supplied directly needs the tighter figure. |
| C4 | Jitter from the clock source | time-interval error ≤ 0.10 UI peak to peak on the clock the block receives, against its ideal edge grid: 135 ps at 742.5 Mb/s | row 9, ratified: period jitter ≤ 1.0 % RMS | ≤ 1 % RMS | **Not comparable.** RMS period jitter does not bound peak-to-peak time-interval error, which depends on the jitter spectrum and the observation length. The comparable measurement is the sibling's time-interval error, peak to peak over a stated edge count, on the output that feeds this block. No gap factor is claimed. |
| C5 | Levels | `VDD1V8`-domain CMOS, rail to rail: `V_OH` ≥ 0.9 × `VDD1V8`, `V_OL` ≤ 0.1 × `VDD1V8` | row 15, draft: the same levels | not specified | Fits in kind |
| C6 | Lock indication | a digital `lock`; the serializers and the 2:1 multiplexers are held in reset until it is asserted | row 16, draft: a `lock` output | not specified | Fits in kind |
| C7 | Reference and multiplication | `f` = N × `f_ref` with an integer N: 371.25 MHz = 15 × 24.75 MHz or 25 × 14.85 MHz; 742.5 MHz = 30 × 24.75 MHz | rows 3 and 4, draft: `f_ref` 1 to 25 MHz, N = 4 to 64 | integer N | Fits by arithmetic, if the band reaches |
| C8 | Output load | four serializers, their four divide-by-two flip-flops, four 2:1 multiplexers and three encoders; fixed at clock-tree design | row 15: its load is stated in its own record | not specified | Open |

**Clock-source gap.** Neither sibling specifies the 742.5 MHz bit-clock
input at 720p60. Even the 250 MHz bit clock at the lower endpoint is above
the PLL’s draft band. The LVDS consumer’s 500 MHz request falls 242.5 MHz
short at 720p60. An extension up to 500 MHz could cover the frequency of
a proposed 371.25 MHz half-rate input if the source can generate that exact
rate. The related pixel clock (C2), duty cycle (C3) and peak-to-peak
time-interval error (C4) still need verification. Until a source meets C1
to C8, this block uses ideal clocks for verification and identifies them in
each evidence record. [LVDS consumer request](https://github.com/2AMLogic/sky130-pll/issues/333)

### 2.7 Physical

| ID | Parameter | Target | Stretch | Verification | PVT | Type |
|---|---|---|---|---|---|---|
| P1 | Macro core area (**README**) | ≤ 0.35 mm² for 4 lanes and the digital encoder and serializer | ≤ 0.22 mm² | layout (section 3.10) | n/a | det. |
| P2 | Pad capacitance per output (**proposed**) | the block's own contribution, pad, ESD and driver drains extracted at the pad's DC bias, ≤ 1.0 pF of the 1.5 pF `C_load` of row E4, leaving ≥ 0.5 pF for package and receiver | — | layout: parasitic extraction of the drawn cell | extraction corners | det. |
| P3 | ESD target (**proposed**, carried) | HBM ≥ 2 kV and CDM ≥ 500 V, as design targets and not as results. The pad-facing protection comes from the `2AMLogic/sky130-io-ring` cells that frame this block | none. Fallback only, weaker than the target and not a stretch: HBM ≥ 1 kV, CDM ≥ 250 V, if the pad cell cannot reach the target | not provable by simulation: structural review, DRC and LVS; qualification is silicon | n/a | det. |
| P4 | Physical signoff (**proposed**) | DRC clean; LVS matched on signal and on power connectivity; ERC showing one island per supply and no missing tie, on both partitions | — | layout: `klt drc`, `klt lvs`, `klt erc`, per the three-gate rule in `flow/README.md` | n/a | det. |

P2's 1.0 pF split is an allocation, not a measured figure; no pad cell for
this block exists yet. P3 carries the targets of the source block (its
DR-0011, accepted) and of `sky130-io-ring` at `9f40317c57911a1264c4e3d18a9cd121dbb3ddc1`
(its row ESD.1). That sibling's I/O supply is 3.3 V ± 10 %, wider than this
block's `AVCC` ± 5 %: the two are different rails with different jobs, and a
pad cell taken from it is checked against `AVCC` = 3.465 V here.

## 3. Measurement definitions

These definitions are the contract every testbench for this block follows, so
that two benches cannot report two different numbers for one row.

### 3.1 Test load and stimulus

- **Load.** Each output pad is loaded with a 50 Ω resistor to an ideal `AVCC`
  source and an external capacitor to ground. The **total** pad capacitance
  is 1.5 pF, and the block's own on-chip pad capacitance (P2, from extraction
  or from the simulator's device capacitances) is counted once inside it: the
  external capacitor is 1.5 pF less that on-chip figure. The **light-load**
  case has no external capacitor, so the on-chip capacitance alone loads the
  pad. E4's 75 ps floor is graded at the light-load case and its 0.40 UI
  ceiling at the 1.5 pF total. 50 Ω is ideal: receiver tolerance
  is not modelled and is an assumption of every electrical row.
- **Stimulus.** The data lanes carry PRBS-7 (period 127): either as a byte
  sequence through the real encoder and serializer, or as a bit sequence from
  a bit-ideal source at the 2:1 multiplexer input in a driver-only bench,
  which the record labels. The clock lane carries its fixed character. The
  pattern runs for at least two full periods before any measurement window,
  and the window holds an integer number of unit intervals.
- **Rails.** One G45 point per run, taken from section 1.2.

### 3.2 Swing, high level and common mode (E2, E3)

With `v_od(t)` = `v`(OUTP) − `v`(OUTN) and a high or low level defined as the
mean of the middle 50 % of a unit interval:

- `V_swing,diff` = mean high level of `v_od` − mean low level of `v_od`,
  averaged over all unit intervals of the pattern.
- The single-ended swing `V_se` of a leg = that leg's mean high − mean low.
  Both legs are reported; E2's single-ended bound applies to each.
- E3's high level = the mean high level of each leg. The common mode = half
  the sum of the two legs' means, averaged over the high and the low state.

### 3.3 Rise and fall time (E4)

For each transition of `v_od`, from 20 % to 80 % of the difference between
that unit interval's steady-state levels, taken at its end and at the end of
the preceding interval. `t_r` is the 0-to-1 transition and `t_f` the 1-to-0
transition. The result reports, for each polarity, the minimum and the
maximum over the pattern, and E4 grades the minimum against 75 ps and the
maximum against 0.40 UI, so a 60 ps rising edge cannot be hidden by a 100 ps
one. For a matched
pair this equals the single-ended 20 % to 80 % time. The load alone gives a
time constant of 50 Ω × 1.5 pF = 75 ps and a single-pole 20 % to 80 % time of
104 ps at 1.5 pF, inside the row; the light-load floor is graded by the simulation.

### 3.4 Skew (E5, E6)

- **Intra-pair.** For each transition, the absolute difference between the
  instant OUTP crosses its own 50 % level and the instant OUTN crosses its
  own 50 % level; the row's value is the maximum over the pattern.
- **Inter-pair.** All four lanes are driven with time-aligned patterns. For
  every pair of lanes, the difference between their mean 50 % crossing
  instants of corresponding rising edges and of corresponding falling edges;
  the row's value is the largest over all pairs, the clock lane included.

### 3.5 Eye (E7)

`v_od` is folded over at least two pattern periods into an eye diagram, which
is labelled simulated.

- **Height** at the unit-interval centre: the minimum of `v_od` over all high
  bits minus the maximum over all low bits.
- **Width** at 0 V differential: the widest window, centred on the unit
  interval, in which every high bit keeps `v_od` > 0 and every low bit keeps
  `v_od` < 0, as a fraction of the unit interval.

Both are deterministic: no noise and no bit-error-ratio extrapolation.

### 3.6 This block's jitter (E8)

With an ideal clock source, the ideal crossing instant of every transition
is the unit-interval boundary of the pattern, at a fixed offset. For every
rising and every falling transition of `v_od`, the residual is the 50 %
crossing instant minus its ideal instant, with the common offset removed.
The row's value is the largest residual minus the smallest, over both
polarities together, in UI. Perfectly timed edges at 1, 3 and 5 UI therefore
report zero, not 4 UI.

### 3.7 Safe operating area (S1, S2, E9)

- **States and bias.** Run the active PRBS-7 pattern, steady disable
  (`enable` = 0), and both enable and disable transitions over G45+.
  For the fourth state, unpowered, hold `VDD1V8` and any local `AVCC`
  supply pin at 0 V. Use an independent live sink supply feeding each pad
  through 50 Ω. Run it at 3.135, 3.300 and 3.465 V for each of the five
  process sections and three temperatures. Measure the resulting pad voltages.
- **Per-device measurement.** For each thin- and thick-oxide instance at
  each condition, record the signed minimum and maximum of `V_GS`, `V_GD`,
  `V_DS` and `V_BS` separately for active, disabled, transitions (identify
  the direction), and unpowered operation. Use the instance’s netlist
  terminal order, including for `V_GD = V_G − V_D`. Include transient
  overshoot and undershoot.
- **Grading.** Compare each minimum to the lower bound and each maximum to
  the upper bound, first for S1 or S2 and then for each published
  model-validity range in section 2.3. Report each excursion with its device,
  state, condition, terminal pair, measured extreme and violated bound.
- **Pad current in disable (E9).** Three DC sweeps per lane, with the current
  into each pad recorded: both pads together from 0 V to `AVCC`; one pad held
  at `AVCC` while the other is swept from 0 V to `AVCC`; and the reverse. The
  two differential cases apply a voltage across any pad-to-pad leakage path,
  which the common sweep does not.

### 3.8 Power (W1, W2)

Supply currents averaged over an integer number of unit intervals, after
settling:

P_AVCC = `AVCC` × Ī(`AVCC` pin, if the block has one) +
`AVCC` × Σ over lanes of Ī_lane

P_core = `VDD1V8` × Ī(`VDD1V8`)

W1 grades P = P_core + P_AVCC. W2 grades **P_AVCC only** and reports P_core
separately.

where Ī_lane is the sum of the average currents through that lane's two 50 Ω
termination resistors, which is the tail current the sink's rail delivers.
W1 is taken at `tt`, 27 °C, nominal supplies, 742.5 Mb/s, all four lanes
active. W2 is P_AVCC with `enable` at 0 on all lanes and the clocks running.

### 3.9 Digital timing (D4 to D7)

- `klt sta` at each of the STA-8 corners, post-route, with extracted
  parasitics, on the routed digital top. The three clocks are modelled as
  related: bit-rate, half-rate (a divide-by-two of the bit-rate clock, so 5×
  the pixel clock) and pixel (one tenth of the bit-rate clock), with the
  phase that the top's reset-release rule fixes: half-rate rising edges at 1,
  3, 5, 7 and 9 bit periods after a pixel rising edge. The half-rate and
  pixel rising edges do not coincide.
- **Handoff, character load (D7a).** The serializers capture the encoder's
  character on the second `clk_half` rising edge after the launching
  `clk_pix` rising edge. Under the reset-release rule of
  `rtl/tmds_tx_digital.v` those two edges fall one and three bit periods after
  the launch, so the capture is three bit periods out (4.04 ns at 720p60). STA
  constrains these paths with setup against the three-bit-period capture, hold
  against the one-bit-period edge, and the clocks' alignment tolerance inside
  the clock uncertainty.
- **Handoff, boundary detector (D7b).** `rtl/tmds_serializer.v` samples
  `clk_pix` on every `clk_half` rising edge (lines 181 to 190). A 50 % pixel
  clock rises at offset 0 and **falls at offset 5, the same instant as a
  sampling edge**. The rising transition is sampled one bit period later and is
  timed as an ordinary path. The falling transition has no timing margin by
  construction. The record states that exception explicitly, with the
  functional argument that either sampled value at that edge produces no
  rising pixel-edge detection (the value at offset 7 is low in both cases),
  and shows it with a gate-level simulation that places the falling edge on
  each side of the sampling edge. It does not claim positive slack for that
  one transition. The record states the number of
  unconstrained paths, which is zero, and names any multicycle exception it
  used.
- A failing gate at the specified rate is recorded with its corner and path.
  The rate is not lowered and the constraints are not loosened to clear it.

### 3.10 Area (P1)

The sum of two committed measurements: the core area of the routed digital
partition, from the place-and-route report, and the bounding boxes of the
custom cells, from the extracted layout. Pad ring, fill and seals are
excluded. Until a layout exists the figure is "not yet measured".

## 4. Decisions this spec rests on

| Record | Decision |
|---|---|
| [`DR-0001`](decision-records/0001-architecture-and-voltage-domains.md) | two voltage domains and the partition between them; thick-oxide output stage and tail, thin-oxide multiplexer with no level shifter in the data path; the safe-operating-area ceilings; the clock contract; the 45-point grid with its paired supply axis |
| [`DR-0003`](decision-records/0003-grid-completeness-check.md) | wording only: what checks completeness of that grid today; no row or bound |

## 5. Stretch evaluation

The 1.485 Gb/s stretch is not promised and does not drive the architecture
before 720p60 closes.

| Item | At 1.485 Gb/s | Verdict |
|---|---|---|
| Standard-cell divide-by-two from a 1.485 GHz clock | 0.673 ns period against a 0.826 ns floor | does not close (D6) |
| One-multiplexer serializer at a 742.5 MHz half-rate clock | 1.347 ns period against 1.389 ns | does not close (D5) |
| Driver edge, 0.40 UI | 269 ps, against a 104 ps load time at 1.5 pF | closes on this arithmetic |
| Tail current and power | unchanged by rate | W1 and E2 interact as in section 2.4 |

The digital partition needs a split architecture at the stretch rate: a
shallower custom final stage fed by a wider synthesized word. That is not
designed now.

## 6. Findings and open items for ratification

1. **Power against swing (W1, E2).** Under the literal reading of W1 the
   nominal tail current is at most about 8.3 mA per lane, which leaves 4 %
   between the nominal swing and the E2 floor, and the 85 mW stretch is below
   what four lanes draw at the swing floor. The reviewers decide the
   accounting basis, whether the tail current is counted at `AVCC` or only as
   it is dissipated on chip, and whether the stretch stands. No figure is
   changed here.
2. **Clock source (C1 to C4).** The current ports require 742.5 and
   74.25 MHz at 720p60, or 250 and 25 MHz at the lower endpoint. The
   bit-clock input exceeds the PLL’s draft band at both endpoints. Its
   single output also leaves the related pixel input to the integrator.
   Filing these requirements alongside the LVDS request (#333 on
   `2AMLogic/sky130-pll`) remains open. Measure peak-to-peak time-interval
   error on the feeding output to evaluate C4.
3. **Timing corners (section 1.3).** 125 °C is not published for
   `sky130_fd_sc_hd`, and neither rail edge has a library. A 125 °C timing
   claim needs SPICE or a stated derate.
4. **Harness conformance.** A run of G45, with `AVCC` at ± 5 % paired with
   `VDD1V8`, is to count as the full matrix and is not to be recorded as a
   justified subset. Today the lane workflow's `grid_errors`
   (`sim/tmds_lane_pvt.py`) checks this: when a record is written, the active
   and the disabled run must each hold every paired G45 point exactly once
   and no other point. It checks only process, temperature, the paired supply
   point and the enable state. Its gaps include these, and the list is not
   exhaustive. It does not check the added G45+ pairs. It has no rate axis: the
   lane stimulus is fixed at 742.5 Mb/s, so a record passes this check with no
   250 Mb/s result, which section 1.2 also requires for rows E4 to E8, W1 and
   W2. It has no load case: the lane testbench fixes a 1.5 pF capacitor on each
   pad, so a record passes with no light-load run, where row E4's 75 ps floor
   is graded (section 3.1). And it runs only when the workflow writes a record,
   so a record written by hand is not checked.
   Whether this check settles the item is for ratification
   ([`DR-0003`](decision-records/0003-grid-completeness-check.md)).
5. **Standard text.** The DVI 1.0 electrical clauses are to be checked
   against the public text at ratification, in particular the rise and fall
   floor of 75 ps and the intra-pair skew figure.
6. **Capacitance split (P2).** The 1.0 pF on-chip allocation of the 1.5 pF
   load is a proposal. The receiver and package share, 0.5 pF, is an
   assumption of E4, E7 and section 5 until a post-layout eye run replaces it.
7. **ESD (P3).** HBM and CDM are design targets. No pre-silicon evidence
   establishes them.
8. **Unpowered with the termination live.** With the local rails at 0 V,
   the live sink biases the pads through 50 Ω (section 3.7). The tail device
   interrupts the intended drive-current path. Whether the pad cell's protection
   diode back-powers a dead `AVCC` rail is a property of the pad cell this
   block takes from `2AMLogic/sky130-io-ring`, to be confirmed when that cell
   is chosen (`DR-0001`, Consequences).
