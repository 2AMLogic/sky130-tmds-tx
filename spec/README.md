# spec

The target specification and its decision records. **Status: proposed, not
ratified.** Agents do not ratify their own spec. When a draft is ready, the
status flips to `Status: RATIFIED` and is pushed in the ratifying pull request
**before** the separate EE review and the separate market review are recorded
against that head; the operator then ratifies the reviewed head and it is
merged. Until then every figure under `spec/` is a target. A decision record
carries its own status line.

| File | What it is |
|---|---|
| [`target-spec.md`](target-spec.md) | every parameter as a row with its verification method, the PVT set it is graded over, and its provenance: the `README.md` target table, or proposed with its derivation. Also the operating conditions (the 45-point analog grid and the digital timing corners), the measurement definitions every testbench follows, the clock-interface comparison against `sky130-pll`, and the findings awaiting ratification |
| [`decision-records/0001-architecture-and-voltage-domains.md`](decision-records/0001-architecture-and-voltage-domains.md) | `DR-0001`: the two voltage domains and the partition between them; thin-oxide multiplexer and thick-oxide output stage; the safe-operating-area ceilings; the clock contract; the paired supply axis of the analog grid |
| [`decision-records/0002-divider-feedback-register.md`](decision-records/0002-divider-feedback-register.md) | `DR-0002`: the divide-by-two's feedback register, why `rtl/tmds_serializer.v` is an adapted copy, and why that register resets on `RESET_B`; amends the wording of spec row D6, changing no bound |
| [`decision-records/0003-grid-completeness-check.md`](decision-records/0003-grid-completeness-check.md) | `DR-0003`: what checks completeness of the analog grid today; wording only, no row or bound |
| [`../REUSE.md`](../REUSE.md) | what is pinned from the source block and at which commit, what was read and not imported, and what is rebuilt for sky130; the digests themselves are in `reuse.lock.json` |

## Convention

- **A row is a requirement, not a result.** Rows are graded by the testbench
  the row names; a miss is recorded as a miss. Once ratified, the parameter
  tables are the numbers engineering designs to, and changing one takes a new
  decision record, not an edit.
- **Provenance is stated per row.** A row either restates the `README.md`
  target table or says how its number was derived and marks itself proposed.
  Where two rows interact, the arithmetic is recorded as a finding.
- **Decision records** are `DR-NNNN`, numbered monotonically across the whole
  spec and drafted as `decision-records/NNNN-<slug>.md`. Each has a header
  (status, date, author, the rows it decides, what it supersedes), then
  Context, Decision, Alternatives considered, Consequences and Status notes.
- **A record is superseded, never deleted.** Its status becomes
  `Superseded by DR-NNNN` and the newer record says why.

## Siblings, by commit

`2AMLogic/gf180-tmds-tx`
`88355642da7f81456837d66e126772418f4397b6`; `2AMLogic/sky130-pll`
`0fc541bd5a0455ff3db9e08406bbf848a8613946`; `2AMLogic/sky130-adpll`
`7a2bb5b4121bdfff86ae0fb633181db6ad494abf`; `2AMLogic/sky130-io-ring`
`9f40317c57911a1264c4e3d18a9cd121dbb3ddc1`; `2AMLogic/sky130-lvds-tx`
`d8a54aa66c431f284021545462f084fbe3cd1b9c`; `2AMLogic/sky130-gate-driver`
`dd41249e9b4cb030871011b96135b634264abd67`; the full list, with what each
was read for, is in [`REUSE.md`](../REUSE.md). PDK revision read: sky130A as
built by open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`.
