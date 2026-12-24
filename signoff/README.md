# T1 signoff evidence

The block meets **5 of 22 T1 rows**. Digital items 1, 2, 3, 4 and 11 are
met. Digital item 5 grades `unmet / check_failed`. The remaining digital
rows and all eleven analog rows grade `unmet / no_evidence`. The machine
record is [verdict.json](verdict.json).

The manifest follows the proposed partition at the serializer's two-bit
handoff. The custom DDR multiplexer belongs to the analog partition even
though it shares the digital core rail. The target spec and the architecture
decision are both proposed. [Block manifest](block-manifest.json) ·
[DR-0001 §2](../spec/decision-records/0001-architecture-and-voltage-domains.md#2-the-partition-boundary) ·
[Target spec](../spec/target-spec.md)

| Digital item | Evidence and scope |
|---|---|
| 1. Design sources | The inventory binds the three RTL sources to the committed synthesized netlist using recorded digests. The derived digest comes from the [synthesis report](../flow/reports/synthesize.json). |
| 2. Layout | The stream attestation reads the committed GDS, checks its top cell and grid, and binds the same GDS digest as DRC and LVS. |
| 3. DRC | Zero violations under the curated sky130 deck. The claim quotes all 18 `layers_in_stream_without_rules`, 48 `rules_skipped` and 23 `deck_scope` entries beside the citation. The grader checks those lists against the [DRC report](../flow/reports/drc.json). |
| 4. LVS | The routed layout matches the as-built gate netlist, including power connectivity. |
| 5. Corner verification | The grader reads negative worst setup and hold slack across all six STA corners. The flow separately classifies required paths, assumed output budgets and functional don't-cares. Its one required-path failure is the reset removal of the divider's feedback registers at `ss_n40C_1v60`. [Timing record](../flow/README.md) |
| 11. Power delivery | Supply ERC, LVS power connectivity and the place-and-route PDN and tap-cell records jointly support the structural claim. |

## Reproduce the CI check

From the repository root, install the pinned grader in a Python environment
and run the same commands as the `flow-evidence` job. They need no PDK.

```sh
python3 -m pip install "$(jq -er .klt_install layout/toolchain.json)"
python3 -I signoff/check_verdict.py
python3 -I -m unittest discover -s signoff -v
```

The checker verifies the installed tool against the layout pin, renders the
manifest and compares the output byte for byte with the committed verdict.
Exit 0 from the grader means T1. Exit 3 requires a rendered below-T1 report.
Exits 1 and 2 fail the check. The negative control changes one digit of the
layout pin in a temporary manifest and requires the comparison to fail.

## Refresh after a flow run

When the inputs change, update the RTL inventory with the source digests
used for synthesis and the netlist digest recorded by that run. Review any
changed DRC coverage lists against the new report. Stage new evidence files
before grading so the grader can resolve their repository paths in Git.
Run from the repository root with the same pinned `klt` on `PATH`.

```sh
klt signoff --attest 1 --inventory signoff/rtl-inventory.json -o signoff/item1-digital.json
klt signoff --attest 2 --input layout/tmds_tx_digital.gds -o signoff/item2-digital.json
klt signoff --repin --manifest signoff/block-manifest.json
klt signoff --manifest signoff/block-manifest.json -o signoff/verdict.json
```

Review the re-pinned hashes and verdict changes together. The final command
currently writes the report and exits 3.
