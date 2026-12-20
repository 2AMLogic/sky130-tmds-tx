# sim-harness-core

The generic ~40% of an analog canary's `sim/` harness — PDK resolution, the
classic five-corner MOS sweep, fragment-based ngspice deck composition, and
append-only evidence recording. Scaffolded by `everyblock/scaffold.sh` into
`sim/harness/` for the `analog` and `mixed-signal` variants (block and chip
kind alike), so a new canary starts from working generic mechanics instead
of re-deriving the split between generic and block-specific by hand-reading
an existing canary's `sim/harness/` package end to end.

**Do not fork or vendor a sibling canary's harness wholesale.** Read one for
reference — `2AMLogic/gf180-sar-adc`'s `sim/harness/` is the implementation
this package was distilled from — but this package *is* the generic core
already extracted from that reading. Extend it in place per block; don't
re-derive it.

**Simulator entry point: `klt sim`.** This package is a library; nothing in
it launches ngspice. The scaffold's local executor — `harness/cli.py` with
its `list` / `run` / `selftest` subcommands, and `runner.run_point()` /
`run_grid()` — is retired. A grid is a `klt sim` request, submitted to the
batch fleet with `--wait-for-capacity` (never a hand-launched local loop),
and `--backend local` on a one-corner copy of the request is the debug
path. The returned report is what a record is rendered from, using the
helpers below. `sim/tmds_lane_pvt.py` is the worked example; the commands
are in `sim/README.md`.

## What's here

| Module | Generic core covers |
|---|---|
| `pdk.py` | PDK discovery: env var / `PDK_ROOT` / `sim/pdk.local.json` / `sim/pdk.json` / built-in search-root resolution order. PDK name, variant scheme, and model-file paths come from `sim/pdk.json` (block-authored config, not part of this package) rather than being hardcoded. |
| `corners.py` | The classic five MOS process corners (`tt`/`ff`/`ss`/`fs`/`sf`) as the default corner set, plus the PVT-grid arithmetic (`Corner`, `PvtPoint`, `build_grid`, `supply_points`, `resolve_corners`) and the `sabotage()` negative control. |
| `toolchain.py` | Toolchain pin/drift checking against `sim/toolchain.json` (PDK version, ngspice floor, Python floor). Fully generic already — no block-specific content. |
| `testbench.py` | The `tb.json` manifest schema: netlist-fragment discipline (forbidden directives and reserved PVT parameter names the harness owns), `checks` validation, `netlist_provenance` semantics. Fully generic already. |
| `runner.py` | `compose_deck()` — assembles one complete ngspice deck from a testbench fragment, the resolved PDK's models, and one PVT point's corner sections. `PointResult` — the per-point result record `report.py` summarises. Composition only: nothing here runs the deck. |
| `evidence.py` | `BaseExtensions` — an open, unstructured evidence-record extension slot (`extra` dict + `notes`), so a fresh block has a working evidence path before it has ratified its own schema. |
| `report.py` | Record-id minting (`<YYYYMMDD>-<HHMMSS>-<short-sha>`) and exclusive reservation of the record's `corners/<record-id>/` evidence bundle (raw per-point logs and composed decks, `INCOMPLETE` until the record is written), grid summaries, per-axis sensitivity, spec-check evaluation, and an append-only Markdown writer. |
| `strict_json.py` | The `object_pairs_hook` both file loaders (`tb.json`, `toolchain.json`) decode through, refusing an object that declares the same key twice — the stdlib decoder would otherwise silently keep only the last value. Fully generic already — no block-specific content. |

Every module's docstring opens with a `GENERIC CORE` paragraph (what it is
safe to use unmodified) and, where one exists, an `EXTENSION POINT`
paragraph (what a block is expected to add, and how). Read those before
editing — they say which changes belong in *this* package versus which
belong in a block-specific replacement or subclass.

## Extension points — what a block layers on top

This core deliberately does not know:

- **This PDK's device model section names**, beyond the assumption that a
  `tt`/`ff`/`ss`/`fs`/`sf` sweep is the useful default (`corners.py`). Most
  open PDKs' ngspice model libraries use exactly these section names for the
  MOS family; if this PDK's do not, edit the `sections` tuples on
  `corners.CORNERS`' built-in entries — that is the one PDK-specific edit
  most blocks need before their first run.
- **Block-specific corners.** A capacitor-dominated block (e.g. a SAR ADC's
  CDAC) or a resistor/BJT-dominated one (e.g. a bandgap) needs corners this
  core does not define. Call `corners.register_corner()` /
  `register_corner_set()` to add them without editing the built-in set.
- **Block-specific evidence-schema fields.** Once a block has ratified its
  own evidence convention (which fields every record must carry — FFT
  metadata, linearity methodology, Monte Carlo convention, whatever this
  block's spec doc names), replace `evidence.BaseExtensions` with a subclass
  or a fresh dataclass carrying named, *validated* fields instead of routing
  everything through the generic `extra` bag. See
  `2AMLogic/gf180-sar-adc`'s `sim/harness/evidence.py` for a worked example:
  five named extension groups, each with its own required-field and
  allowed-value validation.
- **Block-specific netlist injection ahead of the testbench.** A block
  needing PDK-variant-bound subckt aliases (the SAR-ADC reference's MIM
  capacitor wrapper is the worked example) passes an `extra_subckts`
  callable to `runner.compose_deck()` rather than editing `compose_deck()`
  itself.
- **A rendered Markdown record layout beyond the plain one in
  `report.render_markdown()`.** `report.build_record()` already returns
  everything a richer renderer needs (grid, summary, sensitivity,
  evidence, environment, and a `reconciliation` block comparing the
  requested PVT points with the supplied results); replace only the rendering function once a
  block's evidence convention wants a specific layout (a toolchain-drift
  banner, a rendered per-axis sensitivity table, etc.).

## Result reconciliation

`report.build_record()` requires a nonempty requested grid and exactly one
result per requested PVT point, matched on actual (process, temperature,
supply) identity rather than rounded artifact names. Missing, duplicate and
unexpected results, or an empty grid, give `status: "error"` (never `pass`)
with counts and samples under `record["reconciliation"]`; raw results,
error records and completed-point statistics are still recorded. Result
order does not matter.

`report.analyze_results()` is the one analysis behind a result set's
diagnostics and its record (`build_record()` runs exactly it): summary,
per-axis sensitivity, limit-check failures and the grid reconciliation. A
driver prints what it returns instead of repeating those calls, so its
terminal verdict and the saved record cannot disagree; an incomplete
reconciliation makes the record's status `error`, never `pass`.

## Configuration this core reads (block-authored, not shipped here)

- `sim/pdk.json` — required. `{"name": ..., "default_variant": ...,
  "model_lib": "path/relative/to/variant/dir", "design_include": "...",
  "search_roots": [...]}`. See `pdk.py`'s module docstring for the full
  shape. Discovered install dirs (env var, `PDK_ROOT`, `search_roots`) are
  anchored to an absolute, lexically normalized path (`os.path.abspath`; no
  symlink resolution) against the cwd at discovery time, so a relative root
  such as `PDK_ROOT=../pdks` keeps working when ngspice runs in its own
  workdir. The `.include`/`.lib` lines in the deck are always absolute.
- `sim/pdk.local.json` — optional, git-ignored, same shape, overrides
  `pdk.json` per-machine.
- `sim/toolchain.json` — optional. `{"pdk_version": "...",
  "ngspice_min_major": N, "python_min": "3.11"}`. Absent means "nothing
  pinned" (reported, not a failure), as does a file holding only
  `_`-prefixed commentary keys. Present keys are validated before any drift
  comparison: unknown non-`_` keys, a blank or non-string `pdk_version`, an
  `ngspice_min_major` that is not a positive integer (null, boolean,
  fractional all rejected) and a `python_min` that is not a dotted numeric
  version are a `PinsError` naming the file and field, raised by
  `toolchain.load_pins()` before any drift comparison. Mappings passed
  to `toolchain.check()`/`summary()` are validated the same way. A file that
  declares the same key twice — `_` commentary keys included — is likewise
  rejected at parse time, naming the file and the duplicate key
  (see `strict_json.py`).
- `sim/<experiment-slug>/testbench/tb.json` — one per experiment. See
  `testbench.py`'s module docstring for the manifest schema.

  Numeric fields are validated when the manifest loads, with errors naming
  the field: `nominal_supply_v` must be a finite number > 0;
  `supply_tolerance` a finite fraction with 0 <= tol < 1; `temperatures_c` a
  non-empty array of finite numbers; every `checks` limit (`min`, `max`,
  `*_spread_pct`, `*_spread_pct_by_axis` values) a finite number. Booleans,
  strings, `NaN` and `Infinity` are rejected.
  A `tb.json` that declares the same key twice — at the top level, in a
  `checks` entry or inside a `*_by_axis` map, even when both values are
  identical — is rejected when the manifest is parsed, naming the file and
  the duplicate key (see `strict_json.py`); the decoder would otherwise
  silently keep only the last value.

  `analyses` (default `["op"]` when omitted) must be a non-empty array and
  `options` (default none) an array, each of non-blank strings; a bare
  string, object, `null`, non-string or blank entry is rejected at load,
  naming the manifest, field and entry index, before any simulator launch.
  Entries are full ngspice command / option text (e.g. `"tran 1n 100n"`);
  there is no command allowlist.

  Top-level keys are a closed set (`testbench.MANIFEST_KEYS`): an unknown
  key (`temperaturs_c`, `chekcs`, `corner`, ...) is rejected at load, naming
  the manifest, the unknown fields and the supported keys, so a typo cannot
  silently fall back to a default. Block-specific data goes in the `evidence`
  block (`evidence.from_manifest`); a block that deliberately reads extra
  top-level keys passes `testbench.load(dir, extra_keys=("my_key",))`.

  The netlist fragment keeps its own `.param` support under a **scope
  rule** (product#287): a *top-level* assignment to one of the three
  harness-owned names (`vdd_val` / `vdd_nom` / `temp_c` — any letter case,
  several assignments per directive, split across `+` continuation lines)
  is rejected when the manifest loads, before anything is frozen,
  reserved or launched — and again at deck composition, so a hand-built
  Testbench cannot bypass it — naming the fragment path and line, because
  it competes with the definition the harness emits ahead of the fragment
  include and would make the recorded PVT tuple ambiguous. Everything else
  stays supported: ordinary custom parameters, expression or comment
  *uses* of the reserved names (`.param ratio='vdd_val/2'` reads the
  harness's value), and subcircuit-local parameters — a `.param` inside a
  `.subckt` ... `.ends` body, or on the `.subckt` line itself. Move an
  intended supply/temperature choice to `nominal_supply_v` /
  `supply_tolerance` / `temperatures_c`, whose manifest `params` collision
  check this extends.

  A corner-matrix manifest must also carry at least one executable limit in
  `checks`; omitted, empty and description-only checks are rejected at load
  time (before any simulator launch or evidence reservation). A
  measurement-only experiment declares `"evidence": {"record_kind":
  "characterization", "data_provenance": "..."}`; its successful report reads
  `CHARACTERIZED` (status `characterized`), never "all spec checks satisfied".

## Running a simulation

The harness does not run one. A grid is a `klt sim` request, and the
commands are in `sim/README.md` (`tmds-lane-pvt`):

```
klt sim <request.json> --backend batch --wait-for-capacity 600   # a grid: the batch fleet
klt sim <one-corner-request.json> --backend local                # one debug corner
```

`sim/tmds_lane_pvt.py` is the worked example. `write` generates the
stimulus and the request documents; `submit` reserves
`corners/<record-id>/` (`report.reserve_record_id()`), submits both grids
with `--wait-for-capacity 600 --require-pdk-match`, and keeps each request,
report and klt transcript in the bundle; `record` checks every report
against the expected grid and renders the Markdown record with the
submission-time revision, request hashes and circuit input hashes.

### Which corners a request uses

The request's `corners` block selects them: `process` (the `tt` / `ff` /
`ss` / `fs` / `sf` section names of `corners.py`'s built-in set),
`temperature_c`, and the swept `params`. For a driver that validates a
selection before building a request, `corners.parse_corner_list()` /
`select_corner_names()` / `resolve_corners()` turn corner and corner-set
names into `Corner` objects; an empty selection, or a name that is neither
a registered corner nor a registered corner set, is a
`corners.CornerSelectionError`, never a silent fallback to the default set.

### Toolchain pins

`toolchain.load_pins()` / `check()` / `summary()` compare the resolved PDK
version, the ngspice major version and the Python version against
`sim/toolchain.json`. Malformed pins raise `PinsError`; drift comes back as
`Drift` objects for the driver to refuse (`format_drifts()` renders them),
or to record verbatim through `summary(..., allowed=True)` when it
deliberately proceeds. A missing or comment-only pin file means "nothing
pinned" and is reported as such. `sim/tmds_lane_pvt.py` does not run this
check; its PDK pin is `--require-pdk-match` on `klt sim`.

### Recording a subset of the PVT matrix

The mandated matrix is at least three process corners at -40/27/125 C and
nominal supply +/-10 %, with every process/temperature/supply tuple present.
`report.matrix_conformance(tb, points)` reports whether a point set is that
matrix or a subset, naming the gaps. A driver records a subset only with a
written justification: the reason documents an intentional limitation and
does **not** turn the run into full-matrix evidence — the record still says
"Subset of the mandated PVT matrix" with its gaps, and evidence review
judges whether the reason is adequate. The check assumes one supply axis at
+/-10 %, so a two-rail grid such as this block's paired `VDD1V8` / `AVCC`
reads as a subset; `sim/tmds_lane_pvt.py` therefore checks its own 45-point
grid (`grid_errors`) instead.

A correction names the record it replaces through `supersedes`.
`report.record_exists(experiment_dir, record_id)` is the append-only
trail's check that the value names a finished `records/<record-id>.md` — a
netlist snapshot or `corners/<record-id>/` bundle alone does not count.
`tmds_lane_pvt.py submit <superseded-id>` refuses an unknown id.

### Where evidence lives

| Output | Location |
|---|---|
| Record | `sim/<slug>/records/<record-id>.md` — append-only; `report.write_record()` and `tmds_lane_pvt.py` create it exclusively and never overwrite |
| Netlist snapshot (`report.write_netlist_snapshot()`) | `sim/<slug>/netlist-snapshots/` |
| Evidence bundle | `sim/<slug>/corners/<record-id>/` — reserved by `report.reserve_record_id()` before anything is submitted, `INCOMPLETE` until `finalize_bundle()` |
| Lane workflow bundle contents | `run.json`, and per state `request.json`, `report.json`, `klt-stderr.txt`, `artifacts/` |

Record ids are `<YYYYMMDD>-<HHMMSS>-<short-git-sha>` (`format_record_id()`).
`reserve_record_id()` claims one by atomically creating its bundle
directory, so concurrent submissions never share a bundle. The harness
creates no scratch workspaces of its own: `klt` writes its artifacts where
the submitting command's `-o` names (`corners/<record-id>/<state>/artifacts/`
in the lane workflow).

**Frozen inputs (product#229).** `load()` reads `tb.json` and the netlist
fragment once; parsing, validation, the recorded `netlist_sha256` /
`manifest_sha256` and the `netlist-snapshots/<record-id>.spice` header and
body all derive from those captured bytes. A driver that composes decks
calls `freeze(tb, destination)` before composing any: it writes run-owned
copies (created exclusively, read-only where the platform allows) and every
deck composed afterwards `.include`s that absolute path, so editing
`testbench/` mid-run cannot mix circuit revisions into a grid or make a
record hash later bytes. Replaying a retained deck from a moved checkout
needs that path rewritten. Invalid manifests or fragments are rejected
inside `load()`, before a bundle or simulator exists.

**Corner-switching control.** The CLI's `selftest` — a normal grid against
a `corners.sabotage()` grid, failing unless the sabotaged grid's process
sensitivity collapsed — went with the CLI, and no klt-based negative control
replaces it in this repository yet; `corners.sabotage()` and
`report.axis_sensitivity()` remain for whoever writes one. Until then, the
evidence that process corners take effect is the per-corner spread in a
record's per-corner tables.

`harness/` needs no third-party dependencies — everything above is Python
standard library, so it runs the same way in a fresh agent container as on
a developer box, once `sim/pdk.json` points it at an installed PDK and
`klt` is on `PATH`.

## Why extend in place rather than fork this package per block

The five/eight-corner sweep, the deck-composition mechanics, the
toolchain-drift guard, and the append-only record writer are identical work
across every open-PDK analog canary this scaffold produces. A block that
forks this package and diverges immediately loses the ability to pull a
future core fix (a corrected `sabotage()` self-test, a `toolchain.py` bug
fix) without a manual merge. Extending through the documented extension
points — subclassing, registration functions, injected callables — keeps
that path open.

## Migration: per-point artifact filenames (product#218)

Per-point deck/log names are `<process>_<temp>c_<supply>v.{spice,log}`. The
supply used to be fixed at two decimals, so 1.801 V and 1.804 V both wrote
`tt_27c_1.80v.*` and overwrote each other. The supply now keeps at least two
decimals and as many more (up to six) as the value needs: `1.80`, `1.62`,
`1.98` are unchanged (the default grid's names and order are identical),
while `1.801` becomes `tt_27c_1.801v.*`. Only grids with sub-0.01 V supply
resolution see new filenames. Consumers that rebuild names by hand should
read `corner_id` (or the record's `deck`/`log` links) instead. Already
recorded artifacts are not renamed or rewritten. A grid in which two points
still share an id is rejected by `corners.check_unique_artifact_ids()`
(`DuplicateArtifactError`) before any deck is composed.
