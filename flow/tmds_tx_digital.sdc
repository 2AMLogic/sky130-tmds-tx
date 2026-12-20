# tmds_tx_digital.sdc -- constraints of record for flow/request-sta-tmds_tx_digital.json (issue #5).
#
# `klt sta`'s sdc_check compares this file against the request; the request is the
# only constraint source (this SDC is never executed) and its selectors are the ones
# compared verbatim. `klt sta` rejects a _comment key in the request, so the notes on
# what the request means live here and in flow/README.md.
#
# What sdc_check manages to compare: the clocks, the multicycle paths and the I/O lines
# of scalar ports. The 76 bus-bit lines ([get_ports data_0[3]] and the like) come back
# `unchecked`, because klt's reader stops at the first "]" (klayout-tools#10037).
# flow/check_reports.py asserts that exactly the bus-bit lines are unchecked, so a
# scalar line dropping out of the comparison is caught rather than read as a match.
#
# Clocks. Periods are ratio-exact at the 720p60 operating point: clk_bit = 1/742.5 MHz,
# clk_pix = 10 x clk_bit, edge-aligned. clk_pix is the primary clock, so every I/O
# budget below is referenced to it.
create_clock -name clk_pix -period 13.4680134680 [get_ports clk_pix]
create_clock -name clk_bit -period 1.3468013468 [get_ports clk_bit]
#
# Generated clocks. Each serializer derives clk_half_x on its divide-by-two flip-flop
# output. OpenSTA numbers source-clock edges from 1 (edge 1 is the first rising edge,
# at time 0), so -edges {3 5 7} gives rising at T, falling at 2T, next rising at 3T:
# the reset-defined phase of rtl/tmds_tx_digital.v, one bit period after the clk_pix
# edge. The same pins with -edges {2 4 6} would rise at T/2, and -divide_by 2 would be
# the coincident-edge variant that is outside the RTL's reset contract.
# klt names them klt_gen_clk_0..3 in this order. create_generated_clock and
# set_propagated_clock are outside sdc_check's checked subset (reported under
# unchecked); everything else below is compared.
create_generated_clock -name clk_half_0 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_0/_47_/Q]
create_generated_clock -name clk_half_1 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_1/_47_/Q]
create_generated_clock -name clk_half_2 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_2/_47_/Q]
create_generated_clock -name clk_half_clk -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_clk/_47_/Q]
set_propagated_clock [all_clocks]
#
# Input budgets. Flow assumptions, not ratified spec: the integrator's pixel source is
# clk_pix-domain logic that presents data_*/ctrl_*/de_* 2.0 ns after the clk_pix edge,
# and rst comes from a clk_pix-domain register (rtl/README.md's release rule) 0.5 ns
# after the edge. A single value per port (min = max) is deliberate: nothing here
# knows the source's clock latency, so a separate early-arrival figure would only
# measure an assumption against the block's own clk_pix tree.
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[2]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[2]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[3]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[3]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[4]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[4]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[5]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[5]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[6]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[6]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_0[7]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_0[7]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_0[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_0[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_0[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_0[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports de_0]
set_input_delay -clock clk_pix -max 2.0 [get_ports de_0]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[2]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[2]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[3]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[3]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[4]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[4]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[5]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[5]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[6]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[6]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_1[7]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_1[7]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_1[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_1[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_1[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_1[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports de_1]
set_input_delay -clock clk_pix -max 2.0 [get_ports de_1]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[2]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[2]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[3]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[3]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[4]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[4]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[5]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[5]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[6]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[6]]
set_input_delay -clock clk_pix -min 2.0 [get_ports data_2[7]]
set_input_delay -clock clk_pix -max 2.0 [get_ports data_2[7]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_2[0]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_2[0]]
set_input_delay -clock clk_pix -min 2.0 [get_ports ctrl_2[1]]
set_input_delay -clock clk_pix -max 2.0 [get_ports ctrl_2[1]]
set_input_delay -clock clk_pix -min 2.0 [get_ports de_2]
set_input_delay -clock clk_pix -max 2.0 [get_ports de_2]
set_input_delay -clock clk_pix -min 0.5 [get_ports rst]
set_input_delay -clock clk_pix -max 0.5 [get_ports rst]
#
# Output budgets. Flow assumptions for the final 2:1 multiplexer of issue #3, which
# this block hands ser_x and clk_half_x to. Each ser bit is launched by a clk_half
# rising edge and must settle within 90 %% of its bit period (0.9 T = 1.212 ns), which
# is the tightest pair against clk_pix's edge: the word launched at 9 T is due at 10 T.
# Each clk_half output edge is allowed to lag its ideal time by up to half a bit.
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_0[0]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_0[0]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_0[1]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_0[1]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_1[0]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_1[0]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_1[1]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_1[1]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_2[0]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_2[0]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_2[1]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_2[1]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_clk[0]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_clk[0]]
set_output_delay -clock clk_pix -min 0.0 [get_ports ser_clk[1]]
set_output_delay -clock clk_pix -max 1.2121212121 [get_ports ser_clk[1]]
set_output_delay -clock clk_pix -min 0.0 [get_ports clk_half_0]
set_output_delay -clock clk_pix -max 0.6734006734 [get_ports clk_half_0]
set_output_delay -clock clk_pix -min 0.0 [get_ports clk_half_1]
set_output_delay -clock clk_pix -max 0.6734006734 [get_ports clk_half_1]
set_output_delay -clock clk_pix -min 0.0 [get_ports clk_half_2]
set_output_delay -clock clk_pix -max 0.6734006734 [get_ports clk_half_2]
set_output_delay -clock clk_pix -min 0.0 [get_ports clk_half_clk]
set_output_delay -clock clk_pix -max 0.6734006734 [get_ports clk_half_clk]
#
# Multicycle exceptions. Two entries, and neither changes a setup check: setup 1 is
# the default relationship on both. They exist because klt reports the worst setup and
# hold slack of exactly the selected paths, with and without the entry, per corner.
# hold 1 moves each selection's hold check back by one capture-clock period, so for
# both entries the "without" hold number is the check of record and the "with" one is
# the relaxed figure flow/check_reports.py ignores.
# (1) tmds -> sh, timed single-cycle: conservative, since the serializer really loads
#     sh on the second clk_half edge after the clk_pix edge. This is the committed
#     pixel-to-half-rate handoff measurement.
# (2) the divide-by-two registers' toggle loop (Q -> inverter -> own D), the only
#     path on the bit-rate clock: the committed 742.5 MHz measurement.
# The selectors are this synthesis's instance names, verified against the netlist by
# flow/run_flow.py before the request is run; a setup multiplier above 1 would loosen
# a real check, and run_flow.py refuses one.
set_multicycle_path 1 -setup -from [get_pins u_enc_*/_47?_] -to [get_pins u_ser_*/_5?_]
set_multicycle_path 1 -hold  -from [get_pins u_enc_*/_47?_] -to [get_pins u_ser_*/_5?_]
set_multicycle_path 1 -setup -from [get_pins u_ser_*/_47_] -to [get_pins u_ser_*/_47_]
set_multicycle_path 1 -hold  -from [get_pins u_ser_*/_47_] -to [get_pins u_ser_*/_47_]
