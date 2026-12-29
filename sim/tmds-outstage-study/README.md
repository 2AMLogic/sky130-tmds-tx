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
signed `V_BS` (body minus source) reaches +13.87 mV across the 28 active
comparison corners and +17.5 mV across the original 45. The tail node rings
below ground when the output device switches off, taking `V_BS` above
proposed row S2's upper bound of 0 V. The negative excursion to −0.815 V
is inside the rule. At those 28 corners, the study compares isolated-well
devices and alternative topologies in both states. It measures thin-oxide
overshoot on the shared mux and enable path for each output load.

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
only variables are the output stage and, where stated, the bias. The different
loads on the mux can change transient peaks even with the same front-end
netlist.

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

**Four of the ten candidate/state combinations have a fleet report covering all
28 corners.** The 2026-12-29 retry produced zero new reports. The ranking on
issue #3 remains provisional. [Current record (r3)](records/20261226-171041-51aa5ac.r3.md)

| Candidate | Active (28 corners) | Disabled (28 corners) |
|---|---|---|
| `current` | Pad `V_BS` −0.8152 to +0.01387 V. Settled swing 0.823–0.864 Vpp, sink current 8.20–8.62 mA. Edges and skew meet the study bounds at 28/28. | Pad `V_BS` reaches +0.1352 mV. All 28 exceed the 0 V upper bound. |
| `cascoded` | Pad `V_BS` −1.840 to −0.401 V. Settled swing 0.806–0.849 Vpp, sink current 8.05–8.50 mA. Skew stays within ±34 ps. Edges fall below 75 ps at 24/28. | Missing |
| `iso5v` (model only) | Pad `V_BS` is zero. Settled swing 0.836–0.878 Vpp, sink current 8.33–8.76 mA. Edges and skew meet the study bounds at 28/28. | Missing |
| `iso20v` | Missing | Missing |
| `flipped` | Missing | Missing |

The measured active excesses above 1.98 V are **72.15 mV** for `current`,
**79.86 mV** for `cascoded` and **75.10 mV** for `iso5v`, all on
`xdut.xmp_enb` DS. At each peak corner, that terminal spends 22.394 ns,
16.280 ns and 21.529 ns above 1.981 V, respectively. For `current.disabled`
the excess is **74.43 mV** on `xdut.xmuxp.xmn_t3` DS, with 0.675 ns above
1.981 V. The required allowances for the missing states are unknown.

The first retry (`batch-11`) stopped during validation because the batch
provision script was unset. With the script supplied, `batch-12` recorded an
error and a null fleet job ID for each of the six requests. The AWS CLI
reported that the `batch-runner-submit` profile was missing. The earlier
capacity refusal belongs to `iso5v.disabled` on December 26 (job
`klt-sim-1287c9e1669c`). [Preflight diagnostic](corners/20261226-171041-51aa5ac/klt-stderr-batch-11.txt)
· [Retry manifest](corners/20261226-171041-51aa5ac/batch-12/set-manifest.json)
· [Submit profile check](corners/20261226-171041-51aa5ac/batch-12/submit-profile.txt)

Resume from the repository root on a host runtime with the fleet submit
profile and `KLT_BATCH_PROVISION_SCRIPT` configured. Select the members still
missing from the bundle and run two at a time with `--wait-for-capacity 600`.
[Fleet runtime decision](https://github.com/2AMLogic/2am/issues/9410)

```console
export PDK_ROOT=$HOME/.ciel PDK=sky130A
study_id=20261226-171041-51aa5ac
members=$(PYTHONPATH=sim python3 -c '
import sys
import tmds_outstage_study as study
bundle = study.EXP_DIR / "corners" / sys.argv[1]
print(",".join(f"{c}.{s}" for c, s in study.missing_members(bundle)))
' "$study_id")
if [ -n "$members" ]; then
    python3 sim/tmds_outstage_study.py rerun "$study_id" "$members" 2
fi
```

Once the six reports exist, grade the completed bundle and append its record:

```console
python3 sim/tmds_outstage_study.py record 20261226-171041-51aa5ac --supersede "the six missing members have now run"
```

## Method

* **Comparison set**: the 28 corners of the adopted design's active report
  with output-NFET `|V_BS|` > 0.5 V under the original screen
  ([record](../tmds-lane-pvt/records/20261220-095727-a4cb028.md)). They include
  all 15 `VDD1V8` = 1.98 V points. Each candidate runs the set in the active
  and the disabled state.
* **Deck**: the lane workflow's testbench (`sim/tmds-lane-pvt/body.spice`),
  stimulus and measurement definitions, verbatim; only the lane and bias
  includes differ. The lane's request builder generates the per-device SOA
  entries once, using the study's oxide classes so `nfet_20v0_iso` is graded
  as a 5 V-gate device.
* **Added measurements**: the settled differential level of each bit polarity
  (the fixed-one preamble at 2-8 ns, and the last three UIs of the PRBS7's
  longest zero run, UIs 18 to 21), and the time every thin-oxide terminal
  pair spends beyond 1.98 V over the run. The time count ignores the first
  millivolt above the rating so a terminal parked at the 1.98 V rail is not
  counted.
* **Execution**: the fleet runs `klt sim` with `--wait-for-capacity 600`.
  The initial set names all ten requests. A resume submits the missing
  members. Netlists are derived with `klt netlist --block --erc`.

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
