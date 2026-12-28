# sim-harness-core

The part of the scaffolded analog `sim/` harness this block uses: PDK
discovery and append-only evidence-bundle bookkeeping. It was scaffolded by
`everyblock/scaffold.sh` and then trimmed to what `sim/tmds_lane_pvt.py`
calls; the removed `tb.json` workflow modules are in git history.

**Do not fork or vendor a sibling canary's harness wholesale.** Read one for
reference — `2AMLogic/gf180-sar-adc`'s `sim/harness/` is the implementation
this package was distilled from — but this package *is* the generic core
already extracted from that reading. Extend it in place per block; don't
re-derive it.

**Simulator entry point: `klt sim`.** This package is a library; nothing in
it launches ngspice. A grid is a `klt sim` request, submitted to the batch
fleet with `--wait-for-capacity` (never a hand-launched local loop).
`sim/tmds_lane_pvt.py` is the worked example; the commands, the corner matrix
and the record checks are in `sim/README.md`.

## What's here

| Module | Covers |
|---|---|
| `pdk.py` | PDK discovery: env var / `PDK_ROOT` / `sim/pdk.local.json` / `sim/pdk.json` / built-in search-root resolution order. |
| `report.py` | Git provenance, and record-id minting (`<YYYYMMDD>-<HHMMSS>-<short-sha>`) with exclusive reservation of the record's `corners/<record-id>/` evidence bundle. |

## PDK configuration

- `sim/pdk.json` — required. `{"name": ..., "default_variant": ...,
  "model_lib": "path/relative/to/variant/dir", "design_include": "...",
  "search_roots": [...]}`. See `pdk.py`'s module docstring for the full
  shape. Discovered install dirs are anchored to an absolute path against the
  cwd at discovery time.
- `sim/pdk.local.json` — optional, git-ignored, same shape, overrides
  `pdk.json` per-machine.

## Where evidence lives

| Output | Location |
|---|---|
| Record | `sim/<slug>/records/<record-id>.md` — append-only; `tmds_lane_pvt.py` creates it exclusively and never overwrites |
| Evidence bundle | `sim/<slug>/corners/<record-id>/` — reserved by `report.reserve_record_id()` before anything is submitted, `INCOMPLETE` until `report.finalize_bundle()` |

`reserve_record_id()` claims an id by atomically creating its bundle
directory, so concurrent submissions never share a bundle.
`report.mark_incomplete()` appends the reason a bundle never became a record.

The package needs only the Python standard library.
