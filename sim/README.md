# sim

Analog testbenches and PVT corner results. `harness/` carries the generic
sim-harness-core scaffold (see `harness/README.md`); `metrics.py` is the pure-Python
waveform metric extraction with its unit tests in `tests/`.

## `tmds-lane-pvt` -- the TMDS lane driver across the 45-corner matrix

`design/tmds_lane` (plus the shared `design/bias_tail` reference) into the DVI sink
termination: 50 Ω to `AVCC` on each line and a 1.5 pF pad load. Two `klt sim` requests
cover the two states the SOA audit needs:

| Request | State | Measures |
|---|---|---|
| `request-active.json` | `EN` high, PRBS7 then a 1010.. clock pattern at 742.5 Mb/s | differential swing, 20 %-80 % rise/fall of each line, intra-pair skew, eye height and width, `VDD1V8` / `AVCC` / `IREF` currents, SOA of every device |
| `request-disabled.json` | `EN` low, stimulus still running | output levels, supply currents, SOA of every device |

**Corner matrix**: process `tt ff ss fs sf` × temperature −40 / 27 / 125 °C × paired
supply points. `VDD1V8` and `AVCC` are zipped by index on `corners.params` -- 1.62 V
with 3.135 V, 1.80 V with 3.30 V, 1.98 V with 3.465 V -- so the matrix is 45 points,
not the 135-point cross product. The pairing is recorded in every record.

**Host rule**: the grid goes to the batch fleet as a `klt sim` request with
`--wait-for-capacity 600`, never as a local `ngspice -b` loop. A single-corner
debug probe may run locally (`klt sim <request> --backend local` with a one-corner
copy of the request).

```console
python3 sim/tmds_lane_pvt.py write        # regenerate stimulus.spice and both requests
python3 sim/tmds_lane_pvt.py submit       # both grids on the batch fleet; reserves a record id
python3 sim/tmds_lane_pvt.py record <id>  # render sim/tmds-lane-pvt/records/<id>.md
```

`write` derives the per-device SOA (`stress`) entries from the klt-derived
schematics, so every device of `design/tmds_lane.spice` and `design/bias_tail.spice`
is covered without a hand-maintained list (it refuses if the device count changes).
`submit` reserves `corners/<id>/` first (append-only, `INCOMPLETE` until the record
is written) and keeps each request, report and klt transcript there. `record`
renders the Markdown record from the two reports and never overwrites an existing
one. Results are append-only evidence: a re-run writes a new record; a corrected
record should say which one it supersedes.

**Working targets, not a ratified spec.** `spec/` has no ratified spec yet (issue #1).
The limits graded here (differential swing 0.8–1.2 Vpp, 20 %-80 % edges 75 ps to
0.40 UI, intra-pair skew within 0.15 UI, thin-oxide terminals ≤ 1.98 V, thick-oxide
gate ≤ 5.5 V and drain ≤ 10.5 V, thick-oxide source-bulk ≤ 0.5 V as a design rule)
are the README draft table and the issue's numbers. A later mismatch against the
ratified spec is recorded, never fixed by editing the limits to make a result pass.

### Measurement definitions

The edge and skew figures are integrals over the linearized 5 ps grid of the
clock-pattern window (28 edges per direction), so each uses the corner's own
low/high level:

- rise time = mean over rising edges of the time the line spends between its 20 %
  and 80 % levels with a positive slope; fall time likewise with a negative slope;
- skew = the 50 % rise crossing of `OUTP` minus the 50 % fall crossing of `OUTN` in
  the same UI (`skew_pr_nf`), and the complementary pairing (`skew_pf_nr`); negative
  when the rising line leads;
- eye: `klt sim`'s phase fold of `v(outp) - v(outn)` over 120 PRBS7 UIs, height at
  the best sampling phase and width at the decision level.

`metrics.py` re-derives the same figures in pure Python from (time, voltage)
samples, for cross-checking a dumped waveform; `tests/test_metrics.py` runs them on
synthetic waveforms, including a closed-eye negative case:

```console
python3 -m unittest discover -s sim/tests
```

### Config

`pdk.json` names the PDK (`sky130A`, `libs.tech/combined/sky130.lib.spice`, whose
`tt`/`ff`/`ss`/`fs`/`sf` sections are the five process corners) and `toolchain.json`
pins the open_pdks revision for the generic harness. The five sections all load the
typical resistor and capacitor parameters, so passive spread is not covered by the
plain matrix; this block uses no resistors or capacitors on chip.
