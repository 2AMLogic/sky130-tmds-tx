# Gate-level leg with SDF delays

The six tests of `../../test_tmds_tx_digital.py` on
`layout/tmds_tx_digital.asbuilt.v`, with delays back-annotated from an SDF
that `klt sta` writes from the committed DEF and SPEF, and with the SDF's
setup, hold, recovery, removal and width checks evaluated.

```bash
python3 verification/tmds_tx_digital/gate_level/sdf/runner.py --pdk-root <root>   # ~30 min
python3 -I verification/tmds_tx_digital/gate_level/sdf/check_report.py            # CI: stdlib only
```

It needs Icarus 13.0 (CI's apt Icarus is 12.0, so CI only checks the committed
record), `openroad`, `uvx` and the sky130A PDK at the revision
`flow/reports/synthesize.json` names.

## Files

| File | Content |
|---|---|
| `corners.json` | periods and sample points per corner |
| `toolchain.json`, `shim/iverilog` | this leg's klt pin and one workaround (below) |
| `request-sta.json`, `sta.json` | `klt sta` on the DEF and SPEF at the four corners, at the periods simulated |
| `<corner>.sdf.gz` | the SDF each run annotated (it carries a `DATE`, so it is kept, not regenerated) |
| `<corner>.report.json` | the annotated run |
| `<corner>.checks.log.gz` | one line per evaluated or violated check |
| `<corner>.dropped.txt.gz` | every SDF entry klt removed before annotation |
| `<corner>.fast.report.json`, `.fast.violations.json` | the negative control, and all its violations counted by check |
| `zero_delay_fast.report.json` | the bench at the fastest control clock, without delays |
| `inputs.json` | sha256 of the netlist, DEF, SPEF, bench, settings and shim |

## Record: 2026-12-29 (issue #52)

Tools: klt `0863f12a16ff` (`toolchain.json`), Icarus Verilog 13.0, cocotb
2.0.1, Python 3.12, `sky130_fd_sc_hd` from open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.

Inputs of every run (also in `inputs.json`):

| Input | sha256 |
|---|---|
| `layout/tmds_tx_digital.asbuilt.v` | `348fc3120539de0f91ce474466b1c18b2eb0becedfbb227bd1b5cf75af94be1a` |
| `layout/tmds_tx_digital.def` | `bff5a627e35783df5c446414099ce0f861c242a6127132ecf02219f412d902fe` |
| `layout/tmds_tx_digital.spef` | `0cd8a82359660be0cfd04e7bb18119e7eb56b62e5e3b65e23541a7827d7e16b5` |

SDF bytes (uncompressed), as `sta.json` and each report record them:

| Corner | SDF sha256 |
|---|---|
| `ss_n40C_1v60` | `9f23553d32cd317acec4ba6fa4190c35a5592883925c1b115d96efdb5332616b` |
| `ss_100C_1v60` | `f9ad159349a63a17a373dd0a4470f845656a5ab84a204159791514221e67061a` |
| `tt_025C_1v80` | `c438ebf6deddc9e24df159c9478e853d2518b3ff2c38781d0c6d0d63912818f1` |
| `ff_n40C_1v95` | `91b781643c5e1ffc2f8562816fe2e89eaf7756724a97aa8620f57a60ef9e3d9e` |

### Clock period per corner

| Corner | `clk_bit` period | Handoff setup / hold | Divider input setup / hold |
|---|---|---|---|
| `ss_n40C_1v60` | **1.6 ns (625 Mb/s; not 720p60)** | +0.703 / +1.789 | +0.171 / +0.451 |
| `ss_100C_1v60` | 1.3468 ns (720p60) | +0.638 / +1.563 | +0.129 / +0.455 |
| `tt_025C_1v80` | 1.3468 ns (720p60) | +0.985 / +1.449 | +0.612 / +0.472 |
| `ff_n40C_1v95` | 1.3468 ns (720p60) | +1.130 / +1.408 | +0.702 / +0.302 |

Slacks in ns from `sta.json`. **`ss_n40C_1v60` is simulated slower than
720p60**, because three divider loops miss setup there at 720p60
(`flow/README.md`); `clk_pix` is 16.0 ns. Nothing here says the block runs at
720p60 at that corner. At each period the only violations `sta.json` lists are
the sampler's coincident hold, and the `ser_*` and `clk_half_*` output
budgets `flow/README.md` assumed (`check_report.py` asserts this).

### Result

All six tests pass at all four corners, with expected values and pair order
unchanged.

| Per corner (same counts at all four) | Count |
|---|---|
| `IOPATH` entries annotated | 2606 |
| `INTERCONNECT` entries annotated | 2208, **all of value 0.000** |
| `INTERCONNECT` entries klt removed, all 0.000 (listed in `*.dropped.txt.gz`) | 453: 87 from a bit of a top-level input bus, 366 across a bit of an internal bus |
| `TIMINGCHECK` sections Icarus drops | 276 (replaced by the monitors) |
| SDF annotation errors | 0 |
| Timing checks declared / evaluated | 1824 / 1824 (552 setup, 552 hold, 56 recovery, 56 removal, 608 width) |
| Timing checks violated | 0 |
| Unevaluated checks | 0 |

**The wire delays are not in this simulation in any useful sense.** Every
`INTERCONNECT` entry is below the SDF's 1 ps resolution. What is annotated is
cell delay, computed with the extracted wire capacitance as load.

**The two STA model-property violations do not appear, for different reasons.**

- *The sampler's coincident sample* (`clk_pix -> u_ser_x/_48_/D`). `pix_d`'s
  data changes with `clk_pix` at the port, well before the `clk_half` edge has
  come down the divider and its tree. The change is further ahead of the edge
  than the setup window, so a window check sees nothing: the flop simply
  captures the new value, which is what STA's hold violation describes. klt's
  input-race list names the four `_48_` flops at `ff_n40C_1v95`. That this is
  harmless rests on the six tests passing, not on the zero count.
- *Reset removal against a stopped clock.* The dividers hold `clk_half` low
  while `rst` is asserted, so no clock edge sits near the release. The removal
  checks count as evaluated because earlier edges are compared with the
  release; recovery is evaluated against the first edge after it.

The `clk_pix` to `clk_half` handoff (`u_enc_x` to the `sh` registers) and the
`clk_pix` input stage are among the evaluated setup and hold checks, with no
violation.

klt's input-race list also names four `u_enc_x` data pins at `ss_100C_1v60`.
By inference (klt does not give times), these are the two places where the
bench changes data on a `clk_pix` edge, both with `rst` asserted.

### What the bench does differently with delays

All five settings are plusargs that are absent, so without effect, on the RTL
and zero-delay legs. Delays below are from the annotated netlist. Ticks are
100 fs; the values are in `corners.json`.

| Change | Setting | Delay that requires it (`ss_n40` / `ss_100` / `tt` / `ff`, ns) |
|---|---|---|
| Both mux sample points move later, and each cycle is sampled by its own coroutine because the second sample can now pass the next rising edge | `sample_delay` 1.335 / 1.25 / 0.63 / 0.40 | `ser` changes 2.39-2.73 / 2.23-2.53 / 1.14-1.29 / 0.73-0.83 after the launching `clk_half` edge, while the `clk_half` output rises only 1.17-1.28 / 1.09-1.17 / 0.56-0.60 / 0.36-0.40 after it |
| `clk_half` reads move later; each edge must fall between the ideal time and that plus the lag, and like edges must still be exactly two bit periods apart (the zero-delay check is exact equality) | `clk_lag` 1.35 / 1.25 / 0.65 / 0.45 | the `clk_half` outputs lag the ideal edge by 1.02-1.22 / 1.03-1.13 / 0.53-0.58 / 0.35-0.38 as `test_half_rate_clock_on_every_lane` logs it |
| The mid-stream reset test reads `ser` later than 100 fs after asserting `rst` (still before the next `clk_half` rising edge), and reads the dividers `clk_lag` later | `clear_delay` 2.2 / 2.1 / 1.4 / 1.0 | `rst` to `ser` takes up to 2.08 / 1.95 / 1.03 / 0.69 |
| Each test holds the clocks low, with `rst` asserted and inputs idle, before starting them | `quiet` 5 | without it a test's first inputs move on its first clock edge and a restarted clock can cut a pulse short; a trial run reported setup and width violations at those instants only |

The sample points are chosen inside the window in which the pair is stable
relative to the `clk_half` output. They are a bench model of a multiplexer
that does not exist yet (issue #3), **not** a requirement met: they say that a
consumer of `ser` must sample about that late after `clk_half`.

### Negative control

The same netlist and SDF with a clock below what the corner supports. Each
run fails on its timing checks:

| Corner | `clk_bit` | Violations | Where the setup violations are |
|---|---|---|---|
| `ss_n40C_1v60` | 1.1 ns | 10110 setup, 28944 width | divider loops (`_47_`) and others |
| `ss_100C_1v60` | 1.0 ns | 10201 setup, 29104 width | mostly the lane 0 divider loop |
| `tt_025C_1v80` | 0.5 ns | 13488 setup, 28948 width | two divider loops |
| `ff_n40C_1v95` | 0.4 ns | 672 setup | the lane 1 sampler only; the divider loops still met their checks |

The same bench at 0.4 ns **without** delays passes all six tests, so no
assertion in it depends on the period. The data tests also fail in the fast
runs, but with sample points chosen for a slower clock that alone proves
nothing; the check violations are the evidence.

### Limits

- A monitor only sees the events this stimulus produces, and only inside its
  window. A zero violation count is not timing closure; STA is.
- One delay value per corner (`typ`), no jitter, no derate, ideal input clocks.
- Icarus does not turn a violation into `X`.

## Tool workarounds

- **klt pin.** Timing checks need klt 0.10.14 or newer, but 0.10.14 and
  0.10.15 simulate interconnect delays wrongly with them on
  (klayout-tools#11859), so this leg pins a development commit.
- **`shim/iverilog`** (klayout-tools#12080). The generated monitors log through
  static tasks, so simultaneous calls record each other's check id: without
  the shim 336 of the 1824 checks were reported as never evaluated. The shim
  makes the two tasks `automatic` and changes nothing else. Drop it when the
  pin has the fix.
