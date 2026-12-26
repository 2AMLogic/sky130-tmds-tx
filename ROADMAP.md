# Roadmap

`sky130-tmds-tx` is an open-source canary block: a DVI-mode TMDS transmitter
on the sky130 open PDK, made of a pinned 8b/10b encoder and 10:1 serializer on
the 1.8 V core rail and a 3.3 V thick-oxide open-drain current-mode driver,
three data lanes plus a clock lane, up to 720p60 (742.5 Mb/s per lane). It is
driving toward every row of [`spec/target-spec.md`](spec/target-spec.md) being
met with recorded, append-only evidence, moving up the README's design-stage
ladder (`spec`, `schematic-sim`, `layout-DRC-LVS-clean`, `extracted-verified`,
`silicon`) one evidenced step at a time. Its second job is the friction
protocol in [`CLAUDE.md`](CLAUDE.md): each gap found in `klayout-tools` is
filed against the tool.

Status as of 2026-12-21, `main` @ `4617ead`. This file orders the work; it is
not evidence. The evidence of record lives in [`spec/`](spec/),
[`flow/reports/`](flow/reports/) with [`flow/README.md`](flow/README.md),
[`layout/README.md`](layout/README.md),
[`sim/tmds-lane-pvt/records/`](sim/tmds-lane-pvt/records/) and
[`REUSE.md`](REUSE.md). Where this file and one of those disagree, that file
wins.

## Where it stands

Done and recorded on `main`:

- **Spec drafted, not ratified.** [`spec/target-spec.md`](spec/target-spec.md)
  and [`DR-0001`](spec/decision-records/0001-architecture-and-voltage-domains.md)
  are `Status: proposed` (#1). The spec lists eight
  [findings and open items for ratification](spec/target-spec.md#6-findings-and-open-items-for-ratification).
- **Digital RTL pinned and functionally verified.** The encoder and serializer
  are pinned from the source block per [`REUSE.md`](REUSE.md), with the sky130
  four-lane top and cocotb benches passing in CI (#4, PR #7).
- **Digital partition routed; physical gates closed.** DRC clean under klt's
  curated deck, gate-level LVS match including power, ERC clean with one
  island per supply; 23 441 um² of die for the digital partition alone
  ([`layout/README.md`](layout/README.md), PR #14, PR #17).
- **Analog lane at schematic level, simulated on the 45-corner matrix.**
  `mux21_en`, `tmds_out`, `bias_tail` and `tmds_lane` exist under
  [`design/`](design/README.md), with four append-only records under
  [`sim/tmds-lane-pvt/records/`](sim/tmds-lane-pvt/records/) (PR #9). The
  simulator entry point is `klt sim` only (#13).

Not done:

- **Digital timing does not close at the slow corners.** Timing closes at four
  of six corners. The four divide-by-two toggle loops fail setup at
  `ss_n40C_1v60` and `ss_100C_1v60`, and recovery of three reset-release paths
  is unverified there ([`flow/README.md`](flow/README.md), #5).
- **The analog lane record is a FAIL.** Both output NFETs exceed the signed
  VBS model upper limit of 0 V in 45/45 active and 45/45 disabled corners.
  Thin-oxide terminal voltages peak at 2.052 V active and 2.054 V disabled
  against 1.98 V. Differential fall time spans 86.96–272.14 ps using
  whole-transient extrema as references. Skew exceeds the limit in one
  corner. Settled swing and timing against settled levels remain open.
  [Corrected analog record](sim/tmds-lane-pvt/records/20261220-102323-8639f73.md)
- **No analog layout, no parasitics, no mismatch**
  ([`design/README.md`](design/README.md)); no top level joining the digital
  partition to four lanes; no silicon
  ([`measurements/`](measurements/README.md) is empty until tape-out).
- The README status block still reads `Design stage: spec` and
  `Area (measured, post-layout): not yet measured`.

## Now

Both open design issues are held for a decision, so nothing is dispatchable
today. The work in front of each hold:

- **#3, analog driver.** The operator asked Curator to rank two output-stage
  candidates, an isolated-well 5 V device (if available in the pinned PDK)
  and a different topology. Compare them at the 28 active corners selected
  by the original absolute source-to-bulk voltage screen (>0.5 V). State the
  requested transient allowance of up to 72 mV above the 1.98 V thin-oxide
  rating. The operator will rule after Curator publishes the ranked comparison.
  The [comparison study](sim/tmds-outstage-study/README.md) has run: the PDK
  has no isolated-well 5 V NFET, and the record under
  [`sim/tmds-outstage-study/records/`](sim/tmds-outstage-study/records/)
  compares the isolated-well what-if, `nfet_20v0_iso`, a cascoded
  thin-oxide switch and a grounded-switch stack against the adopted design at
  the 28 corners. The ranked decision is on #3; the operator's ruling is the
  next step.
  [Operator ruling](https://github.com/2AMLogic/sky130-tmds-tx/issues/3#issuecomment-7900706780)
  · [Original screen and signed VBS correction](sim/tmds-lane-pvt/records/20261220-093153-13e9520.md)
- **#5, digital timing.** Measure post-SPEF setup from `rst` to the three
  divider D pins at both slow corners, so the reset-release question is
  answered before the operator chooses how to address the divider loops.

## Next

Each follows from a hold above being released:

- **#3:** rebuild the output stage per the ruling and rerun the 45-corner grid.
  Verify SOA and settled swing at every corner. Use settled reference levels
  to check differential rise/fall time and intra-pair skew against their
  limits. Bring nominal fixed-bit sink current from 8.282 mA at TT, 27 °C
  into the 10–12 mA target.
  The `D0` launch-edge retime noted in [`design/README.md`](design/README.md)
  is tracked on the same issue.
- **#5:** once the operator selects a klt pin containing the upstream fix, a
  divider RTL change, or a different partition, reroute this design and run
  STA at all six corners. Close #5 when those results demonstrate timing
  closure, which unblocks its parent #2.
- Update the README status block once the evidence supports a new stage token;
  [`layout/README.md`](layout/README.md) already holds the digital-partition
  area for when that line is next updated.

## Later

No issue exists for any of these; they are the remaining rungs of the README's
design-stage ladder and the open rows of the spec, listed so proposals can be
aligned to them, not as a committed order (see the questions below).

- Analog layout of the lane and bias, and a top level with four lanes and the
  digital partition, to `layout-DRC-LVS-clean`.
- Extracted-parasitic verification, including setup/hold across the
  pixel-to-half-rate boundary ([`CLAUDE.md`](CLAUDE.md)) and the post-layout
  eye run that replaces the capacitance-split assumption (spec item 6).
- A 125 °C digital timing claim, which needs SPICE or a stated derate (spec
  item 3).
- Enforce the open_pdks revision in the digital implementation flow. The flow
  pins klt, and its routing and STA reports record the PDK revision used.
  For simulation, `sim/toolchain.json` declares open_pdks `f6eeac7d`; no code
  compares the installed PDK against it (batch runs pass `--require-pdk-match`,
  which compares the worker's PDK with the submitting host's).
  [Digital flow provenance](flow/README.md#the-verdict-of-this-record) ·
  [Simulation pin](sim/toolchain.json)

## Blocked and waiting

| Item | Blocker |
|---|---|
| #3 remainder (SOA, swing, edges) | Operator ruling on the output-stage device or topology and on a spec statement for the transient SOA allowance; the comparison study's ranked decision is published on #3 |
| #5 remainder (slow-corner setup) | The local operator hold remains. One option is to evaluate a klt pin containing the merged fix, which keeps divider feedback off the clock tree and repairs setup after CTS. Divider RTL and partition changes are also options. [Upstream fix](https://github.com/2AMLogic/klayout-tools/pull/10109) · [Local timing issue](https://github.com/2AMLogic/sky130-tmds-tx/issues/5) |
| #2 (digital partition parent) | #5 |
| Spec ratification | EE review, market review and operator ratification of a head with `Status: RATIFIED` ([`CLAUDE.md`](CLAUDE.md)); no pull request is open for it |
| Clock source for integration | The bit-clock input exceeds the draft band of [`sky130-pll`](https://github.com/2AMLogic/sky130-pll) at both endpoints; filing the requirement there is still open (spec item 2) |
| Pad-cell behaviour unpowered with the termination live | The pad cell is chosen in [`sky130-io-ring`](https://github.com/2AMLogic/sky130-io-ring) (spec item 8) |

## Not planned

- A 10x bit-rate clock multiplier PLL and a DDC/HPD I2C master
  ([`README.md`](README.md)); the clock source is an integration dependency
  ([`REUSE.md`](REUSE.md)).
- Pad cells and ESD framing, which come from `sky130-io-ring`
  ([`REUSE.md`](REUSE.md)).
- HDCP content encryption and HDMI 2.x 16b/18b FRL modes
  ([`README.md`](README.md)). Nothing here is HDMI-certified or HDMI-branded
  ([`spec/target-spec.md`](spec/target-spec.md)).
- The 1.485 Gb/s (1080p60) stretch as a driver of the architecture: it is not
  promised, needs a split digital architecture, and "is not designed now"
  ([spec section 5](spec/target-spec.md#5-stretch-evaluation)).
- Relaxing a clock or a ratified spec value to make a result pass
  ([`CLAUDE.md`](CLAUDE.md), [`flow/README.md`](flow/README.md)).

## Open direction questions

1. Should the spec be ratified before further design work, or after #3 and #5
   settle? No issue or pull request tracks ratification, and the #3 hold
   turns on a spec statement (the transient SOA allowance).
2. For the #5 divider loops, should we evaluate a klt pin containing
   [klayout-tools#10109](https://github.com/2AMLogic/klayout-tools/pull/10109),
   change the divider RTL, or change the partition?
3. Which clock contract does the block commit to: the current bit-clock and
   pixel-clock ports, or the direct half-rate alternative compared in
   [spec section 2.6](spec/target-spec.md#26-clock-interface), and who files
   the requirement with the PLL block?
4. After #3 and #5 close, what is the order of the remaining work (analog
   layout, the four-lane top level, extracted verification), and should those
   issues be filed now or only once the schematic-level record passes?
5. Is a tape-out intended for this canary, or is `extracted-verified` the end
   state? The repository names the `silicon` stage and an empty
   `measurements/` directory but states no plan to reach them.
