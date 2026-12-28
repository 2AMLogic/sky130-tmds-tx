# verification

Digital verification: cocotb testbenches against Icarus Verilog. This is
the digital counterpart of what `sim/` is for analog (ngspice + corners).
This document is authoritative for the layout, invocation and negative-control
rule every digital bench here follows. Recorded results are append-only
evidence: a result is never deleted, only superseded by a later record that
says why (see "Recorded runs").

The cells under `rtl/` and two of the three benches come from the fleet's gf180mcu TMDS transmitter at a pinned commit; `REUSE.md` says which files are byte-exact copies and which were adapted (the serializer, since `spec/decision-records/0002`), and
`python3 -I scripts/reuse-check.py` (run by CI) fails if a byte-exact copy
drifts. Some comments in the benches still cite that upstream repository's
documents; `REUSE.md` maps the citations.

## Layout

```
verification/
  README.md                      this file
  requirements.txt               pinned Python-side toolchain (cocotb)
  _bench_runner.py               shared three-leg runner skeleton (all benches)
  tmds_tx_digital/gate_level/    the top bench on the as-built netlist (below)
  <bench-name>/
    <dut_model>.py                independent Python model(s)
    test_<bench-name>.py          cocotb testbench (the test cases)
    runner.py                     cold-start entry point (build + run + assert)
    negative_control/
      <dut>_broken.v              deliberately-broken DUT variant (Leg 3)
```

Each bench verifies one RTL module, named after it, and runs on its own from
a clean checkout. What the benches share sits at this directory's root and
nowhere else: the one `requirements.txt` and the one `_bench_runner.py`. The
top bench also imports the two module benches' models rather than keeping
copies of them.

| Bench | DUT | Elaborated with | Checks |
|---|---|---|---|
| `tmds_encoder/` | `rtl/tmds_encoder.v` | -- | DVI 1.0 encoding against an independent model over the whole reachable space; invariants |
| `tmds_serializer/` | `rtl/tmds_serializer.v` | the real encoder (`tmds_tx_chain.v`) | the reduction against the encoder's own output at two rates; the divide-by-two's phase and duty; reset |
| `tmds_tx_digital/` | `rtl/tmds_tx_digital.v` | both real cells | the four-lane half-rate handoff, bit for bit, with independently driven lanes |

## Run it

From a clean checkout:

```bash
python3 -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r verification/requirements.txt
python3 verification/tmds_encoder/runner.py
python3 verification/tmds_serializer/runner.py
python3 verification/tmds_tx_digital/runner.py
```

Icarus Verilog (`iverilog`) must be on `PATH`. Each `runner.py` builds and
simulates under Icarus via cocotb's Python runner (`cocotb_tools.runner`),
from wherever it is invoked, and exits non-zero unless **both** of these
hold:

- the real DUT passes every test with zero failures;
- the negative-control DUT fails the same, unmodified test suite.

For local debugging, `--good-only` skips the negative control and
`--broken-only` runs only it. This is exactly what
`.github/workflows/ci.yml` runs on every pull request, one job per bench,
plus the Yosys smoke check below and `scripts/reuse-check.py`.

## The three-leg plan

Every bench here has three independent legs, because each catches a failure
the others cannot:

1. **Equivalence against an independent model.** A from-scratch model in
   another language (Python), written from the interface contract rather
   than by transcribing the RTL's structure, checked against the DUT over
   the *entire* reachable input space where that space can be enumerated.
   This catches RTL coding mistakes the model does not share.
2. **Invariants checked directly against the sweep, without the model.**
   These catch the case leg 1 cannot: model and RTL both wrong the same way
   because both authors misread the same sentence. Each invariant's observed
   value is reported in the log as data, not merely asserted.
3. **Negative control.** A deliberately broken DUT, declared with the same
   module name and port list, run through the *exact same, unmodified* test
   module, with the assertion that it fails. A bench that has never failed is
   not known to be able to fail.

### Exhaustiveness is a computed claim

When a bench says "exhaustive" it discovers and reports the covered space
in its own log. The encoder bench runs a breadth-first search over the
model's own transition function to find the encoder's reachable internal
state space before sweeping it, and logs the count and the vector total it
actually checked.

## What each bench checks

### `tmds_encoder`

- **Control characters and blanking.** All four DVI control characters match
  the cited values, and a data word sent right after blanking is encoded as
  if from zero running disparity, for every one of the 256 data words.
- **Exhaustive equivalence and invariants.** The encoder's only internal
  state is its signed running-disparity accumulator. Its reachable set from
  zero is `{-8, -6, -4, -2, 0, 2, 4, 6, 8}` -- nine states, each reachable
  in one step from reset -- so the sweep is 9 x 256 = **2304 vectors, all
  checked**, not sampled. On the same sweep, three
  invariants: at most 3 transitions among the 8 data-derived bits (the two
  chains' transition counts always sum to 7, so the minimum is at most 3);
  an independent decode recovers the original word from every character;
  and none of the reachable data characters (460 of the 1024 10-bit codes)
  collides with a control character.
- **Long-run disparity.** Over a long pseudo-random stream with blanking,
  the cumulative bit disparity stays within a random-walk bound. Two of the
  four control characters carry disparity themselves (+-2), so a stream
  that picks control tokens uniformly at random is a bounded-step random
  walk; the bench reports what it observes and bounds it by
  `5 * sqrt(n)`, which a broken accumulator's linear drift exceeds quickly.

### `tmds_serializer`

Elaborated with the real encoder, at two rates (742.5 Mb/s and 270 Mb/s;
periods rounded to the picosecond, the exact 10:1 ratio kept):

- **Divide-by-two.** Every `clk_half` edge lies on a `clk_bit` rising edge,
  and high and low half-periods are each exactly one `clk_bit` period.
- **Reset.** `rst` asserted mid-period clears `ser` before any further
  `clk_half` edge (the datapath reset is asynchronous because reset stops
  that domain's clock), and clears the divider on the next `clk_bit` edge.
- **Reduction.** The `ser` stream is the LSB-first serialization of the
  characters the encoder itself produced, over random active and blanking
  symbols.
- **Pair order.** `ser[0]` is the earlier bit of every pair: checked on its
  own, because a DUT with the two bits swapped still produces a
  self-consistent stream.

### `tmds_tx_digital`

The SKY130 top, at the real 720p60 periods. Three data lanes are driven by
three independent generators (different burst lengths, different data), and
the clock lane is checked alongside them. The final 2:1 multiplexer is not
simulated -- it is separate work -- but **modelled**: in every `clk_half`
cycle the bench samples `ser[0]` in the middle of the high half and `ser[1]`
in the middle of the low half, which are the two bits the multiplexer would
put on the wire, in order. All checks are made on that sampled stream.

- **Timebase.** The simulator runs at 100 fs precision (the runner sets
  1 ns / 100 fs), so the bench's periods are 1346.8 ps bit, 13468.0 ps pixel
  and 2693.6 ps half-rate -- 742.5 MHz, 74.25 MHz and 371.25 MHz to within a
  part per million. The first test measures one period of each input clock
  off the DUT's pins and checks the simulator's step size, so that is a
  checked fact, not a comment.
- **Reset holds the handoff quiescent.** With reset asserted and non-idle
  inputs toggling, every `ser` is `00` and every `clk_half` is low, read
  twice per bit period.
- **Four-lane handoff, bit exact.** Every 10-bit character is rebuilt from
  its five ordered pairs per pixel period and compared bit for bit, LSB
  first, from the two start-up pairs through the encoder's post-reset flush
  into blanking (all four control tokens on every lane) and active video;
  the whole wire-order bit stream is compared as well. The expected stream
  is predicted position for position, not found by searching for an
  alignment: the clocks are exactly 10:1 and reset is released as the top's
  contract requires, so every pair's time is known. An alignment search
  would hide exactly the lane-to-lane misalignment this bench exists to
  catch.
- **Forwarded clock lane.** The clock character's wire bits are a pixel-rate
  square wave: a rising edge on every `clk_pix` rising edge, a falling edge
  half a pixel period later, 50 % duty, one pixel period per cycle.
- **Half-rate clock on every lane.** Each `clk_half` is `clk_bit` / 2, all
  four agree, the value is stable across each bit period, and every edge is
  timed: the first one bit period after the reset release, each later one a
  bit period after the last.
- **Mid-stream reset and recovery.** Reset asserted a quarter period into a
  `clk_half` cycle clears the pairs with no clock edge in between and the
  dividers on the next `clk_bit` edge; after a release per the contract the
  stream is again the exact prediction.

The module benches find their streams by alignment search and drive rounded
periods (1348 / 13480 ps); they inherit both from upstream, and both are
right for them, since each verifies one module's function and the function
depends only on the exact 10:1 ratio. The top bench is where the four lanes
have to line up and where the 720p60 rates are actually used.

## Gate-level leg: the as-built netlist

`tmds_tx_digital/gate_level/` runs the unmodified
`test_tmds_tx_digital.py` on `layout/tmds_tx_digital.asbuilt.v`, the netlist
the route wrote and LVS compares with the layout, through
`klt functional-verification` with the PDK's `sky130_fd_sc_hd` Verilog
models.

**It covers function, not timing.** Gates and flops have zero delay, no SDF
is annotated, and the clock periods are only labels on the waveform. A pass
says the netlist computes what the RTL bench checks; it says nothing about
whether the routed block does so at 720p60. That is STA's question
(`flow/README.md`).

```bash
python3 verification/tmds_tx_digital/gate_level/runner.py --pdk-root <root>
python3 -I verification/tmds_tx_digital/gate_level/check_report.py   # CI: stdlib only
```

`runner.py` needs Icarus, `uvx` (for the pinned klt; `KLT=` overrides) and the
sky130A PDK at the open_pdks revision `flow/reports/synthesize.json` names.
It writes three committed files:

| File | Content |
|---|---|
| `report.json` | the klt report of the as-built netlist, with its sha256 |
| `negative_control.report.json` | the same suite on a copy with `ser_0` and `ser_1` swapped (generated, not committed); it must fail |
| `bench_inputs.json` | hashes of the test module and its model, which klt does not record |

`request.json` is the one place that names the netlist. After a new route,
re-run `runner.py` and commit the three files; until then `check_report.py`
fails. It also fails when the request, the bench or the klt pin changes. It
cannot check the PDK models' bytes; on a host with the PDK,
`klt functional-verification request.json --check report.json` does.
The hosted CI installs neither the PDK nor runs this simulation.

### Why zero delay does not race here

The models carry no delay: they write `` `UNIT_DELAY `` before each flop,
nothing defines it, and Icarus reads it as empty (it warns once per use in
the build log). So which value a flop captures when its clock and data move
at the same time step depends on the simulator's event order. Where that can
happen in this netlist:

- **`clk_pix` and `clk_half` edges never coincide.** Under the reset release
  the top requires, `clk_half` rises an odd number of bit periods after the
  release edge and `clk_pix` rises an even number. The handoff registers
  therefore never capture pixel registers in the time step they change.
- **Inputs** are driven on `clk_pix` falling edges, half a pixel period from
  the edge that samples them.
- **One `clk_half` flop samples `clk_pix` itself** in each lane, and once per
  pixel period that coincides with `clk_pix` falling. `flow/README.md` treats
  this as a functional don't-care. Zero-delay simulation does not test that
  claim: it resolves the coincidence one way only.
- **Flops in the same clock domain** launch and capture on one edge. Here
  zero delay does depend on event order: every leaf of a clock tree sits the
  same number of buffers from its root, so Icarus delivers the clock to the
  capturing flop before the launching flop's new value reaches it. This is
  behaviour of the simulator, not a guarantee of the language.

The last point is checked, not only argued. `--unit-delay` gives every flop a
clock-to-Q delay, so new data arrives strictly after the zero-delay clock
trees have settled and no event order is involved:

```bash
python3 verification/tmds_tx_digital/gate_level/runner.py --pdk-root <root> --unit-delay '#0.050'
```

At 1 ps and at 50 ps, four of the six tests pass, including both that compare
whole data streams (`test_four_lane_handoff_bit_exact`,
`test_forwarded_clock_lane`). The other two fail by construction, on
expectations that hold only at zero delay:
`test_half_rate_clock_on_every_lane` finds each `clk_half` edge late by
exactly the delay, and `test_mid_stream_reset_and_recovery` reads `ser`
100 fs after asserting reset. This mode records nothing and is not evidence
of timing.

## Negative controls

One per bench, under `<bench>/negative_control/`, each a copy of the DUT
with a single injected defect documented in its header:

| Bench | Negative control | Injected defect | Caught by |
|---|---|---|---|
| `tmds_encoder` | `tmds_encoder_broken.v` | the running-disparity update is subtracted instead of added in the `cnt == 0 or disparity == 0` branch | `test_exhaustive_equivalence_and_invariants` (1 of 3) |
| `tmds_serializer` | `tmds_serializer_broken.v` | the two bits of every pair are swapped | the reduction and pair-order tests (3 of 5) |
| `tmds_tx_digital` | `tmds_tx_digital_broken.v` | lane 1's encoder reads lane 0's data bus | the two tests that check lane data (2 of 6) |

The rule: the broken copy declares the **same module name and port list**, so
the *same, unmodified* test module runs against it; the defect is documented
in the broken file's header; and `runner.py` asserts the broken variant
fails, in the same CI job that runs the real bench.

## Pinned toolchain

| Tool | Verified version | Pin mechanism |
|---|---|---|
| cocotb | 2.0.1 | `verification/requirements.txt` (exact) |
| Icarus Verilog | 12.0 and 13.0 | CI installs Ubuntu's `iverilog` apt package and prints `iverilog -V` |
| Yosys | 0.67 | CI installs Ubuntu's `yosys` apt package and prints `yosys -V` |
| Python | 3.12 | CI: `actions/setup-python@v5` with `python-version: "3.12"` |

cocotb is the strict pin, because its API changes across versions in ways
that silently change bench behavior (`cocotb.runner` became
`cocotb_tools.runner`; `Clock(..., units=...)` became `unit=...`). Icarus
and Yosys are pinned by recording what the benches were verified against and
printing the CI-resolved version in every log; if a CI package bump ever
changes bench behavior, that line is the first place to look.

## Verilog dialect

**Verilog-2005, no vendor extensions.** `rtl/` sources are consumed
unmodified by Icarus Verilog (here) and by Yosys (the smoke check below, and
later synthesis): plain `module`/`endmodule`, `reg`/`wire`,
`always @(...)` blocks, `function`/`endfunction`. No `always_comb`,
`always_ff`, `logic`, interfaces or packages. CI asserts the whole top
elaborates cleanly under Yosys:

```bash
yosys -p "read_verilog rtl/tmds_encoder.v rtl/tmds_serializer.v rtl/tmds_tx_digital.v; hierarchy -check -top tmds_tx_digital; check -assert"
```

Function only: this says the RTL elaborates, nothing about timing.

## Recorded runs

Append-only. Each entry is one complete run of all three benches with their
negative controls on a named commit of this repository, with the tool
versions it ran on. Nothing here is edited; a later entry supersedes an
earlier one only by saying why.

### 2026-12-20 -- initial verification of the pinned RTL and the SKY130 top

- **This repository:** the change that introduced the vendored cells, the top
  and these benches, on top of `dca4619` -- the commit this entry first
  appears in.
- **Upstream pin:** `2AMLogic/gf180-tmds-tx@88355642da7f81456837d66e126772418f4397b6`;
  `python3 -I scripts/reuse-check.py`: PASS, 10 pinned files byte-identical.
- **Tools:** Icarus Verilog 13.0 (stable), cocotb 2.0.1, Python 3.12.3, Yosys
  0.67 (elaboration smoke check: "Found and reported 0 problems"). The same
  three runners were then re-run unchanged under Icarus Verilog 12.0 (built
  from the upstream `v12_0` tag, the major version of the apt package CI
  installs), cocotb 2.0.1: identical verdicts on every leg, and the same
  measured 100 fs timebase on the top bench.
- **Yosys:** `hierarchy -check -top tmds_tx_digital; check -assert` passed.
- **`tmds_encoder`:** real DUT 3/3 passed. All 4 control characters match
  the cited DVI 1.0 values; blanking resets the accumulator for 256/256 data
  words; Leg 1 checked 2304 of 2304 (state, data) vectors (9 reachable
  disparity states x 256 data words); transition bound observed max 3;
  round-trip decode 0 failures over 2304 vectors; 460 distinct reachable
  data codes, 0 colliding with the control codes; long-run disparity over
  8180 symbols: observed max 120 against the 452.2 random-walk bound.
  Negative control: 1/3 failed (`test_exhaustive_equivalence_and_invariants`,
  the accumulator sign flip), as required.
- **`tmds_serializer`:** real DUT 5/5 passed. Divider at the 742.5 Mb/s point
  (periods rounded to 1348 ps): 21 edges, all on `clk_bit` rising edges, high
  = low = 1348 ps, period 2696 ps; at the 270 Mb/s point the same with
  3704 ps / 7408 ps. Reduction: 46 encoder characters (460 bits) reproduced
  exactly on `ser` at offset 34, at both rates. Negative control: 3/5 failed,
  as required.
- **`tmds_tx_digital`:** real DUT 6/6 passed, at 1 ns / 100 fs simulator
  precision. Timebase measured off the DUT's pins: 10 `clk_bit` periods =
  1346.8 ps each (742.5007 MHz), 10 `clk_pix` periods = 13468.0 ps each
  (74.2501 MHz); half-rate pair cadence 2693.6 ps (371.25 MHz). Reset: 120
  reads per output over 60 bit periods, all `ser` = `00` and `clk_half` = 0.
  Handoff: 304 frames per lane x 4 lanes = 1216 characters reconstructed
  from 5 ordered pairs each and matched bit for bit, LSB first, after 2
  start-up pairs; lanes carried 247 / 231 / 256 active-video frames and
  53 / 69 / 44 blanking frames, all four control tokens on each. Forwarded
  clock: 304 cycles, period 13468.0 ps, high 6734.0 ps, duty 50.0 %, rising
  edges on the `clk_pix` rising edges. `clk_half` on all 4 lanes: period
  2693.6 ps, high = low = 1346.8 ps, first rise one bit period after the
  release edge, each edge a bit period after the previous. Mid-stream reset:
  pairs cleared without a `clk_half` edge, dividers on the next `clk_bit`
  edge, 64 frames per lane matched exactly after the second release.
  Negative control: 2/6 failed (the two lane-data tests), as required.

### 2026-12-24 -- the serializer with the divider's feedback register

- **This repository:** the change that gives each divide-by-two a feedback
  register (`spec/decision-records/0002-divider-feedback-register.md`), on
  top of `b2b89ea` -- the commit this entry first appears in.
- **Upstream pin:** `2AMLogic/gf180-tmds-tx@88355642da7f81456837d66e126772418f4397b6`,
  unchanged. `rtl/tmds_serializer.v` is now an adapted copy:
  `python3 -I scripts/reuse-check.py`: PASS, 9 pinned files byte-identical, 4
  adapted.
- **Tools:** Icarus Verilog 13.0 (stable), cocotb 2.0.1, Python 3.12.3, Yosys
  0.67 (elaboration smoke check: "Found and reported 0 problems").
- **Result:** all three benches pass with their negative controls failing as
  they must. Encoder: real DUT 3 of 3, broken DUT 1 of 3 failing. Serializer:
  real DUT 5 of 5, broken DUT 3 of 5 failing. Top: real DUT 6 of 6, broken DUT
  2 of 6 failing. The top bench's reset tests are the ones that see the
  change: `clk_half_x` still clears on the next `clk_bit` edge and its first
  edge after a release is still one bit period later.
- **Why again:** the bench modules, the models and the negative controls are
  unchanged; only the DUT under the serializer and top benches changed. The
  entry before this one stands for the encoder and for the benches
  themselves.

### 2026-12-25 -- first gate-level run of the top bench on the as-built netlist

- **This repository:** the change that introduced `gate_level/`, on top of
  `985ed78`.
- **Netlist:** `layout/tmds_tx_digital.asbuilt.v`, sha256
  `348fc3120539de0f91ce474466b1c18b2eb0becedfbb227bd1b5cf75af94be1a`.
- **Tools:** klt 0.10.10 (the pin), Icarus Verilog 13.0, cocotb 2.0.1;
  `sky130_fd_sc_hd` models from open_pdks
  `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.
- **As-built netlist:** 6/6 passed, zero delay (`report.json`). No test
  passed at RTL and failed here.
- **Negative control:** 4/6 passed; `test_four_lane_handoff_bit_exact` and
  `test_mid_stream_reset_and_recovery` failed, as required.
- **Unit-delay diagnostic** (`#0.001` and `#0.050`, not recorded as a
  report): 4/6 passed at both, with the two expected failures described
  above.
- **RTL runners**, unchanged, same host: all three passed with their negative
  controls failing.

### 2026-12-28 -- gate-level run on the feedback-register netlist

- **This repository:** the merge of `main` into the change that adds the
  divider's feedback register; the netlist of the entry above is superseded
  because that change reroutes the block.
- **Netlist:** `layout/tmds_tx_digital.asbuilt.v`, sha256
  `de2831e601869ad6463b9bf9b96c803725dd334fece7d1bb4b8028fb2d398f8d`.
- **Tools:** as in the entry above (klt 0.10.10, the pin; same open_pdks).
- **As-built netlist:** 6/6 passed, zero delay (`report.json`).
- **Negative control:** 4/6 passed; `test_four_lane_handoff_bit_exact` and
  `test_mid_stream_reset_and_recovery` failed, as required.
- **Not re-run:** the unit-delay diagnostic.
