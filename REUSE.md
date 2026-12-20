# REUSE.md

Provenance of everything in this repository that came from somewhere else,
and of the gate that keeps it honest. `CLAUDE.md` requires reused material to
be recorded pinned; this file and `reuse.lock.json` are that record.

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
| `rtl/tmds_serializer.v` | same | vendored | one lane's 10:1 -> 2:1 reduction and divide-by-two |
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

which prints `2efb3a7f0f122cd0a14dee26c6cb4c5c46211986` and
`99eff68e9630203e5070949825211c0394a2bd2e`, the two values in the lock.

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

The two RTL files and the vendored benches are copied unmodified, so their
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
- **`rtl/tmds_tx_lane.v` and its records (DR-0016, DR-0018)** -- the external
  character source and its select -- are not reused; see "The adaptations".

## Not reused

- `rtl/tmds_tx_lane.v` -- the character-source select (DR-0018). It exists
  to admit an externally produced 10-bit character per lane, which DVI-mode
  video does not need.
- `design/`, `layout/`, `sim/`, `signoff/` -- the custom CML driver, the
  final multiplexer, the pad ring, and every gf180mcu result. This block has
  its own driver and final multiplexer, on sky130, under its own issues.
- `flow/` -- synthesis, place-and-route and STA drivers written for the
  gf180mcu libraries.
- `reuse.lock.json` -- upstream's own lock (it pins a sibling's PLL spec);
  this repository's lock is its own.

## Pin history

- **2026-12-20** -- initial pin at
  `88355642da7f81456837d66e126772418f4397b6`. Ten files vendored byte-exact,
  three adapted. Encoder and serializer benches, with their negative
  controls, re-run here on the pinned bytes; see `verification/README.md`.
