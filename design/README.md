# design

Analog-partition design sources: xschem schematics and the SPICE netlists
derived from them with `klt netlist` (never raw `xschem`). The 8b/10b encoder
and the 10:1 serializer are the digital partition and live under `rtl/`.

**Status: schematic level, simulated across the 45-corner PVT matrix** (no
layout, no parasitics, no mismatch). Evidence: the records under
`sim/tmds-lane-pvt/records/` (`design/tmds_lane` into the DVI sink
termination). Sizing is provisional until `spec/` is ratified (issue #1): the
numbers here are the as-simulated values.

## Cells

| Cell | Contents |
|---|---|
| `tmds_lane/tmds_lane` | one TMDS lane: `mux21_en` ×2 (the final 2:1 serializer stage, one per line), `tmds_out` (the open-drain driver), the `ENB` inverter |
| `tmds_lane/mux21_en` | balanced 2:1 transmission-gate mux with output enable: `Y = EN ? (CLK ? A : B) : 0`; both data paths are one identical gate wide |
| `tmds_out/tmds_out` | two open-drain legs: a `nfet_g5v0d10v5` output NFET (the only device on the pad) over a `nfet_01v8` tail-current mirror device |
| `bias_tail/bias_tail` | tail-current bias: a diode-connected `nfet_01v8` fed by the external reference current; shared by the lanes of a macro through `VBIAS` |

Pin contract of `tmds_lane D0 D0B D1 D1B CLK CLKB EN VBIAS OUTP OUTN VDD1V8 VSS`:

| Pin | Domain / meaning |
|---|---|
| `D0`, `D0B`, `D1`, `D1B` | 1.8 V CMOS, half-rate bits with complements: `D0` is the even bit of a half cycle, `D1` the odd bit |
| `CLK`, `CLKB` | 1.8 V CMOS, half-rate clock and complement; `CLK` high selects `D0`, low selects `D1`. Both are pins so the two selections see the same delay (a locally generated `CLKB` would skew them) |
| `EN` | 1.8 V CMOS, active high. Low turns both output gates off (`OUTP`, `OUTN` high) and stops the tail current |
| `VBIAS` | bias input: the reference current is injected here and mirrored ×17 into each leg |
| `OUTP`, `OUTN` | open-drain pad nodes. Bit 1 leaves `OUTP` high and sinks the tail current from `OUTN`; the sink's 50 Ω pull-ups to `AVCC` set the levels |
| `VDD1V8`, `VSS` | 1.8 V core rail (1.62–1.98 V) and ground |

The serializer hands bits over with a DDR timing: `D0` is launched at each
falling `CLK` edge and `D1` at each rising edge, one flop clk-to-q after the
edge, so each is stable a full UI before the mux selects it and changes only
after the mux has released it. The testbench stimulus models exactly that.

## Topology and why

Each line is a **current sink with a switched tail current**: a 5 V-class
`nfet_g5v0d10v5` output NFET pulls the pad down, and the current is set by a
thin-oxide mirror device *below* it, never by the output NFET's own I–V (that
would swing ±30 % over PVT). At the nominal 0.5 mA reference each leg sinks
about 9–10 mA, which the 50 Ω sink termination turns into a 450–500 mV
single-ended swing (0.9–1.0 V differential, peak to peak).

Device choices (all values as simulated):

| Part | Device | Size |
|---|---|---|
| Output NFET `MOP`, `MON` | `nfet_g5v0d10v5` | W 180 µm × 6 fingers, ×2 in parallel = 360 µm, L 0.5 µm |
| Tail current sources `MTP`, `MTN` | `nfet_01v8` | W 20 µm × 2 fingers, ×85 = 1700 µm, L 0.5 µm |
| Reference `MREF` | `nfet_01v8` | W 20 µm × 2 fingers, ×5 = 100 µm, L 0.5 µm |
| Mux data gates `MN_T1/2`, `MP_T1/2` | `nfet_01v8` / `pfet_01v8` | 20 µm / 40 µm, L 0.15 µm |
| Enable gate `MN_T3`, `MP_T3` | `nfet_01v8` / `pfet_01v8` | 60 µm / 120 µm, L 0.15 µm |
| Disable pull-down `MN_PD`, `ENB` inverter | `nfet_01v8` / `pfet_01v8` | 20 µm / 40 µm, L 0.15 µm |

1. **Thick-oxide NMOS only at the pad, source kept low.** `OUTP`/`OUTN`
   idle at `AVCC` (up to 3.465 V) and swing down by the tail current into
   50 Ω, above what any `*_01v8` device tolerates. The 5 V device is the
   sky130 thick-oxide family; no thin-oxide terminal connects to the pad.
   `nfet_g5v0d10v5` is a substrate device, so its source must stay near
   ground or its source-well junction forward biases in silicon. The compact
   model carries no forward body-diode current (a probe with the source at
   1 V shows picoamperes), so a simulation cannot catch that fault by itself;
   the design therefore keeps the leg node (`tp`, `tn`) below 0.5 V by sizing
   and the records carry the source-bulk voltage of every thick-oxide device
   as a third SOA quantity. This is also why the output NFET is not used as a
   source-coupled pair: with 1.8 V gate drive its common source would float
   to ~0.9 V in the fast corner.
2. **The tail current is mirrored, not resistor-programmed.** The five sky130
   process sections all load the typical resistor parameters, so a resistor
   bias would have an uncovered sheet-resistance spread; a current mirror
   tracks only its ratio. The reference is an ideal current source in the
   testbench, standing in for the system bias generator (the
   `sky130-bandgap` sibling); `VBIAS` is shared by the lanes of a macro.
3. **Transmission-gate 2:1 mux.** A clocked-inverter mux was built first and
   simulated: its deselected stacks leave intermediate nodes floating, and
   the clock feedthrough through the clock devices bootstrapped them 0.3–0.5 V
   above the rail, putting 2.03 V across thin-oxide devices. A transmission
   gate has no floating node (every node is driven by a data input or by the
   other gate), and the enable gate at its output keeps the disable state
   defined: `Y` is pulled to 0 by `MN_PD` while the enable gate is off.
4. **Enable.** `EN` low turns the enable gates off in both muxes, so both
   thick-oxide gates fall to 0 V, both lines go high (the sink pull-ups hold
   them at `AVCC`) and the tail nodes collapse to 0 V: no tail current flows.
   The reference current keeps flowing through `VBIAS`; its enable belongs to
   the reference generator.

In the sky130 device models `W` is the total width of all fingers and `nf`
only splits it (a finger count never multiplies the current); only `mult`
does. Sizing above is written that way.

## What the 45-corner grid shows (record `20261220-085405-dca4619`)

`sim/tmds-lane-pvt/records/20261220-085405-dca4619.md`, two `klt sim` batch
jobs, 45 corners each, deterministic. **Status FAIL: the first-pass design
meets its swing, rise-time and eye targets everywhere and misses four
things, listed here as open work rather than tuned away.**

| Figure | Result over 45 corners | Working target | Verdict |
|---|---|---|---|
| Differential swing, peak to peak | 0.845 – 0.938 V | 0.8 – 1.2 V | pass 45/45 |
| OUTP/OUTN rise time, 20 %-80 % | 174 – 203 ps | 75 – 539 ps | pass 45/45 |
| OUTP/OUTN fall time, 20 %-80 % | 68 – 145 ps | 75 – 539 ps | 68–73 ps in 4 fast, high-supply corners: too fast |
| Intra-pair skew | −217 … +217 ps | within ±202 ps | ss, −40 °C, 1.62 V misses by 7 %; all others within |
| Eye height / width (PRBS7 fold) | 0.78 – 0.86 V / 1346 ps | no target | open to 99 % of the UI |
| Thick-oxide V_DS / V_GD / V_GS | 3.5 / 3.47 / 1.4 V | 10.5 / 5.5 / 5.5 V | pass |
| Thick-oxide source-bulk | up to 0.815 V | ≤ 0.5 V (design rule) | 28 of 45 corners over |
| Thin-oxide V_DS / V_GD / V_GS | up to 2.052 V | ≤ 1.98 V | transient overshoot of ≤ 72 mV at the 1.98 V corners |
| Active VDD1V8 current | ≤ 7 µA | — | the transmission-gate mux draws no DC current |
| Disabled | both lines at AVCC, ≤ 0.4 µA | — | pass |

1. **Source-bulk voltage of the output NFET (the important one).** The leg
   node sits at `V_G − V_GS(10 mA)`: about 0.2 V in the slow corner at 1.62 V,
   but 0.8 V where the gate drive is 1.98 V and the device is fast. In silicon
   that forward biases the source-well junction of the substrate device (the
   model does not show it, see item 1 under "Topology and why"). With a 1.8 V
   gate drive no single size fixes it: a narrower device lowers the node at
   high supply but cannot carry the tail current at 1.62 V in the slow corner.
   Closing it needs an isolated-well 5 V device or a different output stage;
   that is a decision record, not a sizing tweak.
2. **Thin-oxide overshoot.** Every 1.98 V corner sits exactly on the 1.98 V
   bound, so the check flags the rail itself plus capacitive undershoots of
   tens of millivolts on the `ENB` and enable-gate nodes (worst 2.052 V). The
   spec should state the transient allowance above the 1.98 V steady-state
   rating; a stronger `ENB` buffer and pull-down would shrink, not remove,
   the overshoot.
3. **Skew and minimum fall time** trade against each other through the gate
   drive: slowing it lengthens the fall in the fast corners (good for the
   75 ps floor) and widens the skew in the slow corner (bad). Both misses are
   small (7 % and 9 %); a predriver that shapes the gate edge, or a slightly
   larger pad capacitance budget, is the next thing to try.

## Regenerate the netlists

`klt netlist` only (never raw `xschem`); `PDK_ROOT` must point at the pinned
install (`sim/pdk.json`). Netlists are written with `--block` (an includable
`.subckt`); `--erc` fails on an undriven node or a shorted pin.

```console
export PDK_ROOT=$HOME/.ciel PDK=sky130A
for c in bias_tail/bias_tail mux21_en/mux21_en tmds_out/tmds_out tmds_lane/tmds_lane; do
  klt netlist design/$c.sch -o design/$c.spice --rcfile design/xschemrc --block --erc \
    --relative-paths --pdk sky130A --backend local
done
```

`tmds_lane.spice` carries the definitions of the cells it instantiates, so a
testbench includes that one file (plus `bias_tail.spice`). Freshness of one
netlist: the same command with `--check` (exit 0 `match`, 3 `drifted`).

Unresolved symbols make xschem emit auto-named nets (`net1`, ...) without an
error: grep a regenerated netlist for `net[0-9]`; there must be none.
