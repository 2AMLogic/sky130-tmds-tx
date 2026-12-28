# tmds-outstage-study

Output-stage comparison study for issue #3, per the operator ruling of
2026-12-26. **Evidence and a ranked recommendation only**: no candidate is
adopted, no limit changes, and nothing under `design/` or `spec/` moves. The
candidate cells live here, apart from the adopted design.

Script: [`../tmds_outstage_study.py`](../tmds_outstage_study.py). Records:
[`records/`](records/); evidence bundles under [`corners/`](corners/).

## What was asked

The adopted lane (`design/tmds_out`) switches the pad with a `nfet_g5v0d10v5`
whose body is the substrate (VSS) and whose source is the tail node. Its
signed `V_BS` (body minus source) reaches +17.5 mV in the active state at the
28 corners the operator named (the tail node rings 17.5 mV below ground when
the output device switches off), beyond proposed row S2's upper bound of 0 V.
The 0.815 V negative side of the same quantity is inside the rule. The study
compares, at those 28 corners in both states, what an isolated well would
change and what a different topology does instead, and measures the
thin-oxide overshoot of the mux and enable path that no output-stage change
is expected to move.

## Candidates

| Name | Output stage | Bias | Status |
|---|---|---|---|
| `current` | the adopted `design/tmds_lane`: 5 V NFET (body at VSS) over the thin-oxide tail | adopted `bias_tail` | baseline, not rewritten |
| `iso5v` | the same 5 V NFET with its body tied to its source | adopted | **model-level what-if**: the PDK has no such device |
| `iso20v` | `nfet_20v0_iso`, the PDK's isolated-well NMOS, 1440 um | adopted | PDK-supported end to end |
| `cascoded` | thin-oxide `nfet_01v8` switch (120/0.15) under a `nfet_g5v0d10v5` cascode (360 um) gated by `VDD1V8`, over the adopted tail | adopted | uses adopted devices only |
| `flipped` | grounded `nfet_g5v0d10v5` switch (360 um) beneath a `nfet_g5v0d10v5` current source (680 um) | `nfet_g5v0d10v5` reference, 20 um, x34 | uses adopted devices only, new bias |

Each candidate is a complete lane cell: the adopted `mux21_en` pair and `ENB`
inverter are unchanged (regression-checked by
[`test_tmds_outstage_study.py`](../tests/test_tmds_outstage_study.py)), so the
only variables are the output stage and, where stated, the bias. The mux and
enable devices keep their thin-oxide overshoot in every candidate by
construction; the study measures it per candidate rather than assuming it.

Sizing notes. `cascoded` keeps the adopted 360 um device as the cascode; its
gate at `VDD1V8` holds the switch's drain below `VDD1V8 - V_th`, so no
thin-oxide terminal can follow the pad (S3). `flipped` needs a 5 V reference
because a 5 V NFET does not conduct usefully at the thin-oxide `VBIAS`; its
current source sits on the switch's drain, so the reference runs at twice the
current density of the output device (x34) to land near the target current.
`iso20v` uses four times the 5 V device's width (its channel is fixed at
1.5 um) and the model's finger width limit (1.0 mm) is met with `mult`.

## PDK support for an isolated-well 5 V NFET: no

From the pinned install (`sim/toolchain.json`, open_pdks `f6eeac7d`):

| Evidence | Finding |
|---|---|
| `libs.tech/xschem/sky130_fd_pr/` | `nfet_g5v0d10v5.sym` has pins `D G S B` and no well pin; there is no `nfet_g5v0d10v5_iso` symbol. The only isolated NMOS symbol is `nfet_20v0_iso.sym` (`D G S B sub`). |
| `libs.tech/combined/continuous/models_fet/` | `sky130_fd_pr__nfet_g5v0d10v5 d g s b` has no `sub` pin and no deep-N-well area; `sky130_fd_pr__nfet_20v0_iso d g s b sub` carries the deep-N-well diode (`xdDrnPsub`, area `adnw`). |
| `libs.ref/sky130_fd_pr/mag/` | no isolated `g5v0d10v5` layout; the `*_iso` cells are `rf_nfet_20v0*_iso`. |
| `libs.tech/klayout/drc/sky130A.lydrc`, `libs.tech/magic/sky130A.tech` | deep-N-well rules exist (`dnwell.2` width 3.0 um, `dnwell.3` spacing 6.3 um, `nwell.5`/`nwell.6`/`nwell.7`), so the layer is supported, but no 5 V device is characterised, modelled or laid out in it. |

So `iso5v` is answerable only at model level: the body terminal exists in the
SPICE subcircuit, and tying it to the source gives the electrical consequence
of an isolated p-well. What that model omits is the deep-N-well junction and
its parasitics. `iso20v` is the PDK's isolated-well NMOS and carries its well
diode in the model.

## Status of the evidence (record `20261226-171041-51aa5ac`)

**Partial: 4 of the 10 members ran at all 28 corners.** Of the other six,
`iso5v.disabled` was refused at launch for capacity (`batch_no_capacity`).
`iso20v.active`, `iso20v.disabled`, `cascoded.disabled`, `flipped.active` and
`flipped.disabled` were never submitted to the fleet (no job id in any
attempt): each set ended, or its client was stopped, before reaching them.
Members that did run also met capacity refusals on the way (friction recorded
under `batch_no_capacity`). Per the host rule nothing was run locally as a
grid. The current record is
[`20261226-171041-51aa5ac.r2`](records/20261226-171041-51aa5ac.r2.md); it
supersedes the first record, whose account of the missing members was wrong.
Its numbers describe only the members that ran:

| Member | Result at the 28 corners |
|---|---|
| `current` active and disabled | the adopted design's regression: output NFET `V_BS` -0.815 to +0.0139 V active, +0.00013 V disabled (S2's upper bound of 0 V missed at 28/28 active corners on the positive side); thin-oxide peak 2.052 V active / 2.054 V disabled on the mux and enable devices, 22.4 ns of the 282 ns active run beyond 1.981 V at ss/125C/1.98 V |
| `cascoded` active | cascode `V_BS` -1.840 to -0.401 V: within S2 at 28/28; settled swing 0.806-0.849 Vpp; sink current 8.05-8.50 mA; differential edges 51-89 ps, **below the 75 ps floor in 24 of 28 corners**; skew within +-33 ps; thin-oxide switch drain peaks at 1.836 V |
| `iso5v` active | `V_BS` 0 at 28/28 (model-level what-if); swing 0.836-0.878 Vpp; current 8.33-8.76 mA; edges 83-168 ps; skew within +-111 ps; mux overshoot unchanged at 2.055 V |
| `iso20v`, `flipped` (both states), `iso5v` and `cascoded` disabled | not run; single-corner development probes only (`corners/<id>/probes/`) |

To finish the set once the fleet has capacity, from the repository root with
`PDK_ROOT` set:

```console
python3 sim/tmds_outstage_study.py rerun 20261226-171041-51aa5ac $(python3 -c "import sys; sys.path.insert(0,'sim'); import tmds_outstage_study as S; print(','.join(f'{c}.{s}' for c,s in S.missing_members(S.EXP_DIR/'corners'/'20261226-171041-51aa5ac')))") 2
```

A finished bundle needs a new record: the PARTIAL ones are append-only and are
superseded, never edited:

```console
python3 sim/tmds_outstage_study.py record 20261226-171041-51aa5ac --supersede "the missing members have now run"
```

## Method

* **Comparison set**: the 28 corners of the adopted design's active report
  with output-NFET `|V_BS|` > 0.5 V under the original screen
  ([record](../tmds-lane-pvt/records/20261220-095727-a4cb028.md)). They include
  all 15 `VDD1V8` = 1.98 V points. Each candidate runs the set in the active
  and the disabled state.
* **Deck**: the lane workflow's testbench (`sim/tmds-lane-pvt/body.spice`),
  stimulus and measurement definitions, verbatim; only the lane and bias
  includes differ. The lane's per-device SOA entries are re-derived under the
  study's oxide classes so `nfet_20v0_iso` is graded as a 5 V-gate device.
* **Added measurements**: the settled differential level of each bit polarity
  (the fixed-one preamble at 2-8 ns, and the last three UIs of the PRBS7's
  longest zero run, UIs 18 to 21), and the time every thin-oxide terminal
  pair spends beyond 1.98 V over the run. The time count ignores the first
  millivolt above the rating so a terminal parked at the 1.98 V rail is not
  counted; the recorded excursions are 72-74 mV.
* **Host rule**: one `klt sim --batch-set` of the ten requests with
  `--wait-for-capacity 600`; netlists derived with `klt netlist --block --erc`.

```console
export PDK_ROOT=$HOME/.ciel PDK=sky130A
python3 sim/tmds_outstage_study.py write      # schematics, bodies, requests
python3 sim/tmds_outstage_study.py netlist    # klt netlist for every candidate cell
python3 sim/tmds_outstage_study.py submit     # reserve a bundle, run the batch set
python3 sim/tmds_outstage_study.py record <id>
```

A fresh candidate's netlists must exist before its requests can be written:
run `write`, `netlist`, then `write` again. Existing records are never
rewritten; a re-run writes a new record.
