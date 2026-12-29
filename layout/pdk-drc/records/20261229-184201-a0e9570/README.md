# PDK deck results for the routed digital layout

Both sky130A decks returned `clean` (klt exit 0) on
`layout/tmds_tx_digital.gds`. The earlier run measured the same six clear-area
ratios and exercised li1. This run supersedes its density verdict by showing
that all six rules fire. [Earlier record](../20261229-180206-0d7b293/README.md)

| Deck | Categories | Layout violations | Isolated control |
|---|---:|---:|---|
| `sky130A_mr.drc` | 261 | 0 | The only met1 pair has a 0.10 µm gap. The deck returned three markers across `m1.2` (spacing) and `m1.x` (floating metal). |
| `met_min_ca_density.lydrc` | 6 | 0 | Metal covers the entire fixture boundary on li1 and M1–M5. The deck fired each expected `.pd.1d` rule once. |

On the routed layout the density deck logged clear-area fractions of 0.7009
(li1), 0.7471 (M1), 0.9065 (M2), 0.9869 (M3), 0.9006 (M4) and 0.9011 (M5).
The minimum clear-area fraction is 0.40 for li1 through M4 and 0.24 for M5.
These are maximum metal-density rules. Minimum metal density remains a
chip-level check. The routed layout has zero findings to classify.

The runner at `a0e9570` used open_pdks `f6eeac7d`, pinned klt
`a798840b` and standalone KLayout 0.30.12. The pinned klt records a
version warning because its KLayout module is 0.30.14. The full input,
deck, fixture and rule-manifest hashes accompany the deck switches and
per-rule counts. [Run summary](summary.json)

The two klt reports carry the coverage assertions and control results.
Replaying each with `klt drc --check … --rerun` returned `match`. The
fixture GDS files and the layout's report databases and logs (under `mr/`
and `density/`) accompany the reports. [Manufacturing report](mr.json) ·
[Density report](density.json)

To repeat the run from the repository root with this sky130A installation,
set `PDK_ROOT` to its parent directory and use a fresh output directory.

```bash
export KLT="uvx --from $(jq -r .klt_install layout/toolchain.json) klt"
record="$(date -u +%Y%m%d-%H%M%S)-$(git rev-parse --short HEAD)"
python3 -I flow/run_pdk_drc.py "layout/pdk-drc/records/$record"
```
