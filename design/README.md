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

The serializer hands bits over as `rtl/tmds_serializer.v` implements it: a
single register stage on the rising edge of `clk_half` updates both `ser[0]`
(`D0`) and `ser[1]` (`D1`), so **both** pins change one flop clk-to-q after each
rising `CLK` edge. `D1` therefore settles while the mux has it deselected, but
`D0` changes just after the mux has selected it, so the first part of each `D0`
bit is the previous value's tail. There is no retiming stage between the pins
and the mux, so the lane sees this directly. The testbench stimulus
(`sim/tmds_lane_pvt.py: launch_changes`, 150 ps clk-to-q) models exactly that,
and a regression (`sim/tests/test_tmds_lane_pvt.py`) ties it to the RTL. A
falling-edge launch of `D0` (or a negative-edge retime) would remove the
effect, but it is a design change tracked on #3, not assumed here.

## Topology and why

Each line is a **current sink with a switched tail current**: a 5 V-class
`nfet_g5v0d10v5` output NFET pulls the pad down, and the current is set by a
thin-oxide mirror device *below* it, never by the output NFET's own I–V (that
would swing ±30 % over PVT). With a 0.5 mA reference at TT, 27 °C and 1.80/3.30 V, the selected
leg sinks 8.282 mA during a fixed bit. That gives a 414 mV drop across 50 Ω.
The AVCC current averaged over the corrected PRBS window is 8.210 mA. The fixed-bit
result is 1.718 mA below the 10–12 mA nominal target in issue #3.

Device choices (all values as simulated):

| Part | Device | Size |
|---|---|---|
| Output NFET `MOP`, `MON` | `nfet_g5v0d10v5` | W 180 µm × 6 fingers, ×2 in parallel = 360 µm, L 0.5 µm |
| Tail current sources `MTP`, `MTN` | `nfet_01v8` | W 20 µm × 2 fingers, ×85 = 1700 µm, L 0.5 µm |
| Reference `MREF` | `nfet_01v8` | W 20 µm × 2 fingers, ×5 = 100 µm, L 0.5 µm |
| Mux data gates `MN_T1/2`, `MP_T1/2` | `nfet_01v8` / `pfet_01v8` | 20 µm / 40 µm, L 0.15 µm |
| Enable gate `MN_T3`, `MP_T3` | `nfet_01v8` / `pfet_01v8` | 60 µm / 120 µm, L 0.15 µm |
| Disable pull-down `MN_PD`, `ENB` inverter | `nfet_01v8` / `pfet_01v8` | 20 µm / 40 µm, L 0.15 µm |

1. **Thick-oxide NMOS at the pad.** Only `nfet_g5v0d10v5` drains connect to
   OUTP and OUTN, which can reach 3.465 V. Their p-bodies are at VSS.
   Raising a source above VSS reverse-biases its junction. The PDK gives
   signed model ranges of 0 to 11 V for VDS, 0 to 5.5 V for VGS, and −5.5 to
   0 V for VBS = V(body) − V(source). The requests check both signed VBS
   extrema and retain the issue's separate peak-magnitude limits of 10.5 V
   for DS and 5.5 V for GS and GD.
   [SkyWater device details](https://skywater-pdk.readthedocs.io/en/main/rules/device-details.html#v-10-5v-nmos-fet).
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

## Measurements and open items on #3

Both corrected batch jobs completed all 45 physical corners (45 active and 45
disabled). The complete [FAIL record](../sim/tmds-lane-pvt/records/20261220-095727-a4cb028.md)
contains the per-device results and 692 active + 720 disabled measurement-limit
violations. The [swing and timing interpretation addendum](../sim/tmds-lane-pvt/records/20261220-102323-8639f73.md)
qualifies the excursion screen and documents the settled-level shortfall.

| Measurement | Evidence | Working target |
|---|---|---|
| Differential transient excursion | 0.859–0.944 Vpp across 45 corners, using whole-transient extrema including overshoot/undershoot. All 45 pass this screen. | Settled swing remains open |
| Settled terminated swing | The Judge's FS, −40 °C, 1.62/3.135 V fixed-bit probes give ±0.38972 V differential (0.77943 Vpp), below target. | 0.8–1.2 Vpp differential, 0.4–0.6 V single-ended |
| Differential rise / fall | 87.14–271.96 / 86.96–272.14 ps, using whole-transient min/max of OUTP − OUTN as the 20/80 % references. | 75–538.72 ps |
| Intra-pair skew | −220.17 and +220.17 ps at SS, −40 °C, low supply, using each pin's whole-transient min/max midpoint. Both exceed the bound. | ±202.02 ps |
| Eye height / width | 0.780–0.863 V / 1.202–1.209 ns over the corrected PRBS fold | Diagnostic in this run; proposed E7 defines UI-centre height and 0 V width |
| Nominal sink current | 8.282 mA with a fixed bit and 8.210 mA averaged over PRBS | 10–12 mA nominal |
| Thick-oxide peak DS / GD / GS | At most 3.505 / 3.473 / 1.401 V across both corrected grids | 10.5 / 5.5 / 5.5 V |
| Output NFET body bias | Active extrema −0.81519 to +0.01754 V; disabled extrema −0.000193 to +0.000135 V. Both output NFETs exceed the upper limit at every corner in each state. | Published model range −5.5 ≤ VBS ≤ 0 V |
| Thin-oxide peak voltage | 2.052 V active and 2.054 V disabled, including both bit polarities over the 60 ns shutdown window. | ≤ 1.98 V |

The original 28 source-bulk flags came from applying a 0.5 V ceiling to the
absolute voltage. At the largest flagged value the source is above its body.
The corrected signed VBS results establish excursions beyond the published
upper bound (+17.5 mV: the tail node rings that far below ground when the
output device switches off). The [output-stage comparison study](../sim/tmds-outstage-study/README.md)
simulated the 28 corners for an isolated-well what-if and three other
topologies without changing anything here; its ranked decision is on #3.

The settled swing, nominal-current shortfall, skew, thin-oxide stress and
signed body-bias violations remain open on #3. The full-grid simulations are
complete. The [proposed specification](../spec/target-spec.md#32-swing-high-level-and-common-mode-e2-e3)
formalizes the settled-level swing and per-transition timing definitions.
Those measurements remain part of #3.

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
