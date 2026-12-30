# Divider characterization

Issue [#54](https://github.com/2AMLogic/sky130-tmds-tx/issues/54) compares a positive-edge dynamic divide-by-two with the data-lane library divider at 742.5 MHz. The results feed the [clock pulse-width decision](https://github.com/2AMLogic/sky130-tmds-tx/issues/27).

The [single-corner debug record](records/20261229-182642-535c731.md) covers SS, −40 °C and 1.60 V. Both circuits divide at 742.5 MHz. At 50% input duty the dynamic output measures 50.88% duty and the library output 43.44%. The G45 fleet run is pending.

## Bench conditions

- **Reference circuit.** In data lane 1, `u_ser_1/_47_` is a `dfxtp_1` with a `nor2_2` driving D. NOR input A is reset and B is Q. Both the reference and the custom divider instantiate the PDK's NOR cell with that pin order. The clock lane uses a different NOR. The SPICE definitions come from `libs.ref/sky130_fd_sc_hd/spice/sky130_fd_sc_hd.spice` in the pinned sky130A install. [As-built Verilog](../../layout/tmds_tx_digital.asbuilt.v) · [PDK pin](../toolchain.json)
- **Dynamic circuit.** The master transmission gate samples D while CLK is low. Its inverter drives the slave transmission gate while CLK is high. The output inverter restores Q and drives the load. An on-chip inverter generates the complementary clock. Each isolated gate input stores its state on MOS capacitance. Reset forces D low through the feedback gate and takes effect on a clock edge. This experiment characterizes running division. [Transistor netlist](body.spice)
- **Clock source.** Both candidates see the same ideal voltage ramp directly at CLK, with 0 Ω series impedance to hold slew constant as the input capacitance changes. Swing is 0 V to the swept core supply per spec C5. The 185 ps rise and 105 ps fall (full swing) approximate the slow library leaf driver. Its load is 11.889760 fF (`clknet_1_1__leaf_clk_bit` wire) plus two `dfxtp_1.CLK` pins at 1.500 fF each. At the 79.3701 ps input-transition table row, linear interpolation to that load between 6.050 and 21.045 fF gives about 111 and 63 ps for `buf_4` rise and fall (20–80%). The table row approximates the preceding `buf_4` stage, which drives 3.616075 fF of wire and two 2.223 fF inputs. The bench holds the resulting pin slews fixed across corners. Pin duty is set at the 50% crossings. This comparison has no clock-tree delay or jitter model. Library values are from `sky130_fd_sc_hd__ss_n40C_1v60.lib`. [SPEF](../../layout/tmds_tx_digital.spef) · [Clock contract](../../spec/target-spec.md#26-clock-interface)
- **Output load.** `clk_half_1` drives the clock-tree root `buf_4.A` and the divider's own NOR feedback pin. Its SPEF `*D_NET` is 9.573469 fF, excluding pin capacitance. Add 2.400 fF for the root input (`sky130_fd_sc_hd__tt_025C_1v80.lib`) for a fixed 11.973469 fF to ground at each Q. The NOR input loads each Q through its transistors. This represents the digital partition up to its output port. [SPEF](../../layout/tmds_tx_digital.spef) · [As-built Verilog](../../layout/tmds_tx_digital.asbuilt.v)
- **Coverage.** The grid sweeps tt/ff/ss/fs/sf, −40/27/125 °C and 1.62/1.80/1.98 V. AVCC has no connection to either divider. The SS, −40 °C, 1.60 V STA point is reported separately. Each physical corner runs all clock settings for both circuits in one transient, with a fresh two-clock reset for each setting. Output levels follow C5 at the center of each output lobe. The record gives the period criterion, observation window, frequency and pulse-width resolution, and power boundary. It measures schematic behavior at specified pin slews and load. The routed design's Liberty pulse-width and setup checks remain separate evidence. [Spec §1.2](../../spec/target-spec.md) · [Recorded STA](../../flow/reports/sta.json)

## Running and reproducing a record

On a host runtime with the `batch-runner-submit` profile, run the following from the repository root. The `KLT` setting selects the revision recorded in the archived slow-corner probe. It supports both crossing measurements and the worker PDK check.

```sh
export KLT='uvx --from git+https://github.com/2AMLogic/klayout-tools@184df3681f979c7ec1bf0d2303cb6098a04ad8d1 klt'
python3 sim/divider_pvt.py submit
```

The driver reserves an append-only bundle, runs `klt sim --backend batch --wait-for-capacity 600 --require-pdk-match` for each nine-corner process group and the extra point, then writes the record. The PDK must match `sim/toolchain.json`.

`python3 sim/divider_pvt.py resume <id>` retries unfinished groups. Each attempt retains its transcript. `python3 sim/divider_pvt.py record <id>` generates the record from completed reports alone. `python3 sim/divider_pvt.py render <id>` prints it again from the archived bundle, including after completion. Use the driver revision in the record. The bundle contains both the clock stimulus and the relative-path requests used for the run.

For a single-corner debug run, `python3 sim/divider_pvt.py probe` runs the extra slow point through `klt sim --backend local`. Its record identifies the backend and coverage. A full record requires all 46 fleet points, complete crossing lists, the requested input clock at every setting, and matching circuit inputs and PDK.
