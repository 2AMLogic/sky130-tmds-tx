# PDK deck record: `tmds_tx_digital.gds`

Both of the sky130A PDK's own decks find **0 violations** on the committed
digital layout. This is a second result beside klt's curated deck
(`flow/reports/drc.json`). It waives nothing. It covers this GDS only and
says nothing about minimum density, antenna or LVS.

## Inputs

| Item | Value |
|---|---|
| Layout | `layout/tmds_tx_digital.gds`, `sha256:b4ebcbf36b3cefb938d08f188fe6a8812625a79a40e73290c20988e57003a8dc` |
| PDK | sky130A, `open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7` (the revision every `flow/reports/` envelope records) |
| `sky130A_mr.drc` (release 2024.2.11_01.09) | `sha256:caf4a6b08cb12f78d6bb2d120737424c786b3bae8d6489234b9b269e91107bfc` |
| `met_min_ca_density.lydrc` | `sha256:4e4a63809f597bdf9bbf69901fe0df1e8edaf67ad39d659637db7c953e0289b6` |
| klt | `a798840becfaaf58afc60767ee10e6721539611d` (`layout/toolchain.json`) |
| Engine | KLayout 0.30.12, standalone. klt a798840becfa was tested against 0.30.14 and warns about the difference. |

`sky130A_mr.drc` options: `feol=true`, `beol=true`, `offgrid=true`, `seal=true`, `floating_met=true`, `sram_exclude=false`, `thr=2`, `top_cell=tmds_tx_digital`.
Front-end, back-end and off-grid checks are on, and so are the seal-ring and
floating-metal groups. `sram_exclude=false` removes no geometry. The density
deck takes only `top_cell`.

## `sky130A_mr.drc`: 0 violations over 261 rule categories

klt reports `clean` (exit 0). The run asserts the exact category set in
`flow/drc-pdk-rule-categories.txt`, which was listed by running the deck on an
empty layout (`klt drc --list-rule-categories`), not copied from this run.
A category count of zero is not proof that the rule had geometry to check:
the block draws no MiM, high-voltage, pad or redistribution layers, so those
rules pass on empty input. The GDS carries no `areaid:ce` (81/2) core marker.

## Metal density: 0 violations over 6 rules

The density deck applies to a block of this size and was run. It takes one
number per layer over the whole `prBoundary` area. Clear area is 1 − density.

| Rule | Violations | Clear area | Minimum clear area | Density |
|---|---|---|---|---|
| `li1.pd.1d` | 0 | 0.7009 | 0.40 | 29.9 % |
| `m1.pd.1d` | 0 | 0.7471 | 0.40 | 25.3 % |
| `m2.pd.1d` | 0 | 0.9065 | 0.40 | 9.3 % |
| `m3.pd.1d` | 0 | 0.9869 | 0.40 | 1.3 % |
| `m4.pd.1d` | 0 | 0.9006 | 0.40 | 9.9 % |
| `m5.pd.1d` | 0 | 0.9011 | 0.24 | 9.9 % |

The deck checks **maximum** density only. It has no minimum-density rule, so
its zero is not evidence that the layout needs no metal fill: none is drawn,
and met3 is at 1.3 %. Chip-level density has to be checked again on the
assembled die.

klt grades this run `coverage_unknown` (exit 4), not `clean`: the deck
declares a category only when its rule fires, so there is no category set to
assert. The evidence that it computed is the six ratios in its log and the
planted control below.

## Planted errors

Each deck was run with the same options on a scratch copy of the layout made
by `flow/plant_drc_error.py`. The copies are not committed.

| Plant | Result |
|---|---|
| Two 0.30 µm met1 squares, 0.10 µm apart, in free space | `m1.2` once, at the planted gap (x 1.3 to 1.4 µm, y 1.0 to 1.3 µm). Also `m1.x` twice: the squares are floating met1, which the floating-metal group reports. |
| An li1 slab over 70 % of the die | `li1.pd.1d` once; li1 clear area 0.2304. |

## Classification

There are no violations on the committed layout, so there is nothing to
classify as a real defect, a library-cell matter or a missing-fill matter,
and no defect issue is filed. The absent fill noted above is not a finding of
either deck.

## Files and re-running

`summary.json` has every count. For each run there is klt's envelope
(`<run>.json`) and the deck's log and report database (`<run>/`, gzip).
To make a new record, from the repository root:

```bash
export KLT="uvx --from $(jq -r .klt_install layout/toolchain.json) klt"
export PDK_ROOT=<the install holding the sky130A revision above>
python3 flow/run_pdk_drc.py layout/pdk-drc/records/<UTC time>-<commit>
```

## Count per rule, `sky130A_mr.drc`

| Rule | Violations |
|---|---|
| `791_m1.4` | 0 |
| `MR_li.WID.4` | 0 |
| `MR_licon.SP.1` | 0 |
| `MR_lvtn.OVL.2` | 0 |
| `MR_rdl.CON.1` | 0 |
| `MR_thkox.CON.1` | 0 |
| `MR_tunm.CON.1` | 0 |
| `areaid_re_OFFGRID` | 0 |
| `cap2m.1` | 0 |
| `cap2m.11` | 0 |
| `cap2m.2a` | 0 |
| `cap2m.2b` | 0 |
| `cap2m.2b_a` | 0 |
| `cap2m.3` | 0 |
| `cap2m.3_a` | 0 |
| `cap2m.4` | 0 |
| `cap2m.5` | 0 |
| `capm.1` | 0 |
| `capm.11` | 0 |
| `capm.2a` | 0 |
| `capm.2b` | 0 |
| `capm.2b_a` | 0 |
| `capm.3` | 0 |
| `capm.4` | 0 |
| `capm.5` | 0 |
| `ct.1` | 0 |
| `ct.1_a` | 0 |
| `ct.1_b` | 0 |
| `ct.2` | 0 |
| `ct.3` | 0 |
| `ct.3_a` | 0 |
| `ct.3_b` | 0 |
| `ct.4` | 0 |
| `ct_OFFGRID` | 0 |
| `ct_angle` | 0 |
| `diff_OFFGRID` | 0 |
| `diff_angle` | 0 |
| `difftap.1` | 0 |
| `difftap.1_a` | 0 |
| `difftap.1_b` | 0 |
| `difftap.1_c` | 0 |
| `difftap.2` | 0 |
| `difftap.3` | 0 |
| `dnwell.1` | 0 |
| `dnwell.2` | 0 |
| `dnwell_OFFGRID` | 0 |
| `dnwell_angle` | 0 |
| `hvi.1` | 0 |
| `hvi.2a` | 0 |
| `hvi_OFFGRID` | 0 |
| `hvi_angle` | 0 |
| `hvntm.1` | 0 |
| `hvntm.2` | 0 |
| `hvntm_OFFGRID` | 0 |
| `hvntm_angle` | 0 |
| `hvtp.1` | 0 |
| `hvtp.2` | 0 |
| `hvtp_OFFGRID` | 0 |
| `hvtp_angle` | 0 |
| `hvtr.1` | 0 |
| `hvtr.2` | 0 |
| `hvtr.2_a` | 0 |
| `hvtr_OFFGRID` | 0 |
| `hvtr_angle` | 0 |
| `ldntm.1` | 0 |
| `ldntm.2` | 0 |
| `li.1` | 0 |
| `li.3` | 0 |
| `li.5` | 0 |
| `li.6` | 0 |
| `li.7` | 0 |
| `li.8` | 0 |
| `li_OFFGRID` | 0 |
| `li_angle` | 0 |
| `licon.1` | 0 |
| `licon.13` | 0 |
| `licon.13_a` | 0 |
| `licon.17` | 0 |
| `licon.1_c` | 0 |
| `licon.6` | 0 |
| `licon_OFFGRID` | 0 |
| `licon_angle` | 0 |
| `lvtn.1a` | 0 |
| `lvtn.2` | 0 |
| `lvtn_OFFGRID` | 0 |
| `lvtn_angle` | 0 |
| `m1.1` | 0 |
| `m1.2` | 0 |
| `m1.3ab` | 0 |
| `m1.4` | 0 |
| `m1.4a` | 0 |
| `m1.4a_a` | 0 |
| `m1.5` | 0 |
| `m1.6` | 0 |
| `m1.7` | 0 |
| `m1.x` | 0 |
| `m1_OFFGRID` | 0 |
| `m1_angle` | 0 |
| `m2.1` | 0 |
| `m2.2` | 0 |
| `m2.3ab` | 0 |
| `m2.4` | 0 |
| `m2.4_a` | 0 |
| `m2.4_b` | 0 |
| `m2.5` | 0 |
| `m2.6` | 0 |
| `m2.7` | 0 |
| `m2.x` | 0 |
| `m2_OFFGRID` | 0 |
| `m2_angle` | 0 |
| `m3.1` | 0 |
| `m3.2` | 0 |
| `m3.3cd` | 0 |
| `m3.4` | 0 |
| `m3.4_a` | 0 |
| `m3.6` | 0 |
| `m3.7` | 0 |
| `m3.x` | 0 |
| `m3_OFFGRID` | 0 |
| `m3_angle` | 0 |
| `m4.1` | 0 |
| `m4.2` | 0 |
| `m4.3` | 0 |
| `m4.3_a` | 0 |
| `m4.4a` | 0 |
| `m4.5ab` | 0 |
| `m4.7` | 0 |
| `m4.x` | 0 |
| `m4_OFFGRID` | 0 |
| `m4_angle` | 0 |
| `m5.1` | 0 |
| `m5.2` | 0 |
| `m5.3` | 0 |
| `m5.3_a` | 0 |
| `m5.4` | 0 |
| `m5.7` | 0 |
| `m5.x` | 0 |
| `m5_OFFGRID` | 0 |
| `m5_angle` | 0 |
| `mf_OFFGRID` | 0 |
| `mf_angle` | 0 |
| `moduleCut.1` | 0 |
| `ncm.1` | 0 |
| `ncm.2a` | 0 |
| `ncm_OFFGRID` | 0 |
| `ncm_angle` | 0 |
| `npc.1` | 0 |
| `npc.2` | 0 |
| `npc_OFFGRID` | 0 |
| `npc_angle` | 0 |
| `nsdm.1` | 0 |
| `nsdm.2` | 0 |
| `nsdm.3` | 0 |
| `nsdm.4` | 0 |
| `nsdm.5` | 0 |
| `nsdm.6` | 0 |
| `nsdm.6a` | 0 |
| `nsdm_OFFGRID` | 0 |
| `nsdm_angle` | 0 |
| `nsdm_psdm_overlap` | 0 |
| `nsm.1` | 0 |
| `nsm.2` | 0 |
| `nsm_OFFGRID` | 0 |
| `nsm_angle` | 0 |
| `nwell.1` | 0 |
| `nwell.2a` | 0 |
| `nwell.6` | 0 |
| `nwell.9` | 0 |
| `nwell_OFFGRID` | 0 |
| `nwell_angle` | 0 |
| `pad.2` | 0 |
| `pad_OFFGRID` | 0 |
| `pad_angle` | 0 |
| `poly.1a` | 0 |
| `poly.2` | 0 |
| `poly.3` | 0 |
| `poly_OFFGRID` | 0 |
| `poly_angle` | 0 |
| `psdm.1` | 0 |
| `psdm.2` | 0 |
| `psdm.3` | 0 |
| `psdm.4` | 0 |
| `psdm.5` | 0 |
| `psdm.6` | 0 |
| `psdm.6a` | 0 |
| `psdm_OFFGRID` | 0 |
| `psdm_angle` | 0 |
| `pwbm_OFFGRID` | 0 |
| `pwbm_angle` | 0 |
| `pwde.1` | 0 |
| `pwde.2` | 0 |
| `pwde_OFFGRID` | 0 |
| `pwde_angle` | 0 |
| `pwell_rs_OFFGRID` | 0 |
| `pwell_rs_angle` | 0 |
| `rdl.1` | 0 |
| `rdl.2` | 0 |
| `rpm.1a` | 0 |
| `rpm.2` | 0 |
| `rpm_OFFGRID` | 0 |
| `rpm_angle` | 0 |
| `tap_OFFGRID` | 0 |
| `tap_angle` | 0 |
| `thkox.1` | 0 |
| `thkox.2` | 0 |
| `tunm.1` | 0 |
| `tunm.2` | 0 |
| `tunm_OFFGRID` | 0 |
| `tunm_angle` | 0 |
| `uhvi_OFFGRID` | 0 |
| `uhvi_angle` | 0 |
| `urpm.1a` | 0 |
| `urpm.2` | 0 |
| `vhvi_OFFGRID` | 0 |
| `vhvi_angle` | 0 |
| `via.1a` | 0 |
| `via.1a_a` | 0 |
| `via.1a_b` | 0 |
| `via.2` | 0 |
| `via.3` | 0 |
| `via.3_a` | 0 |
| `via.3_b` | 0 |
| `via.4a` | 0 |
| `via.4a_a` | 0 |
| `via.5a` | 0 |
| `via2.1a` | 0 |
| `via2.1a_a` | 0 |
| `via2.1a_b` | 0 |
| `via2.2` | 0 |
| `via2.3` | 0 |
| `via2.3_a` | 0 |
| `via2.3_b` | 0 |
| `via2.4` | 0 |
| `via2.4_a` | 0 |
| `via2.5` | 0 |
| `via2_OFFGRID` | 0 |
| `via2_angle` | 0 |
| `via3.1` | 0 |
| `via3.1_a` | 0 |
| `via3.1_b` | 0 |
| `via3.2` | 0 |
| `via3.4` | 0 |
| `via3.4_a` | 0 |
| `via3.5` | 0 |
| `via3_OFFGRID` | 0 |
| `via3_angle` | 0 |
| `via4.1` | 0 |
| `via4.1_a` | 0 |
| `via4.1_b` | 0 |
| `via4.2` | 0 |
| `via4.3` | 0 |
| `via4.3_a` | 0 |
| `via4.3_b` | 0 |
| `via4.4` | 0 |
| `via4.4_a` | 0 |
| `via4_OFFGRID` | 0 |
| `via4_angle` | 0 |
| `via_OFFGRID` | 0 |
| `via_angle` | 0 |
| `vpp_OFFGRID` | 0 |
| `vpp_angle` | 0 |
