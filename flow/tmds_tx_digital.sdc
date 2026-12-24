# tmds_tx_digital.sdc -- constraints of record for flow/request-sta-tmds_tx_digital.json (issue #5).
#
# `klt sta`'s sdc_check compares this file against the request; the request is the
# only constraint source (this SDC is never executed) and its selectors are the ones
# compared verbatim. `klt sta` rejects a _comment key in the request, so the notes on
# what the request means live here and in flow/README.md.
#
# What sdc_check compares: the clocks and every I/O line, bus bits included
# (klayout-tools#10037, closed in the pinned klt). Only the create_generated_clock
# and set_propagated_clock commands are outside its checked subset. flow/check_reports.py fails on any I/O line left unchecked, so a line
# dropping out of the comparison is caught rather than read as a match.
#
# Clocks. Periods are ratio-exact at the 720p60 operating point: clk_bit = 1/742.5 MHz,
# clk_pix = 10 x clk_bit, edge-aligned. clk_pix is the primary clock, so every I/O
# budget below is referenced to it.
create_clock -name clk_pix -period 13.4680134680 [get_ports clk_pix]
create_clock -name clk_bit -period 1.3468013468 [get_ports clk_bit]
#
# Generated clocks. Each serializer derives clk_half_x on the Q of div_q (u_ser_x/_51_),
# the register that repeats its divide-by-two toggle flop (spec/decision-records/0002). OpenSTA numbers source-clock edges from 1 (edge 1 is the first rising edge,
# at time 0), so -edges {3 5 7} gives rising at T, falling at 2T, next rising at 3T:
# the reset-defined phase of rtl/tmds_tx_digital.v, one bit period after the clk_pix
# edge. The same pins with -edges {2 4 6} would rise at T/2, and -divide_by 2 would be
# the coincident-edge variant that is outside the RTL's reset contract.
# klt names them klt_gen_clk_0..3 in this order. create_generated_clock and
# set_propagated_clock are outside sdc_check's checked subset (reported under
# unchecked); everything else below is compared.
create_generated_clock -name clk_half_0 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_0/_51_/Q]
create_generated_clock -name clk_half_1 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_1/_51_/Q]
create_generated_clock -name clk_half_2 -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_2/_51_/Q]
create_generated_clock -name clk_half_clk -source [get_ports clk_bit] -edges {3 5 7} [get_pins u_ser_clk/_51_/Q]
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
#
# Timing exceptions: none. Every path is timed at its default relationship, and the
# pixel-to-half-rate handoff and the divide-by-two loops are measured, after parasitics,
# through the request's report_instances: the worst path out of each of the thirty
# character bit registers is the handoff into its shift register, and the worst path into
# each divide-by-two register's D starts at the feedback register (div_fb_q) or at rst.
