# sky130-tmds-tx

A DVI-mode TMDS video encoder, 10:1 serializer, and 3.3 V current-mode differential driver on the [sky130](https://github.com/google/skywater-pdk) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — cocotb + Icarus and Yosys/OpenROAD on the digital side, xschem + ngspice
on the analog side.

It encodes 24-bit RGB pixel data and synchronization controls into three 8b/10b DC-balanced TMDS data lanes plus a differential pixel-rate clock lane, driving standard 50-ohm-terminated 3.3 V DVI/HDMI sink receivers up to 720p60 (742.5 Mb/s/lane).

## Status

```
Area (measured, post-layout): not yet measured
Design stage: spec
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**Specification and digital verification phase.** The pinned TMDS encoder
and serializer RTL and SKY130 four-lane digital handoff have passed functional
simulation (PR #7). Digital physical sign-off is in progress in issue #5.
No silicon measurements have been recorded.

**Not being built yet:**
- **10x bit-rate clock multiplier PLL and Display Data Channel (DDC/HPD) I2C master.** The digital top needs external bit and pixel clocks. Its bit-clock input exceeds the draft band of [`sky130-pll`](https://github.com/2AMLogic/sky130-pll) at both endpoints (see [clock interface](spec/target-spec.md#26-clock-interface)). Pad/ESD framing pairs with [`sky130-io-ring`](https://github.com/2AMLogic/sky130-io-ring).
- **HDCP content encryption or HDMI 2.x 16b/18b FRL modes** (this block implements DVI 1.0-compatible TMDS encoding and current-mode open-drain differential driving).

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using sky130, not just this repo.

## Target specification (proposed — not yet ratified)

The authority is [`spec/target-spec.md`](spec/target-spec.md) (`Status:
proposed`), with its decision record
[`DR-0001`](spec/decision-records/0001-architecture-and-voltage-domains.md).
The table below carries the same bounds as the spec's rows marked README;
the spec's measurement definition governs how each is measured.

| Parameter | Target | Stretch |
|---|---|---|
| Supplies (`VDD1V8` core / `AVCC` I/O sink) | `VDD1V8`: 1.8 V ± 10%; `AVCC` sink termination: 3.3 V ± 5% across `-40 °C` to `125 °C` | — |
| Lane serial data rate (3 data + 1 clock lane) | 250 Mb/s to 742.5 Mb/s per lane (VGA 60 Hz through 720p60, `74.25 MHz` pixel clock) | 1.485 Gb/s (1080p60) |
| Differential output swing into 50 Ω to 3.3 V (`V_swing,diff`) | 800 mVpp to 1200 mVpp (`400–600 mV` single-ended swing) across PVT | — |
| Differential rise/fall time (`20%–80%`, `C_load <= 1.5 pF`) | `75 ps <= t_r, t_f <= 0.40 UI` (`<= 538 ps` at 742.5 Mb/s) | `<= 0.30 UI` |
| Intra-pair differential skew | `<= 0.15 UI` (`<= 200 ps` at 742.5 Mb/s) | `<= 0.10 UI` |
| Active total power (4 lanes active at 742.5 Mb/s, `tt`, `27 °C`) | `<= 120 mW` (including driver tail currents) | `<= 85 mW` |
| Macro core area (4 lanes + digital encoder/serializer) | `<= 0.35 mm²` | `<= 0.22 mm²` |

The spec goes through review before it is ratified. A separate EE reviewer and a
separate market reviewer, neither the author of the PR or of the design, read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over. What is pinned from the source block, at which
commits, and what is rebuilt for sky130 is recorded in [`REUSE.md`](REUSE.md).

## Repo layout

```
design/        schematics (xschem)
flow/          synthesis + place-and-route (Yosys, OpenROAD)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
WORK_LOG.md    chronological record of completed work
WORK_PLAN.md   snapshot of GitHub backlog label state
REUSE.md       what is pinned from the source block, at which commits, and what is rebuilt
rtl/           Verilog sources
sim/           analog testbenches + PVT corner results
spec/          target spec + decision records
verification/  cocotb testbenches
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
