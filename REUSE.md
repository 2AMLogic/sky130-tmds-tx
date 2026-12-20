# Reuse and porting record

A block is designed once. When this block needs what a sibling already
builds, it takes the sibling's output by a pinned reference; a port of an
analog block onto a new PDK re-derives everything device-level and is a
second design, whose PDK-independent half still has one master. The rule is
`2AMLogic/2am`'s `REUSE.md`, read at commit
`025de6bbaeaa47baa84ba604088adecbb3079e76`. This file is this block's record
of what is taken, what is rebuilt, and at which commits the siblings were
read.

## Siblings read, at commits

| Sibling | Commit | What was read |
|---|---|---|
| `2AMLogic/gf180-tmds-tx` | `88355642da7f81456837d66e126772418f4397b6` | the source block: RTL, verification benches, spec and decision records |
| `2AMLogic/sky130-pll` | `0fc541bd5a0455ff3db9e08406bbf848a8613946` | `spec/target-spec.md`: the clock interface this block's rows C1 to C8 are compared against |
| `2AMLogic/sky130-adpll` | `7a2bb5b4121bdfff86ae0fb633181db6ad494abf` | `README.md`: the alternative clock source |
| `2AMLogic/sky130-lvds-tx` | `d8a54aa66c431f284021545462f084fbe3cd1b9c` | spec layout, device-flavour and clock-gap decision records, the slow-corner budget method |
| `2AMLogic/sky130-usb2-phy` | `ff94564e96b56b0a0dfd2c8bdb4b5efe15352374` | `klt` harness conventions: request JSON, corner sets, artifacts and records |
| `2AMLogic/sky130-io-ring` | `9f40317c57911a1264c4e3d18a9cd121dbb3ddc1` | the pad and ESD framing this block pairs with; its supply and ESD rows |
| `2AMLogic/sky130-gate-driver` | `dd41249e9b4cb030871011b96135b634264abd67` | its reading of the SkyWater device-validity page, used for rows S1 and S2 |
| `2AMLogic/2am` | `025de6bbaeaa47baa84ba604088adecbb3079e76` | `REUSE.md`: the rule |

PDK revision on the build host: sky130A as built by open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (its `SOURCES` file). It is not
yet pinned by this repository; `sim/pdk.json` and `sim/toolchain.json` are
owed by the harness and analog issues.

## Pinned: the digital RTL

Two Verilog files are pinned for byte-identical vendoring from
`2AMLogic/gf180-tmds-tx` at `88355642da7f81456837d66e126772418f4397b6`; the
RTL issue (#4) commits them. The
hashes are of the upstream files at that commit. The local paths, and the
`reuse.lock.json` and `scripts/reuse-check.py` that enforce them, are also
set by that issue; this section is the record they are built from.

| Upstream path | Lines | sha256 | What it is |
|---|---|---|---|
| `rtl/tmds_encoder.v` | 363 | `ff658e3dbadbd865f2a2c1cd45b0445835ba6306596d2efffb4d453ab144bff7` | one lane's DVI 1.0 section 3.3 encoder, four-stage pipeline, four-clock latency, synchronous active-high reset |
| `rtl/tmds_serializer.v` | 197 | `c02a76dbaec3a27089233eb2d933f112de37ec5a5d46e0bd0380adbb51c9324c` | the 10:1→2:1 loadable shift register and the divide-by-two that makes the half-rate clock |

Both are Verilog-2005 with no vendor extensions and no PDK-specific
construct, which is why they port unchanged. What does not port unchanged is
the timing conclusion recorded beside them upstream: on the gf180mcu library
the serializer could not close 371.25 MHz and became a reference model for a
custom stage (upstream DR-0014). On `sky130_fd_sc_hd` the first-order budget
closes it (`DR-0001`), so the same file is the gate-level implementation here
as well, subject to STA (#5).

## Pinned by reference: the verification scoreboard

The benches are the evidence that the two files are correct, and a second
copy of them would drift. They are ported as the reference models and the
bench structure, and re-run in this repository's CI (#4):

| Upstream path | sha256 | Role here |
|---|---|---|
| `verification/tmds_encoder/tmds_model.py` | `d217ffa5cbbfffb056adffac4069f3b2e057d17f01f66a3cbae208b88644f2b9` | the independent golden model of DVI 1.0 section 3.3; the figures of spec row D2 were re-derived from it |
| `verification/tmds_serializer/serializer_model.py` | `141a18223543debf0e0f3bf387ace85459c623292057d3e0dbc94f7b4f3e1e38` | the golden model of the reduction: bit order, pair cadence, latency |
| `verification/_bench_runner.py` | `87ab0e61fa900260087552c0596475876e2e072c39cc41a32ed03299a49768ab` | the three-leg runner skeleton every upstream bench imports |
| `verification/README.md` | `6669843dbd984f782b31d441d2b44748bb408c848b5dc41b0d3a9fe2dfa4cb7f` | the conventions: exhaustive equivalence, direct invariants, negative control |

Upstream results are not imported. A cocotb result is evidence only when it
is produced by this repository's own run.

## Read for the architecture, not imported

| Upstream item | Disposition | Reason |
|---|---|---|
| `rtl/tmds_tx_lane.v` | not imported | it adds a per-lane select between the encoder and an external character (upstream DR-0018). This block is DVI-mode with three encoder lanes and a clock-lane pattern; the sky130 digital top instantiates the encoder and serializer directly (#4) |
| `design/tmds_final_mux.sch`, `design/cml_driver.sch` and their sizing notes | read, not imported | current-steering cells on gf180mcu devices. The sky130 2:1 multiplexer and driver are a different architecture on different devices (`DR-0001`) |
| `sim/*` benches and records | read for the measurement method, not imported | different load (1.5 pF, 3.3 V ± 5 %), different grid, and this repository runs its scaffolded `sim/harness/`, which is not to be forked from a sibling (`sim/harness/README.md`) |
| `flow/*.py` | not imported | upstream drives Yosys, OpenROAD and STA from Python; this repository drives them through `klt` requests (`flow/README.md`) |
| `spec/tmds-tx.md` and `spec/decisions/` | read | the eye criterion and jitter split are carried into `spec/target-spec.md` with provenance; the rest of this block's rows come from its own README |

## Rebuilt for sky130A

| Item | Why it is not the source block's |
|---|---|
| The 2:1 double-data-rate multiplexer | custom thin-oxide CMOS on `VDD1V8`, driving thick-oxide gates directly, where upstream has a current-steering cell on 3.3 V (`DR-0001`, decision 4) |
| The output driver | a 3.3 V current-mode (CML) open-drain pair and tail source on `sky130_fd_pr__nfet_g5v0d10v5`, for a 3.3 V ± 5 % termination, where upstream uses 3.3 V core devices on one rail |
| The tail-current bias | new: its window is fixed by this block's swing and power rows, which have no upstream equivalent |
| `flow/request-par.json` | this repository's own scaffold: a `sky130_fd_sc_hd` request with that library's PDN strap geometry. Upstream has no request file. The starter fields are updated by the physical issues (#2, #5); the file is not edited by the spec issue |
| The digital top | a sky130 wrapper that instantiates the pinned encoder and serializer for three data lanes and the clock lane (#4) |
| The analog testbenches | new, on the scaffolded `sim/harness/`, against the G45 grid of `spec/target-spec.md` (#3) |

## Not this block's to build

- **Pad cells and ESD framing** come from `2AMLogic/sky130-io-ring`.
- **The clock source** comes from a sibling. `2AMLogic/sky130-pll`'s draft
  band does not reach this block's half-rate clock; the gap and the filed
  requirement are recorded in `spec/target-spec.md`, section 2.6.

## How this record changes

A re-pin appends a dated section naming the new commit and the decision
record that authorised it. A hash is never edited in place, and a vendored
file that diverges carries a decision record, as the rule requires.

## What this record does not claim

- The upstream benches were not re-run to write it. The figures quoted from
  them in `spec/target-spec.md` row D2 were re-derived on 2026-12-20 from the
  pinned golden model by a script that is not committed here; the pinned
  bench, when it is ported (#4), re-establishes them in this repository's CI.
- The sky130 timing conclusion is a first-order budget from published library
  arcs. No synthesis, place-and-route or STA run of the pinned RTL on
  `sky130_fd_sc_hd` exists yet (#2, #5).
