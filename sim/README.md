# sim

Analog testbenches and PVT corner results. `harness/` carries the generic
sim-harness-core library (see `harness/README.md`): PDK discovery and
append-only evidence reservation.

**Simulator entry point: `klt sim`.** Every grid is a `klt sim` request driven
by an experiment script such as `tmds_lane_pvt.py` below; the scaffold's local
ngspice CLI and grid executor are retired, so nothing under `sim/` launches
ngspice itself. A new experiment follows the same shape: generate its request,
submit it on the batch fleet, keep the request and report in a reserved
`corners/<id>/` bundle, and render the record from the report.

## `tmds-lane-pvt` -- the TMDS lane driver across the 45-corner matrix

`design/tmds_lane` (plus the shared `design/bias_tail` reference) into the DVI sink
termination: 50 Ω to `AVCC` on each line and a 1.5 pF pad load. Two `klt sim` requests
cover the two states the SOA audit needs:

| Request | State | Measures |
|---|---|---|
| `request-active.json` | `EN` high, PRBS7 then a 1010.. clock pattern at 742.5 Mb/s | differential transient excursion, 20 %-80 % differential rise/fall, per-pin edge diagnostics, intra-pair skew, eye height and width, `VDD1V8` / `AVCC` / `IREF` currents, SOA of every device |
| `request-disabled.json` | `EN` low for 60 ns with transitions on both mux inputs | output levels, supply currents, SOA of every device |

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
python3 sim/tmds_lane_pvt.py submit 20261220-095727-a4cb028  # rerun, naming the record it supersedes
python3 sim/tmds_lane_pvt.py record <id>  # render sim/tmds-lane-pvt/records/<id>.md
```

`write` derives the per-device SOA (`stress`) entries from the klt-derived
schematics, so every device of `design/tmds_lane.spice` and `design/bias_tail.spice`
is covered without a hand-maintained list (it refuses if the device count changes).
`submit` reserves `corners/<id>/` first (append-only, `INCOMPLETE` until the record
is written) and keeps each request, report and klt transcript there. `record`
checks each report against the expected physical grid and renders the submission-time
Git revision, dirty state, request hashes and circuit input hashes. A completed
grid with a limit violation produces a FAIL record. A missing or duplicate
condition leaves the bundle incomplete. Existing records are never overwritten. Results are append-only evidence: a re-run writes a new record; a corrected
record should say which one it supersedes.

**Working targets, not a ratified spec.** `spec/` has no ratified spec yet (issue #1).
The limits screened here (whole-transient differential excursion 0.8–1.2 Vpp,
20 %-80 % edges 75 ps to 0.40 UI, intra-pair skew within 0.15 UI, thin-oxide
terminals ≤ 1.98 V, thick-oxide gate ≤ 5.5 V and drain ≤ 10.5 V) come from the
working targets used at submission and issue #3.
Settled differential swing (0.8–1.2 Vpp) and single-ended swing (0.4–0.6 V)
remain open on #3. Overshoot and undershoot can make the excursion screen pass
even when the terminated levels have insufficient separation. The
[proposed specification](../spec/target-spec.md#32-swing-high-level-and-common-mode-e2-e3)
now defines E2 using the mean of the middle 50 % of each UI, and E4 using
steady-state references and per-transition edge extrema. Those measurements
remain open on #3.
The output NFET also has a signed SPICE validity interval of −5.5 to 0 V
for VBS. The requests measure its minimum and maximum over the full transient.
[SkyWater device details](https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html#v-10-5v-nmos-fet).

The [correction record](tmds-lane-pvt/records/20261220-093153-13e9520.md)
contains the reconciliation of the original 45-corner jobs and local probes
of the review findings. The corrected 45-corner active and shutdown batch runs, with the launch timing matched to the RTL, are in [20261220-095727-a4cb028](tmds-lane-pvt/records/20261220-095727-a4cb028.md) (completed FAIL; design fixes stay on #3). The
[swing and timing interpretation addendum](tmds-lane-pvt/records/20261220-102323-8639f73.md)
qualifies the measured excursion and timing screens.

### Measurement definitions

The edge and skew figures are integrals over the linearized 5 ps grid of the
clock-pattern window (28 edges per direction). Their low/high references are
the whole-transient voltage minimum and maximum, which include overshoot and
undershoot. The archived 20/80 % and 50 % timing results use these references.

- transient excursion = maximum minus minimum of OUTP − OUTN over the full run.
  A pass on this screen leaves the settled swing target open.
- rise time = mean over rising edges of the time OUTP − OUTN spends between its 20 %
  and 80 % levels with a positive slope. The fall measurement uses a negative slope.
  Each pin is also measured for diagnosis.
- skew = the 50 % rise crossing of `OUTP` minus the 50 % fall crossing of `OUTN` in
  the same UI (`skew_pr_nf`), and the complementary pairing (`skew_pf_nr`); negative
  when the rising line leads;
- eye: `klt sim`'s phase fold of `v(outp) - v(outn)` over 123 PRBS7 UIs, height at
  the best sampling phase and width at the decision level.

The unit tests under `tests/` run with:

```console
python3 -m unittest discover -s sim/tests
```

## `tmds-outstage-study` -- output-stage comparison (issue #3)

Evidence for the operator's output-stage decision, and nothing else: no
candidate is adopted and no limit changes. Four candidate output stages (an
isolated-well what-if on the 5 V NFET, the PDK's `nfet_20v0_iso`, a thin-oxide
switch under a 5 V cascode, and a grounded 5 V switch under a 5 V current
source) and the adopted design run the 28 comparison corners in both states
with the lane workflow's testbench, stimulus and measurement definitions.
The study states the PDK's support for an isolated-well 5 V device with
citations, the thin-oxide allowance each candidate would need above 1.98 V
with its duration, and a verdict count against the existing limits.
See [`tmds-outstage-study/README.md`](tmds-outstage-study/README.md) and the
record under `tmds-outstage-study/records/`.

### Config

`pdk.json` names the PDK (`sky130A`, `libs.tech/combined/sky130.lib.spice`, whose
`tt`/`ff`/`ss`/`fs`/`sf` sections are the five process corners) and `toolchain.json`
declares the open_pdks revision; no code compares the installed PDK against it. The five sections all load the
typical resistor and capacitor parameters, so passive spread is not covered by the
plain matrix; this block uses no resistors or capacitors on chip.

## Divider characterization

The [divider bench](divider-pvt/README.md) compares a dynamic divide-by-two and the data-lane library implementation at identical input slews and output load. It measures division, duty, power, frequency and pulse-width limits for the decision on #27.
