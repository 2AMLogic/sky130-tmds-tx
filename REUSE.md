# REUSE.md

Provenance of everything in this repository that came from somewhere else,
and of the gate that keeps it honest. `CLAUDE.md` requires reused material to
be recorded pinned; this file and `reuse.lock.json` are that record. The rule
it follows is this repository's own `CLAUDE.md` harness bootstrap: a block's
digital design is ported by a pinned reference, and a port of an analog block
onto a new PDK re-derives everything device-level.

## Source

| | |
|---|---|
| Repository | [`2AMLogic/gf180-tmds-tx`](https://github.com/2AMLogic/gf180-tmds-tx) |
| Commit | `88355642da7f81456837d66e126772418f4397b6` |
| Located | 2026-12-20 |
| License | Apache License 2.0 -- the same license as this repository, and a byte-identical `LICENSE` file |

That repository is the fleet's verified DVI-mode TMDS transmitter on gf180mcu.
What is taken from it is its **digital** design: the encoder and the
10:1 -> 2:1 reduction serializer, and the benches that verify them. Nothing
analog or physical is taken (see "Not reused").

## What is reused

Two kinds of entry, and the difference matters:

- **Vendored** -- a byte-exact copy. Pinned in `reuse.lock.json` and checked
  by CI on every pull request. Do not edit these files; see "The gate".
- **Adapted** -- started from the upstream file and changed. Listed in the
  lock's `adapted` array with the hash of the upstream bytes it started
  from; the local bytes are expected to differ.

| Path here | Upstream path | Kind | What it is |
|---|---|---|---|
| `rtl/tmds_encoder.v` | same | vendored | one lane's DVI 1.0 TMDS encoder, four-stage pipeline |
| `rtl/tmds_serializer.v` | same | **adapted** | one lane's 10:1 -> 2:1 reduction and divide-by-two, with the divider's feedback register of [`DR-0002`](spec/decision-records/0002-divider-feedback-register.md) |
| `verification/_bench_runner.py` | same | vendored | shared three-leg runner skeleton |
| `verification/requirements.txt` | same | vendored | the cocotb pin (`cocotb==2.0.1`) |
| `verification/tmds_encoder/tmds_model.py` | same | vendored | independent Python golden model of the encoder |
| `verification/tmds_encoder/test_tmds_encoder.py` | same | vendored | encoder bench (Leg 1 + Leg 2) |
| `verification/tmds_encoder/runner.py` | same | vendored | encoder cold-start runner |
| `verification/tmds_encoder/negative_control/tmds_encoder_broken.v` | same | vendored | encoder negative control (Leg 3) |
| `verification/tmds_serializer/serializer_model.py` | same | vendored | character-to-pairs model, written from the interface |
| `verification/tmds_serializer/negative_control/tmds_serializer_broken.v` | same | vendored | serializer negative control (Leg 3) |
| `verification/tmds_serializer/test_tmds_serializer.py` | same | **adapted** | serializer bench |
| `verification/tmds_serializer/runner.py` | same | **adapted** | serializer cold-start runner |
| `verification/tmds_serializer/tmds_tx_chain.v` | same | **adapted** | bench fixture: one encoder feeding one serializer |

Everything else under `rtl/` and `verification/` is this repository's own:
`rtl/tmds_tx_digital.v` (the SKY130 top) and the bench in
`verification/tmds_tx_digital/`.

### The adaptations

The upstream serializer bench elaborates `rtl/tmds_tx_lane.v`, a per-lane
module that adds a registered select between the encoder's character and an
externally supplied 10-bit character. That select is not reused here (this
block is DVI mode only), so the three adapted files are exactly the removal
of it:

- `test_tmds_serializer.py`: the `ext_tmds` / `ext_sel` writes in the shared
  helpers, the `SEL_MODE` environment knob, and the two tests that exercised
  the select (`test_source_select_scoreboard`,
  `test_external_path_is_identical_to_encoder_path`) are gone. Every
  remaining test, both operating points and the clock periods are the
  upstream ones, unmodified.
- `runner.py`: one good leg instead of one per `SEL_MODE`.
- `tmds_tx_chain.v`: the encoder's output goes straight into the
  serializer.

### The serializer's divider (2026-12-24)

`rtl/tmds_serializer.v` was vendored byte-exact until issue #5. On
`sky130_fd_sc_hd` its divide-by-two missed setup at `ss_n40C_1v60` because the
register that drives `clk_half` is also the root of the lane's clock tree and
an input of its own feedback NOR. By the operator's ruling of 2026-12-23 the
toggle loop now closes through a second register, `div_fb_q`, and `div_q`
drives `clk_half` alone. [`DR-0002`](spec/decision-records/0002-divider-feedback-register.md)
records the decision, the two other forms that were routed, and why the
feedback register resets on `RESET_B`. The change is the divide-by-two's
`always` blocks and their comment: the module's ports, the reduction, the
character-boundary detector and the reset contract are the upstream ones.
The encoder and serializer benches, with their negative controls, pass on the
adapted file ([`verification/README.md`](verification/README.md)).

## The gate

`python3 -I scripts/reuse-check.py` compares every vendored file with
`reuse.lock.json` and exits 1 on any difference, in even one byte. CI runs
it on every pull request (`.github/workflows/ci.yml`) together with the
script's own tests (`scripts/tests/test_reuse_check.py`), which include a
negative control for each way the check can be fooled -- a content change,
a single flipped byte, an appended newline, a CRLF conversion, a missing
file, a lock that pins nothing, a commit id that is a branch name.

Each lock entry carries two digests, and both must match:

| Field | Meaning |
|---|---|
| `sha256` | SHA-256 of the local file, computed by the check |
| `git_blob_sha1` | `sha1("blob <size>\0" + bytes)`: git's object id, which is what the upstream tree API reports |
| `bytes` | file size |

`git_blob_sha1` is there so the lock can be checked against the upstream
repository without trusting this script:

```bash
gh api "repos/2AMLogic/gf180-tmds-tx/git/trees/88355642da7f81456837d66e126772418f4397b6?recursive=1" \
  --jq '.tree[] | select(.path == "rtl/tmds_encoder.v" or .path == "rtl/tmds_serializer.v") | "\(.path) \(.sha)"'
```

which prints `2efb3a7f0f122cd0a14dee26c6cb4c5c46211986`, the encoder's value
in the lock, and `99eff68e9630203e5070949825211c0394a2bd2e`, the blob the
serializer had while it was vendored; its `upstream_sha256` in the `adapted`
list is the digest of those same bytes.

The check is byte-exact on purpose, and it has no "update the hashes" flag.
A reformat, a corrected comment, a trailing newline inside a vendored file
is drift: the file would no longer be the one the upstream benches were
signed off against, and every "verified" said about it here would be about
a different file.

**To change a vendored file, re-pin deliberately:**

1. Name the upstream commit to move to, and why, in the issue or PR.
2. Copy the new bytes over the same path, byte-exact.
3. Update `commit` and the three fields of every changed entry in
   `reuse.lock.json`, computed from the new bytes; confirm each
   `git_blob_sha1` against the tree API as above.
4. Re-run every bench, including its negative control, and record the run
   (see `verification/README.md`).
5. Append an entry to "Pin history" below. Never edit an earlier entry.

If what is needed is a *change* to the RTL rather than a newer upstream
version, that is not a re-pin: it is new design in this repository, in a
new file or an adapted copy listed under `adapted`, with its own decision
record under `spec/`.

## Reading the vendored files' comments

The encoder and the vendored benches are copied unmodified, and the
serializer differs from upstream in one block, so most of their
comments still describe the upstream repository: they cite that repository's
`CLAUDE.md`, its `spec/tmds-tx.md` decision records (DR-0002, DR-0003,
DR-0008, DR-0009, DR-0012, DR-0014), `spec/decisions/0014-*`, `flow/`
synthesis and STA records, `design/` schematics, and its issues. None of
those documents exist here; they are at the pinned commit upstream. (The
`verification/README.md` the benches cite does exist here, rewritten for
this repository.) What the citations mean here:

- **DR-0009 (the encoder's four-stage pipeline)** is the latency contract the
  top and its bench rely on: `data`/`de`/`ctrl` reach `tmds` four clk_pix
  cycles after being sampled, and `rst` acts in one.
- **DR-0012 Decision 1 (the internal divide-by-two)** is `clk_half`: the
  half-rate DDR clock the upstream custom final multiplexer samples, and the
  clock of the reduction itself. This repository's final multiplexer is
  separate work; the clock is the same idea.
- **DR-0003 and DR-0014 (the synthesized/custom boundary, and the rate
  ceiling)** record *gf180mcu* measurements: that on
  `gf180mcu_fd_sc_mcu9t5v0` at the 3.3 V corners the serializer does not
  close timing at 720p60, and serves there as the reference model for a
  custom stage instead. Those numbers are that library's. Nothing in them
  says whether `sky130_fd_sc_hd` closes at 371.25 MHz or at the 742.5 MHz of
  the divider, in either direction; that is unmeasured here and belongs to
  this block's physical flow. `rtl/tmds_serializer.v`'s "READ THIS BEFORE
  USING THIS MODULE AT 720p60" section should be read with that in mind.
  [`spec/target-spec.md`](spec/target-spec.md) rows D5 to D7 and
  [`DR-0001`](spec/decision-records/0001-architecture-and-voltage-domains.md)
  carry a first-order budget for those two clocks, read from the published
  `sky130_fd_sc_hd` library arcs. It is analysis, not a measurement.
- **`rtl/tmds_tx_lane.v` and its records (DR-0016, DR-0018)** -- the external
  character source and its select -- are not reused; see "The adaptations".

## Not reused

- `rtl/tmds_tx_lane.v` -- the character-source select (DR-0018). It exists
  to admit an externally produced 10-bit character per lane, which DVI-mode
  video does not need.
- `design/`, `layout/`, `sim/`, `signoff/` -- the custom CML driver, the
  final multiplexer, the pad ring, and every gf180mcu result. This block has
  its own driver and final multiplexer, on sky130, under its own issues. The
  upstream schematics, sizing notes and benches were read for the
  measurement method and the architecture; none fits a different PDK's
  devices, a 1.5 pF load or this block's 45-point grid, and this
  repository's `sim/harness/` is not to be forked from a sibling
  (`sim/harness/README.md`).
- `flow/` -- synthesis, place-and-route and STA drivers written for the
  gf180mcu libraries. This repository drives those tools through `klt`
  requests (`flow/README.md`).
- `spec/` -- read, and two of its records are carried into this block's
  spec with provenance, not copied: the eye criterion and the jitter split
  (upstream DR-0004 and DR-0013 row 6, in rows E7 and E8 of
  `spec/target-spec.md`). E7 is **adapted locally**: the upstream row asks
  for 200 mV of eye height (half its 400 mV swing floor) across a movable
  0.75 UI window with no fixed sampling instant; this block's E7 requires
  400 mV at a fixed unit-interval centre and grades the 0.75 UI width
  separately. E8's 0.25 UI total and 0.15 UI own-contribution figures are
  carried unchanged. The remaining rows of the spec are this block's README
  rows or this block's own proposals, each marked with its derivation.
- `reuse.lock.json` -- upstream's own lock (it pins a sibling's PLL spec);
  this repository's lock is its own.

## Rebuilt for sky130A

What this block designs itself, and why it is not the source block's:

| Item | Why it is not the source block's |
|---|---|
| The 2:1 double-data-rate multiplexer | custom thin-oxide CMOS on `VDD1V8`, driving thick-oxide gates directly, where upstream has a current-steering cell on 3.3 V (`DR-0001`, decision 4) |
| The output driver | a 3.3 V current-mode (CML) open-drain pair and tail source on `sky130_fd_pr__nfet_g5v0d10v5`, for a 3.3 V ± 5 % termination, where upstream uses 3.3 V core devices on one rail |
| The tail-current bias | new: its window is fixed by this block's swing and power rows, which have no upstream equivalent |
| `rtl/tmds_tx_digital.v` | the SKY130 top (#4): wiring only, three encoder-and-serializer lanes and a serializer for the clock-lane character. Upstream's lane wrapper carries the character select that is not reused |
| `flow/request-par.json` | this repository's own scaffold: a `sky130_fd_sc_hd` request with that library's PDN strap geometry. Upstream has no request file. Its starter fields are updated by the physical issues (#2, #5) |
| The analog testbenches | new, `sim/tmds_lane_pvt.py` with `klt sim` requests, against the G45 grid of `spec/target-spec.md` (#3); from `sim/harness/` it uses only PDK discovery and the record and evidence-bundle helpers |

## Siblings read for the spec, at commits

Which sibling was read for what, when `spec/target-spec.md` was drafted
(2026-12-20):

| Sibling | Commit | What was read |
|---|---|---|
| `2AMLogic/sky130-pll` | `0fc541bd5a0455ff3db9e08406bbf848a8613946` | `spec/target-spec.md`: the clock interface this block's rows C1 to C8 are compared against |
| `2AMLogic/sky130-adpll` | `7a2bb5b4121bdfff86ae0fb633181db6ad494abf` | `README.md`: the alternative clock source |
| `2AMLogic/sky130-lvds-tx` | `d8a54aa66c431f284021545462f084fbe3cd1b9c` | spec layout, device-flavour and clock-gap decision records, the slow-corner budget method |
| `2AMLogic/sky130-usb2-phy` | `ff94564e96b56b0a0dfd2c8bdb4b5efe15352374` | `klt` harness conventions: request JSON, corner sets, artifacts and records |
| `2AMLogic/sky130-io-ring` | `9f40317c57911a1264c4e3d18a9cd121dbb3ddc1` | the pad and ESD framing this block pairs with; its supply and ESD rows |
| `2AMLogic/sky130-gate-driver` | `dd41249e9b4cb030871011b96135b634264abd67` | its reading of the SkyWater device-validity page, used for rows S1 and S2 |

PDK revision on the build host: sky130A as built by open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (its `SOURCES` file).
`sim/toolchain.json` declares that revision; no code compares the installed
PDK against it. `sim/pdk.json` names the PDK, its default variant, the model
library and the search roots that simulation uses to find it; it does not fix
a revision.

## Not this block's to build

- **Pad cells and ESD framing** come from `2AMLogic/sky130-io-ring`.
- **The clock source** is an integration dependency. The pinned top needs
  external bit and pixel clocks. Its 250 to 742.5 MHz bit-clock range is
  above the sibling PLL’s draft 200 MHz ceiling. Section 2.6 of
  `spec/target-spec.md` compares the current ports and the proposed
  direct half-rate alternative.

## What this record does not claim

- The spec's figures for the encoder's disparity behaviour (row D2 of
  `spec/target-spec.md`) were re-derived on 2026-12-20 from the pinned
  golden model by a script that is not committed here. The pinned bench in
  `verification/tmds_encoder/` checks the same properties in this
  repository's CI.
- The sky130 timing conclusion is a first-order budget from published library
  arcs. No synthesis, place-and-route or STA run of the pinned RTL on
  `sky130_fd_sc_hd` exists yet (#2, #5).

## Pin history

- **2026-12-20** -- initial pin at
  `88355642da7f81456837d66e126772418f4397b6`. Ten files vendored byte-exact,
  three adapted. Encoder and serializer benches, with their negative
  controls, re-run here on the pinned bytes; see `verification/README.md`.
- **2026-12-24** -- the commit is unchanged. `rtl/tmds_serializer.v` moves
  from the vendored list to `adapted` (issue #5,
  [`DR-0002`](spec/decision-records/0002-divider-feedback-register.md)): nine
  files vendored byte-exact, four adapted. All three benches, with their
  negative controls, re-run on the adapted file; see `verification/README.md`.
