read_lef /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/techlef/sky130_fd_sc_hd__nom.tlef
read_lef /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/lef/sky130_fd_sc_hd.lef
read_def /home/ubuntu/GitHub/sky130-tmds-tx/.loom/worktrees/pr-28/layout/tmds_tx_digital.def
read_liberty /home/ubuntu/.ciel/sky130A/libs.ref/sky130_fd_sc_hd/lib/sky130_fd_sc_hd__ss_100C_1v60.lib
set_cmd_units -time ns -capacitance pF
create_clock -name clk_pix -period 13.468013468 [get_ports clk_pix]
create_clock -name clk_bit -period 1.3468013468 [get_ports clk_bit]
set klt_gen_source_0 [get_ports -quiet [list clk_bit]]
if {[llength $klt_gen_source_0] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_source_0]
    puts [join [list generated_clock 0.source [list clk_bit matches $matches linked ports]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_pin_0 [get_pins -quiet [list u_ser_0/_51_/Q]]
if {[llength $klt_gen_pin_0] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_pin_0]
    puts [join [list generated_clock 0.pin [list u_ser_0/_51_/Q matches $matches linked pins]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_source_1 [get_ports -quiet [list clk_bit]]
if {[llength $klt_gen_source_1] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_source_1]
    puts [join [list generated_clock 1.source [list clk_bit matches $matches linked ports]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_pin_1 [get_pins -quiet [list u_ser_1/_51_/Q]]
if {[llength $klt_gen_pin_1] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_pin_1]
    puts [join [list generated_clock 1.pin [list u_ser_1/_51_/Q matches $matches linked pins]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_source_2 [get_ports -quiet [list clk_bit]]
if {[llength $klt_gen_source_2] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_source_2]
    puts [join [list generated_clock 2.source [list clk_bit matches $matches linked ports]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_pin_2 [get_pins -quiet [list u_ser_2/_51_/Q]]
if {[llength $klt_gen_pin_2] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_pin_2]
    puts [join [list generated_clock 2.pin [list u_ser_2/_51_/Q matches $matches linked pins]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_source_3 [get_ports -quiet [list clk_bit]]
if {[llength $klt_gen_source_3] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_source_3]
    puts [join [list generated_clock 3.source [list clk_bit matches $matches linked ports]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
set klt_gen_pin_3 [get_pins -quiet [list u_ser_clk/_51_/Q]]
if {[llength $klt_gen_pin_3] != 1} {
    puts "===KLT_STA_PORT_CHECK_BEGIN==="
    set matches [llength $klt_gen_pin_3]
    puts [join [list generated_clock 3.pin [list u_ser_clk/_51_/Q matches $matches linked pins]] "\t"]
    puts "===KLT_STA_PORT_CHECK_END==="
    exit 3
}
create_generated_clock -name klt_gen_clk_0 -source $klt_gen_source_0 -edges {3 5 7} $klt_gen_pin_0
create_generated_clock -name klt_gen_clk_1 -source $klt_gen_source_1 -edges {3 5 7} $klt_gen_pin_1
create_generated_clock -name klt_gen_clk_2 -source $klt_gen_source_2 -edges {3 5 7} $klt_gen_pin_2
create_generated_clock -name klt_gen_clk_3 -source $klt_gen_source_3 -edges {3 5 7} $klt_gen_pin_3
set_propagated_clock [get_clocks clk_pix]
set_propagated_clock [get_clocks clk_bit]
set_propagated_clock [get_clocks klt_gen_clk_0]
set_propagated_clock [get_clocks klt_gen_clk_1]
set_propagated_clock [get_clocks klt_gen_clk_2]
set_propagated_clock [get_clocks klt_gen_clk_3]
set klt_ports_by_name [dict create]
foreach klt_port [concat [all_inputs] [all_outputs]] {
    dict set klt_ports_by_name [get_full_name $klt_port] $klt_port
}
proc klt_port_problem {klt_name klt_allowed} {
    global klt_ports_by_name
    if {![dict exists $klt_ports_by_name $klt_name]} { return not_found }
    set klt_port [dict get $klt_ports_by_name $klt_name]
    set klt_dir [get_property $klt_port direction]
    if {[lsearch -exact $klt_allowed $klt_dir] < 0} {
        return "direction_$klt_dir"
    }
    return ""
}
set klt_port_errors {}
foreach {klt_side klt_name klt_allowed} [list input data_0\[0\] {input inout bidirect} input data_0\[1\] {input inout bidirect} input data_0\[2\] {input inout bidirect} input data_0\[3\] {input inout bidirect} input data_0\[4\] {input inout bidirect} input data_0\[5\] {input inout bidirect} input data_0\[6\] {input inout bidirect} input data_0\[7\] {input inout bidirect} input ctrl_0\[0\] {input inout bidirect} input ctrl_0\[1\] {input inout bidirect} input de_0 {input inout bidirect} input data_1\[0\] {input inout bidirect} input data_1\[1\] {input inout bidirect} input data_1\[2\] {input inout bidirect} input data_1\[3\] {input inout bidirect} input data_1\[4\] {input inout bidirect} input data_1\[5\] {input inout bidirect} input data_1\[6\] {input inout bidirect} input data_1\[7\] {input inout bidirect} input ctrl_1\[0\] {input inout bidirect} input ctrl_1\[1\] {input inout bidirect} input de_1 {input inout bidirect} input data_2\[0\] {input inout bidirect} input data_2\[1\] {input inout bidirect} input data_2\[2\] {input inout bidirect} input data_2\[3\] {input inout bidirect} input data_2\[4\] {input inout bidirect} input data_2\[5\] {input inout bidirect} input data_2\[6\] {input inout bidirect} input data_2\[7\] {input inout bidirect} input ctrl_2\[0\] {input inout bidirect} input ctrl_2\[1\] {input inout bidirect} input de_2 {input inout bidirect} input rst {input inout bidirect} output ser_0\[0\] {output inout bidirect} output ser_0\[1\] {output inout bidirect} output ser_1\[0\] {output inout bidirect} output ser_1\[1\] {output inout bidirect} output ser_2\[0\] {output inout bidirect} output ser_2\[1\] {output inout bidirect} output ser_clk\[0\] {output inout bidirect} output ser_clk\[1\] {output inout bidirect} output clk_half_0 {output inout bidirect} output clk_half_1 {output inout bidirect} output clk_half_2 {output inout bidirect} output clk_half_clk {output inout bidirect}] {
    set klt_problem [klt_port_problem $klt_name $klt_allowed]
    if {$klt_problem ne ""} {
        lappend klt_port_errors [list $klt_side $klt_name $klt_problem]
    }
}
puts "===KLT_STA_PORT_CHECK_BEGIN==="
foreach klt_err $klt_port_errors {
    puts "[lindex $klt_err 0]\t[lindex $klt_err 1]\t[lindex $klt_err 2]"
}
puts "===KLT_STA_PORT_CHECK_END==="
if {[llength $klt_port_errors] > 0} {
    exit 3
}
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[2\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[2\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[3\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[3\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[4\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[4\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[5\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[5\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[6\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[6\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[7\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_0\[7\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_0\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_0\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_0\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_0\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name de_0]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name de_0]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[2\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[2\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[3\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[3\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[4\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[4\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[5\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[5\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[6\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[6\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[7\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_1\[7\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_1\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_1\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_1\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_1\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name de_1]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name de_1]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[2\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[2\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[3\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[3\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[4\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[4\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[5\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[5\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[6\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[6\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[7\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name data_2\[7\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_2\[0\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_2\[0\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_2\[1\]]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name ctrl_2\[1\]]
set_input_delay -min 2.0 -clock clk_pix [dict get $klt_ports_by_name de_2]
set_input_delay -max 2.0 -clock clk_pix [dict get $klt_ports_by_name de_2]
set_input_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name rst]
set_input_delay -max 0.5 -clock clk_pix [dict get $klt_ports_by_name rst]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_0\[0\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_0\[0\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_0\[1\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_0\[1\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_1\[0\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_1\[0\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_1\[1\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_1\[1\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_2\[0\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_2\[0\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_2\[1\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_2\[1\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_clk\[0\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_clk\[0\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name ser_clk\[1\]]
set_output_delay -max 1.2121212121 -clock clk_pix [dict get $klt_ports_by_name ser_clk\[1\]]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name clk_half_0]
set_output_delay -max 0.6734006734 -clock clk_pix [dict get $klt_ports_by_name clk_half_0]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name clk_half_1]
set_output_delay -max 0.6734006734 -clock clk_pix [dict get $klt_ports_by_name clk_half_1]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name clk_half_2]
set_output_delay -max 0.6734006734 -clock clk_pix [dict get $klt_ports_by_name clk_half_2]
set_output_delay -min 0.0 -clock clk_pix [dict get $klt_ports_by_name clk_half_clk]
set_output_delay -max 0.6734006734 -clock clk_pix [dict get $klt_ports_by_name clk_half_clk]
set klt_mcp_errors {}
proc klt_mcp_end_objs {klt_sel {klt_kind cells}} {
    if {$klt_kind eq "port"} { return [list {} {} [get_ports -quiet $klt_sel]] }
    set klt_regs {}
    set klt_unclk {}
    foreach klt_c [get_cells -quiet $klt_sel] {
        set klt_seq 0
        set klt_clk 0
        foreach klt_p [get_pins -of_objects $klt_c] {
            if {[get_property $klt_p is_clock]} { set klt_seq 1 }
            if {[llength [get_property $klt_p clocks]] > 0} { set klt_clk 1 }
        }
        if {$klt_seq} {
            if {$klt_clk} { lappend klt_regs $klt_c } else { lappend klt_unclk $klt_c }
        }
    }
    return [list $klt_regs $klt_unclk [get_pins -quiet $klt_sel]]
}
foreach {klt_i klt_from klt_fkind klt_fkey klt_fopt klt_thr klt_to klt_tkind klt_tkey klt_topt} [list 0 u_ser_0/_66_ cells from -from {} u_ser_0/_66_/D cells to -to 1 rst port from_port -from {} u_ser_0/_66_/RESET_B cells to -to 2 u_ser_0/_66_ cells from -from {} u_ser_0/_51_/D cells to -to 3 rst port from_port -from {} u_ser_0/_51_/D cells to -to 4 u_ser_1/_66_ cells from -from {} u_ser_1/_66_/D cells to -to 5 rst port from_port -from {} u_ser_1/_66_/RESET_B cells to -to 6 u_ser_1/_66_ cells from -from {} u_ser_1/_51_/D cells to -to 7 rst port from_port -from {} u_ser_1/_51_/D cells to -to 8 u_ser_2/_66_ cells from -from {} u_ser_2/_66_/D cells to -to 9 rst port from_port -from {} u_ser_2/_66_/RESET_B cells to -to 10 u_ser_2/_66_ cells from -from {} u_ser_2/_51_/D cells to -to 11 rst port from_port -from {} u_ser_2/_51_/D cells to -to 12 u_ser_clk/_66_ cells from -from {} u_ser_clk/_66_/D cells to -to 13 rst port from_port -from {} u_ser_clk/_66_/RESET_B cells to -to 14 u_ser_clk/_66_ cells from -from {} u_ser_clk/_51_/D cells to -to 15 rst port from_port -from {} u_ser_clk/_51_/D cells to -to] {
    if {[catch {
        lassign [klt_mcp_end_objs $klt_from $klt_fkind] klt_regs klt_unclk klt_pins
        if {[llength $klt_unclk] > 0} {
            error "$klt_fkey unclocked_register [get_full_name [lindex $klt_unclk 0]]"
        }
        if {[llength $klt_regs] == 0 && [llength $klt_pins] == 0} {
            error "$klt_fkey matched_nothing"
        }
        set klt_mcp_from($klt_i) [concat $klt_regs $klt_pins]
        if {$klt_thr ne ""} {
            set klt_mcp_thr($klt_i) [get_pins -quiet $klt_thr]
            if {[llength $klt_mcp_thr($klt_i)] == 0} { error "through matched_nothing" }
        }
        lassign [klt_mcp_end_objs $klt_to $klt_tkind] klt_regs klt_unclk klt_pins
        if {[llength $klt_unclk] > 0} {
            error "$klt_tkey unclocked_register [get_full_name [lindex $klt_unclk 0]]"
        }
        if {[llength $klt_regs] == 0 && [llength $klt_pins] == 0} {
            error "$klt_tkey matched_nothing"
        }
        set klt_mcp_to($klt_i) [concat $klt_regs $klt_pins]
    } klt_mcp_msg]} {
        lappend klt_mcp_errors [list $klt_i $klt_mcp_msg]
    }
}
puts "===KLT_STA_MCPERR_BEGIN==="
foreach klt_e $klt_mcp_errors {
    puts "MCPERR\t[lindex $klt_e 0]\t[lindex $klt_e 1]"
}
puts "===KLT_STA_MCPERR_END==="
if {[llength $klt_mcp_errors] > 0} {
    exit 3
}
set_multicycle_path 1 -setup -from $klt_mcp_from(0) -to $klt_mcp_to(0) ;# klt mcp 0
set_multicycle_path 1 -hold -from $klt_mcp_from(0) -to $klt_mcp_to(0) ;# klt mcp 0
set_multicycle_path 1 -setup -from $klt_mcp_from(1) -to $klt_mcp_to(1) ;# klt mcp 1
set_multicycle_path 1 -hold -from $klt_mcp_from(1) -to $klt_mcp_to(1) ;# klt mcp 1
set_multicycle_path 1 -setup -from $klt_mcp_from(2) -to $klt_mcp_to(2) ;# klt mcp 2
set_multicycle_path 1 -hold -from $klt_mcp_from(2) -to $klt_mcp_to(2) ;# klt mcp 2
set_multicycle_path 1 -setup -from $klt_mcp_from(3) -to $klt_mcp_to(3) ;# klt mcp 3
set_multicycle_path 1 -hold -from $klt_mcp_from(3) -to $klt_mcp_to(3) ;# klt mcp 3
set_multicycle_path 1 -setup -from $klt_mcp_from(4) -to $klt_mcp_to(4) ;# klt mcp 4
set_multicycle_path 1 -hold -from $klt_mcp_from(4) -to $klt_mcp_to(4) ;# klt mcp 4
set_multicycle_path 1 -setup -from $klt_mcp_from(5) -to $klt_mcp_to(5) ;# klt mcp 5
set_multicycle_path 1 -hold -from $klt_mcp_from(5) -to $klt_mcp_to(5) ;# klt mcp 5
set_multicycle_path 1 -setup -from $klt_mcp_from(6) -to $klt_mcp_to(6) ;# klt mcp 6
set_multicycle_path 1 -hold -from $klt_mcp_from(6) -to $klt_mcp_to(6) ;# klt mcp 6
set_multicycle_path 1 -setup -from $klt_mcp_from(7) -to $klt_mcp_to(7) ;# klt mcp 7
set_multicycle_path 1 -hold -from $klt_mcp_from(7) -to $klt_mcp_to(7) ;# klt mcp 7
set_multicycle_path 1 -setup -from $klt_mcp_from(8) -to $klt_mcp_to(8) ;# klt mcp 8
set_multicycle_path 1 -hold -from $klt_mcp_from(8) -to $klt_mcp_to(8) ;# klt mcp 8
set_multicycle_path 1 -setup -from $klt_mcp_from(9) -to $klt_mcp_to(9) ;# klt mcp 9
set_multicycle_path 1 -hold -from $klt_mcp_from(9) -to $klt_mcp_to(9) ;# klt mcp 9
set_multicycle_path 1 -setup -from $klt_mcp_from(10) -to $klt_mcp_to(10) ;# klt mcp 10
set_multicycle_path 1 -hold -from $klt_mcp_from(10) -to $klt_mcp_to(10) ;# klt mcp 10
set_multicycle_path 1 -setup -from $klt_mcp_from(11) -to $klt_mcp_to(11) ;# klt mcp 11
set_multicycle_path 1 -hold -from $klt_mcp_from(11) -to $klt_mcp_to(11) ;# klt mcp 11
set_multicycle_path 1 -setup -from $klt_mcp_from(12) -to $klt_mcp_to(12) ;# klt mcp 12
set_multicycle_path 1 -hold -from $klt_mcp_from(12) -to $klt_mcp_to(12) ;# klt mcp 12
set_multicycle_path 1 -setup -from $klt_mcp_from(13) -to $klt_mcp_to(13) ;# klt mcp 13
set_multicycle_path 1 -hold -from $klt_mcp_from(13) -to $klt_mcp_to(13) ;# klt mcp 13
set_multicycle_path 1 -setup -from $klt_mcp_from(14) -to $klt_mcp_to(14) ;# klt mcp 14
set_multicycle_path 1 -hold -from $klt_mcp_from(14) -to $klt_mcp_to(14) ;# klt mcp 14
set_multicycle_path 1 -setup -from $klt_mcp_from(15) -to $klt_mcp_to(15) ;# klt mcp 15
set_multicycle_path 1 -hold -from $klt_mcp_from(15) -to $klt_mcp_to(15) ;# klt mcp 15
set klt_spef_nets [list {VDD} {VSS} {_00_} {_01_} {_02_} {_03_} {_04_} {_05_} {_06_} {_07_} {_08_} {_09_} {char_0[0]} {char_0[1]} {char_0[2]} {char_0[3]} {char_0[4]} {char_0[5]} {char_0[6]} {char_0[7]} {char_0[8]} {char_0[9]} {char_1[0]} {char_1[1]} {char_1[2]} {char_1[3]} {char_1[4]} {char_1[5]} {char_1[6]} {char_1[7]} {char_1[8]} {char_1[9]} {char_2[0]} {char_2[1]} {char_2[2]} {char_2[3]} {char_2[4]} {char_2[5]} {char_2[6]} {char_2[7]} {char_2[8]} {char_2[9]} {clk_bit} {clk_half_0} {clk_half_1} {clk_half_2} {clk_half_clk} {clk_pix} {clk_pix_regs} {clknet_0_clk_bit} {clknet_0_clk_half_0} {clknet_0_clk_half_1} {clknet_0_clk_half_2} {clknet_0_clk_half_clk} {clknet_0_clk_pix} {clknet_0_clk_pix_regs} {clknet_1_0__leaf_clk_bit} {clknet_1_0__leaf_clk_half_0} {clknet_1_0__leaf_clk_half_1} {clknet_1_0__leaf_clk_half_2} {clknet_1_0__leaf_clk_half_clk} {clknet_1_0__leaf_clk_pix} {clknet_1_1__leaf_clk_bit} {clknet_1_1__leaf_clk_half_0} {clknet_1_1__leaf_clk_half_1} {clknet_1_1__leaf_clk_half_2} {clknet_1_1__leaf_clk_half_clk} {clknet_1_1__leaf_clk_pix} {clknet_2_0__leaf_clk_pix_regs} {clknet_2_1__leaf_clk_pix_regs} {clknet_2_2__leaf_clk_pix_regs} {clknet_2_3__leaf_clk_pix_regs} {clknet_leaf_0_clk_pix_regs} {clknet_leaf_10_clk_pix_regs} {clknet_leaf_11_clk_pix_regs} {clknet_leaf_12_clk_pix_regs} {clknet_leaf_13_clk_pix_regs} {clknet_leaf_14_clk_pix_regs} {clknet_leaf_15_clk_pix_regs} {clknet_leaf_16_clk_pix_regs} {clknet_leaf_17_clk_pix_regs} {clknet_leaf_18_clk_pix_regs} {clknet_leaf_19_clk_pix_regs} {clknet_leaf_1_clk_pix_regs} {clknet_leaf_20_clk_pix_regs} {clknet_leaf_21_clk_pix_regs} {clknet_leaf_22_clk_pix_regs} {clknet_leaf_23_clk_pix_regs} {clknet_leaf_24_clk_pix_regs} {clknet_leaf_25_clk_pix_regs} {clknet_leaf_26_clk_pix_regs} {clknet_leaf_27_clk_pix_regs} {clknet_leaf_28_clk_pix_regs} {clknet_leaf_29_clk_pix_regs} {clknet_leaf_2_clk_pix_regs} {clknet_leaf_3_clk_pix_regs} {clknet_leaf_4_clk_pix_regs} {clknet_leaf_5_clk_pix_regs} {clknet_leaf_6_clk_pix_regs} {clknet_leaf_7_clk_pix_regs} {clknet_leaf_8_clk_pix_regs} {clknet_leaf_9_clk_pix_regs} {ctrl_0[0]} {ctrl_0[1]} {ctrl_1[0]} {ctrl_1[1]} {ctrl_2[0]} {ctrl_2[1]} {data_0[0]} {data_0[1]} {data_0[2]} {data_0[3]} {data_0[4]} {data_0[5]} {data_0[6]} {data_0[7]} {data_1[0]} {data_1[1]} {data_1[2]} {data_1[3]} {data_1[4]} {data_1[5]} {data_1[6]} {data_1[7]} {data_2[0]} {data_2[1]} {data_2[2]} {data_2[3]} {data_2[4]} {data_2[5]} {data_2[6]} {data_2[7]} {de_0} {de_1} {de_2} {net271} {net272} {net273} {net274} {net422} {net596} {net604} {net607} {rst} {ser_0[0]} {ser_0[1]} {ser_1[0]} {ser_1[1]} {ser_2[0]} {ser_2[1]} {ser_clk[0]} {ser_clk[1]} {u_enc_0/_000_[9]} {u_enc_0/_001_} {u_enc_0/_002_} {u_enc_0/_003_} {u_enc_0/_004_} {u_enc_0/_005_} {u_enc_0/_006_} {u_enc_0/_007_} {u_enc_0/_008_} {u_enc_0/_009_} {u_enc_0/_010_} {u_enc_0/_011_} {u_enc_0/_012_} {u_enc_0/_013_} {u_enc_0/_014_} {u_enc_0/_015_} {u_enc_0/_016_} {u_enc_0/_017_} {u_enc_0/_018_} {u_enc_0/_019_} {u_enc_0/_020_} {u_enc_0/_021_} {u_enc_0/_022_} {u_enc_0/_023_} {u_enc_0/_024_} {u_enc_0/_025_} {u_enc_0/_026_} {u_enc_0/_027_} {u_enc_0/_028_} {u_enc_0/_029_} {u_enc_0/_030_} {u_enc_0/_031_} {u_enc_0/_032_} {u_enc_0/_033_} {u_enc_0/_034_} {u_enc_0/_035_} {u_enc_0/_036_} {u_enc_0/_037_} {u_enc_0/_038_} {u_enc_0/_039_} {u_enc_0/_040_} {u_enc_0/_041_} {u_enc_0/_042_} {u_enc_0/_043_} {u_enc_0/_044_} {u_enc_0/_045_} {u_enc_0/_046_} {u_enc_0/_047_} {u_enc_0/_048_} {u_enc_0/_049_} {u_enc_0/_050_} {u_enc_0/_051_} {u_enc_0/_052_} {u_enc_0/_053_} {u_enc_0/_054_} {u_enc_0/_055_} {u_enc_0/_056_} {u_enc_0/_057_} {u_enc_0/_058_} {u_enc_0/_059_} {u_enc_0/_060_} {u_enc_0/_061_} {u_enc_0/_062_} {u_enc_0/_063_} {u_enc_0/_064_} {u_enc_0/_065_} {u_enc_0/_066_} {u_enc_0/_067_} {u_enc_0/_068_} {u_enc_0/_069_} {u_enc_0/_070_} {u_enc_0/_071_} {u_enc_0/_072_} {u_enc_0/_073_} {u_enc_0/_074_} {u_enc_0/_075_} {u_enc_0/_076_} {u_enc_0/_077_} {u_enc_0/_078_} {u_enc_0/_079_} {u_enc_0/_080_} {u_enc_0/_081_} {u_enc_0/_082_} {u_enc_0/_083_} {u_enc_0/_084_} {u_enc_0/_085_} {u_enc_0/_086_} {u_enc_0/_087_} {u_enc_0/_088_} {u_enc_0/_089_} {u_enc_0/_090_} {u_enc_0/_091_} {u_enc_0/_092_} {u_enc_0/_093_} {u_enc_0/_094_} {u_enc_0/_095_} {u_enc_0/_096_} {u_enc_0/_097_} {u_enc_0/_098_} {u_enc_0/_099_} {u_enc_0/_100_} {u_enc_0/_102_} {u_enc_0/_103_} {u_enc_0/_104_} {u_enc_0/_105_} {u_enc_0/_106_} {u_enc_0/_107_} {u_enc_0/_108_} {u_enc_0/_111_} {u_enc_0/_112_} {u_enc_0/_113_} {u_enc_0/_114_} {u_enc_0/_115_} {u_enc_0/_116_} {u_enc_0/_117_} {u_enc_0/_118_} {u_enc_0/_119_} {u_enc_0/_120_} {u_enc_0/_121_} {u_enc_0/_122_} {u_enc_0/_123_} {u_enc_0/_124_} {u_enc_0/_125_} {u_enc_0/_126_} {u_enc_0/_127_} {u_enc_0/_128_} {u_enc_0/_129_} {u_enc_0/_130_} {u_enc_0/_131_} {u_enc_0/_132_} {u_enc_0/_133_} {u_enc_0/_134_} {u_enc_0/_135_} {u_enc_0/_136_} {u_enc_0/_137_} {u_enc_0/_138_} {u_enc_0/_139_} {u_enc_0/_140_} {u_enc_0/_141_} {u_enc_0/_142_} {u_enc_0/_143_} {u_enc_0/_144_} {u_enc_0/_145_} {u_enc_0/_146_} {u_enc_0/_147_} {u_enc_0/_148_} {u_enc_0/_149_} {u_enc_0/_150_} {u_enc_0/_151_} {u_enc_0/_152_} {u_enc_0/_153_} {u_enc_0/_154_} {u_enc_0/_155_} {u_enc_0/_156_} {u_enc_0/_157_} {u_enc_0/_158_} {u_enc_0/_159_} {u_enc_0/_160_} {u_enc_0/_161_} {u_enc_0/_162_} {u_enc_0/_163_} {u_enc_0/_164_} {u_enc_0/_165_} {u_enc_0/_166_} {u_enc_0/_167_} {u_enc_0/_168_} {u_enc_0/_169_} {u_enc_0/_170_} {u_enc_0/_171_} {u_enc_0/_172_} {u_enc_0/_173_} {u_enc_0/_174_} {u_enc_0/_175_} {u_enc_0/_176_} {u_enc_0/_177_} {u_enc_0/_178_} {u_enc_0/_179_} {u_enc_0/_181_} {u_enc_0/_182_} {u_enc_0/_183_} {u_enc_0/_184_} {u_enc_0/_185_} {u_enc_0/_186_} {u_enc_0/_187_} {u_enc_0/_188_} {u_enc_0/_189_} {u_enc_0/_190_} {u_enc_0/_191_} {u_enc_0/_192_} {u_enc_0/_193_} {u_enc_0/_194_} {u_enc_0/_195_} {u_enc_0/_196_} {u_enc_0/_197_} {u_enc_0/_198_} {u_enc_0/_199_} {u_enc_0/_200_} {u_enc_0/_201_} {u_enc_0/_202_} {u_enc_0/_203_} {u_enc_0/_204_} {u_enc_0/cnt[1]} {u_enc_0/cnt[2]} {u_enc_0/cnt[3]} {u_enc_0/cnt[4]} {u_enc_0/cnt[5]} {u_enc_0/cnt[6]} {u_enc_0/cnt[7]} {u_enc_0/ctrl_s1[0]} {u_enc_0/ctrl_s1[1]} {u_enc_0/ctrl_s2[0]} {u_enc_0/ctrl_s2[1]} {u_enc_0/ctrl_s3[0]} {u_enc_0/ctrl_s3[1]} {u_enc_0/d_s1[0]} {u_enc_0/d_s1[1]} {u_enc_0/d_s1[2]} {u_enc_0/d_s1[3]} {u_enc_0/d_s1[4]} {u_enc_0/d_s1[5]} {u_enc_0/d_s1[6]} {u_enc_0/d_s1[7]} {u_enc_0/de_s1} {u_enc_0/de_s2} {u_enc_0/de_s3} {u_enc_0/delta_invert_s3[1]} {u_enc_0/delta_invert_s3[2]} {u_enc_0/delta_invert_s3[3]} {u_enc_0/delta_invert_s3[6]} {u_enc_0/delta_keep_s3[1]} {u_enc_0/delta_keep_s3[2]} {u_enc_0/delta_keep_s3[3]} {u_enc_0/delta_keep_s3[6]} {u_enc_0/disp_pos_s3} {u_enc_0/disp_zero_s3} {u_enc_0/net223} {u_enc_0/net224} {u_enc_0/net225} {u_enc_0/net228} {u_enc_0/net229} {u_enc_0/net230} {u_enc_0/net235} {u_enc_0/net236} {u_enc_0/net237} {u_enc_0/net238} {u_enc_0/net239} {u_enc_0/net240} {u_enc_0/net241} {u_enc_0/net242} {u_enc_0/net245} {u_enc_0/net246} {u_enc_0/net247} {u_enc_0/net248} {u_enc_0/net249} {u_enc_0/net250} {u_enc_0/net251} {u_enc_0/net252} {u_enc_0/net269} {u_enc_0/net27} {u_enc_0/net270} {u_enc_0/net28} {u_enc_0/net29} {u_enc_0/net30} {u_enc_0/net404} {u_enc_0/net405} {u_enc_0/net407} {u_enc_0/net420} {u_enc_0/net421} {u_enc_0/net425} {u_enc_0/net434} {u_enc_0/net435} {u_enc_0/net436} {u_enc_0/net437} {u_enc_0/net442} {u_enc_0/net443} {u_enc_0/net444} {u_enc_0/net449} {u_enc_0/net450} {u_enc_0/net459} {u_enc_0/net460} {u_enc_0/net461} {u_enc_0/net462} {u_enc_0/net479} {u_enc_0/net480} {u_enc_0/net481} {u_enc_0/net482} {u_enc_0/net483} {u_enc_0/net484} {u_enc_0/net485} {u_enc_0/net486} {u_enc_0/net497} {u_enc_0/net498} {u_enc_0/net499} {u_enc_0/net514} {u_enc_0/net515} {u_enc_0/net516} {u_enc_0/net517} {u_enc_0/net518} {u_enc_0/net540} {u_enc_0/net541} {u_enc_0/net542} {u_enc_0/net543} {u_enc_0/net544} {u_enc_0/net545} {u_enc_0/net546} {u_enc_0/net547} {u_enc_0/net548} {u_enc_0/net549} {u_enc_0/net550} {u_enc_0/net551} {u_enc_0/net556} {u_enc_0/net557} {u_enc_0/net560} {u_enc_0/net566} {u_enc_0/net567} {u_enc_0/net568} {u_enc_0/net580} {u_enc_0/net582} {u_enc_0/net583} {u_enc_0/net584} {u_enc_0/net586} {u_enc_0/net588} {u_enc_0/net589} {u_enc_0/net590} {u_enc_0/net594} {u_enc_0/net598} {u_enc_0/net603} {u_enc_0/net7} {u_enc_0/net8} {u_enc_0/net9} {u_enc_0/qm8_s3} {u_enc_0/qm_s2[0]} {u_enc_0/qm_s2[1]} {u_enc_0/qm_s2[2]} {u_enc_0/qm_s2[3]} {u_enc_0/qm_s2[4]} {u_enc_0/qm_s2[5]} {u_enc_0/qm_s2[6]} {u_enc_0/qm_s2[7]} {u_enc_0/qm_s2[8]} {u_enc_0/use_xnor_s1} {u_enc_0/word_invert_s3[0]} {u_enc_0/word_invert_s3[1]} {u_enc_0/word_invert_s3[2]} {u_enc_0/word_invert_s3[3]} {u_enc_0/word_invert_s3[4]} {u_enc_0/word_invert_s3[5]} {u_enc_0/word_invert_s3[6]} {u_enc_0/word_invert_s3[7]} {u_enc_0/word_invert_s3[9]} {u_enc_0/word_keep_s3[0]} {u_enc_0/word_keep_s3[1]} {u_enc_0/word_keep_s3[2]} {u_enc_0/word_keep_s3[3]} {u_enc_0/word_keep_s3[4]} {u_enc_0/word_keep_s3[5]} {u_enc_0/word_keep_s3[6]} {u_enc_0/word_keep_s3[7]} {u_enc_1/_000_[9]} {u_enc_1/_001_} {u_enc_1/_002_} {u_enc_1/_003_} {u_enc_1/_004_} {u_enc_1/_005_} {u_enc_1/_006_} {u_enc_1/_007_} {u_enc_1/_008_} {u_enc_1/_009_} {u_enc_1/_010_} {u_enc_1/_011_} {u_enc_1/_012_} {u_enc_1/_013_} {u_enc_1/_014_} {u_enc_1/_015_} {u_enc_1/_016_} {u_enc_1/_017_} {u_enc_1/_018_} {u_enc_1/_019_} {u_enc_1/_020_} {u_enc_1/_021_} {u_enc_1/_022_} {u_enc_1/_023_} {u_enc_1/_024_} {u_enc_1/_025_} {u_enc_1/_026_} {u_enc_1/_027_} {u_enc_1/_028_} {u_enc_1/_029_} {u_enc_1/_030_} {u_enc_1/_031_} {u_enc_1/_032_} {u_enc_1/_033_} {u_enc_1/_034_} {u_enc_1/_035_} {u_enc_1/_036_} {u_enc_1/_037_} {u_enc_1/_038_} {u_enc_1/_039_} {u_enc_1/_040_} {u_enc_1/_041_} {u_enc_1/_042_} {u_enc_1/_043_} {u_enc_1/_044_} {u_enc_1/_045_} {u_enc_1/_046_} {u_enc_1/_047_} {u_enc_1/_048_} {u_enc_1/_049_} {u_enc_1/_050_} {u_enc_1/_051_} {u_enc_1/_052_} {u_enc_1/_053_} {u_enc_1/_054_} {u_enc_1/_055_} {u_enc_1/_056_} {u_enc_1/_057_} {u_enc_1/_058_} {u_enc_1/_059_} {u_enc_1/_060_} {u_enc_1/_061_} {u_enc_1/_062_} {u_enc_1/_063_} {u_enc_1/_064_} {u_enc_1/_065_} {u_enc_1/_066_} {u_enc_1/_067_} {u_enc_1/_068_} {u_enc_1/_069_} {u_enc_1/_070_} {u_enc_1/_071_} {u_enc_1/_072_} {u_enc_1/_073_} {u_enc_1/_074_} {u_enc_1/_075_} {u_enc_1/_076_} {u_enc_1/_077_} {u_enc_1/_078_} {u_enc_1/_079_} {u_enc_1/_080_} {u_enc_1/_081_} {u_enc_1/_082_} {u_enc_1/_083_} {u_enc_1/_084_} {u_enc_1/_085_} {u_enc_1/_086_} {u_enc_1/_087_} {u_enc_1/_088_} {u_enc_1/_089_} {u_enc_1/_090_} {u_enc_1/_091_} {u_enc_1/_092_} {u_enc_1/_093_} {u_enc_1/_094_} {u_enc_1/_095_} {u_enc_1/_096_} {u_enc_1/_097_} {u_enc_1/_098_} {u_enc_1/_099_} {u_enc_1/_100_} {u_enc_1/_102_} {u_enc_1/_103_} {u_enc_1/_104_} {u_enc_1/_105_} {u_enc_1/_106_} {u_enc_1/_107_} {u_enc_1/_108_} {u_enc_1/_111_} {u_enc_1/_112_} {u_enc_1/_113_} {u_enc_1/_114_} {u_enc_1/_115_} {u_enc_1/_116_} {u_enc_1/_117_} {u_enc_1/_118_} {u_enc_1/_119_} {u_enc_1/_120_} {u_enc_1/_121_} {u_enc_1/_122_} {u_enc_1/_123_} {u_enc_1/_124_} {u_enc_1/_125_} {u_enc_1/_126_} {u_enc_1/_127_} {u_enc_1/_128_} {u_enc_1/_129_} {u_enc_1/_130_} {u_enc_1/_131_} {u_enc_1/_132_} {u_enc_1/_133_} {u_enc_1/_134_} {u_enc_1/_135_} {u_enc_1/_136_} {u_enc_1/_137_} {u_enc_1/_138_} {u_enc_1/_139_} {u_enc_1/_140_} {u_enc_1/_141_} {u_enc_1/_142_} {u_enc_1/_143_} {u_enc_1/_144_} {u_enc_1/_145_} {u_enc_1/_146_} {u_enc_1/_147_} {u_enc_1/_148_} {u_enc_1/_149_} {u_enc_1/_150_} {u_enc_1/_151_} {u_enc_1/_152_} {u_enc_1/_153_} {u_enc_1/_154_} {u_enc_1/_155_} {u_enc_1/_156_} {u_enc_1/_157_} {u_enc_1/_158_} {u_enc_1/_159_} {u_enc_1/_160_} {u_enc_1/_161_} {u_enc_1/_162_} {u_enc_1/_163_} {u_enc_1/_164_} {u_enc_1/_165_} {u_enc_1/_166_} {u_enc_1/_167_} {u_enc_1/_168_} {u_enc_1/_169_} {u_enc_1/_170_} {u_enc_1/_171_} {u_enc_1/_172_} {u_enc_1/_173_} {u_enc_1/_174_} {u_enc_1/_175_} {u_enc_1/_176_} {u_enc_1/_177_} {u_enc_1/_178_} {u_enc_1/_179_} {u_enc_1/_181_} {u_enc_1/_182_} {u_enc_1/_183_} {u_enc_1/_184_} {u_enc_1/_185_} {u_enc_1/_186_} {u_enc_1/_187_} {u_enc_1/_188_} {u_enc_1/_189_} {u_enc_1/_190_} {u_enc_1/_191_} {u_enc_1/_192_} {u_enc_1/_193_} {u_enc_1/_194_} {u_enc_1/_195_} {u_enc_1/_196_} {u_enc_1/_197_} {u_enc_1/_198_} {u_enc_1/_199_} {u_enc_1/_200_} {u_enc_1/_201_} {u_enc_1/_202_} {u_enc_1/_203_} {u_enc_1/_204_} {u_enc_1/cnt[1]} {u_enc_1/cnt[2]} {u_enc_1/cnt[3]} {u_enc_1/cnt[4]} {u_enc_1/cnt[5]} {u_enc_1/cnt[6]} {u_enc_1/cnt[7]} {u_enc_1/ctrl_s1[0]} {u_enc_1/ctrl_s1[1]} {u_enc_1/ctrl_s2[0]} {u_enc_1/ctrl_s2[1]} {u_enc_1/ctrl_s3[0]} {u_enc_1/ctrl_s3[1]} {u_enc_1/d_s1[0]} {u_enc_1/d_s1[1]} {u_enc_1/d_s1[2]} {u_enc_1/d_s1[3]} {u_enc_1/d_s1[4]} {u_enc_1/d_s1[5]} {u_enc_1/d_s1[6]} {u_enc_1/d_s1[7]} {u_enc_1/de_s1} {u_enc_1/de_s2} {u_enc_1/de_s3} {u_enc_1/delta_invert_s3[1]} {u_enc_1/delta_invert_s3[2]} {u_enc_1/delta_invert_s3[3]} {u_enc_1/delta_invert_s3[6]} {u_enc_1/delta_keep_s3[1]} {u_enc_1/delta_keep_s3[2]} {u_enc_1/delta_keep_s3[3]} {u_enc_1/delta_keep_s3[6]} {u_enc_1/disp_pos_s3} {u_enc_1/disp_zero_s3} {u_enc_1/net191} {u_enc_1/net192} {u_enc_1/net193} {u_enc_1/net194} {u_enc_1/net197} {u_enc_1/net198} {u_enc_1/net199} {u_enc_1/net20} {u_enc_1/net205} {u_enc_1/net206} {u_enc_1/net207} {u_enc_1/net208} {u_enc_1/net209} {u_enc_1/net21} {u_enc_1/net210} {u_enc_1/net211} {u_enc_1/net212} {u_enc_1/net215} {u_enc_1/net216} {u_enc_1/net217} {u_enc_1/net218} {u_enc_1/net219} {u_enc_1/net22} {u_enc_1/net220} {u_enc_1/net221} {u_enc_1/net222} {u_enc_1/net23} {u_enc_1/net267} {u_enc_1/net268} {u_enc_1/net4} {u_enc_1/net402} {u_enc_1/net403} {u_enc_1/net406} {u_enc_1/net424} {u_enc_1/net430} {u_enc_1/net431} {u_enc_1/net432} {u_enc_1/net433} {u_enc_1/net440} {u_enc_1/net441} {u_enc_1/net447} {u_enc_1/net448} {u_enc_1/net455} {u_enc_1/net456} {u_enc_1/net457} {u_enc_1/net458} {u_enc_1/net471} {u_enc_1/net472} {u_enc_1/net473} {u_enc_1/net474} {u_enc_1/net475} {u_enc_1/net476} {u_enc_1/net477} {u_enc_1/net478} {u_enc_1/net494} {u_enc_1/net495} {u_enc_1/net496} {u_enc_1/net5} {u_enc_1/net507} {u_enc_1/net508} {u_enc_1/net509} {u_enc_1/net510} {u_enc_1/net511} {u_enc_1/net512} {u_enc_1/net513} {u_enc_1/net529} {u_enc_1/net530} {u_enc_1/net531} {u_enc_1/net532} {u_enc_1/net533} {u_enc_1/net534} {u_enc_1/net535} {u_enc_1/net536} {u_enc_1/net537} {u_enc_1/net538} {u_enc_1/net539} {u_enc_1/net554} {u_enc_1/net555} {u_enc_1/net559} {u_enc_1/net563} {u_enc_1/net564} {u_enc_1/net565} {u_enc_1/net573} {u_enc_1/net574} {u_enc_1/net575} {u_enc_1/net577} {u_enc_1/net593} {u_enc_1/net595} {u_enc_1/net599} {u_enc_1/net6} {u_enc_1/net600} {u_enc_1/net601} {u_enc_1/net605} {u_enc_1/net606} {u_enc_1/qm8_s3} {u_enc_1/qm_s2[0]} {u_enc_1/qm_s2[1]} {u_enc_1/qm_s2[2]} {u_enc_1/qm_s2[3]} {u_enc_1/qm_s2[4]} {u_enc_1/qm_s2[5]} {u_enc_1/qm_s2[6]} {u_enc_1/qm_s2[7]} {u_enc_1/qm_s2[8]} {u_enc_1/use_xnor_s1} {u_enc_1/word_invert_s3[0]} {u_enc_1/word_invert_s3[1]} {u_enc_1/word_invert_s3[2]} {u_enc_1/word_invert_s3[3]} {u_enc_1/word_invert_s3[4]} {u_enc_1/word_invert_s3[5]} {u_enc_1/word_invert_s3[6]} {u_enc_1/word_invert_s3[7]} {u_enc_1/word_invert_s3[9]} {u_enc_1/word_keep_s3[0]} {u_enc_1/word_keep_s3[1]} {u_enc_1/word_keep_s3[2]} {u_enc_1/word_keep_s3[3]} {u_enc_1/word_keep_s3[4]} {u_enc_1/word_keep_s3[5]} {u_enc_1/word_keep_s3[6]} {u_enc_1/word_keep_s3[7]} {u_enc_2/_000_[9]} {u_enc_2/_001_} {u_enc_2/_002_} {u_enc_2/_003_} {u_enc_2/_004_} {u_enc_2/_005_} {u_enc_2/_006_} {u_enc_2/_007_} {u_enc_2/_008_} {u_enc_2/_009_} {u_enc_2/_010_} {u_enc_2/_011_} {u_enc_2/_012_} {u_enc_2/_013_} {u_enc_2/_014_} {u_enc_2/_015_} {u_enc_2/_016_} {u_enc_2/_017_} {u_enc_2/_018_} {u_enc_2/_019_} {u_enc_2/_020_} {u_enc_2/_021_} {u_enc_2/_022_} {u_enc_2/_023_} {u_enc_2/_024_} {u_enc_2/_025_} {u_enc_2/_026_} {u_enc_2/_027_} {u_enc_2/_028_} {u_enc_2/_029_} {u_enc_2/_030_} {u_enc_2/_031_} {u_enc_2/_032_} {u_enc_2/_033_} {u_enc_2/_034_} {u_enc_2/_035_} {u_enc_2/_036_} {u_enc_2/_037_} {u_enc_2/_038_} {u_enc_2/_039_} {u_enc_2/_040_} {u_enc_2/_041_} {u_enc_2/_042_} {u_enc_2/_043_} {u_enc_2/_044_} {u_enc_2/_045_} {u_enc_2/_046_} {u_enc_2/_047_} {u_enc_2/_048_} {u_enc_2/_049_} {u_enc_2/_050_} {u_enc_2/_051_} {u_enc_2/_052_} {u_enc_2/_053_} {u_enc_2/_054_} {u_enc_2/_055_} {u_enc_2/_056_} {u_enc_2/_057_} {u_enc_2/_058_} {u_enc_2/_059_} {u_enc_2/_060_} {u_enc_2/_061_} {u_enc_2/_062_} {u_enc_2/_063_} {u_enc_2/_064_} {u_enc_2/_065_} {u_enc_2/_066_} {u_enc_2/_067_} {u_enc_2/_068_} {u_enc_2/_069_} {u_enc_2/_070_} {u_enc_2/_071_} {u_enc_2/_072_} {u_enc_2/_073_} {u_enc_2/_074_} {u_enc_2/_075_} {u_enc_2/_076_} {u_enc_2/_077_} {u_enc_2/_078_} {u_enc_2/_079_} {u_enc_2/_080_} {u_enc_2/_081_} {u_enc_2/_082_} {u_enc_2/_083_} {u_enc_2/_084_} {u_enc_2/_085_} {u_enc_2/_086_} {u_enc_2/_087_} {u_enc_2/_088_} {u_enc_2/_089_} {u_enc_2/_090_} {u_enc_2/_091_} {u_enc_2/_092_} {u_enc_2/_093_} {u_enc_2/_094_} {u_enc_2/_095_} {u_enc_2/_096_} {u_enc_2/_097_} {u_enc_2/_098_} {u_enc_2/_099_} {u_enc_2/_100_} {u_enc_2/_102_} {u_enc_2/_103_} {u_enc_2/_104_} {u_enc_2/_105_} {u_enc_2/_106_} {u_enc_2/_107_} {u_enc_2/_108_} {u_enc_2/_111_} {u_enc_2/_112_} {u_enc_2/_113_} {u_enc_2/_114_} {u_enc_2/_115_} {u_enc_2/_116_} {u_enc_2/_117_} {u_enc_2/_118_} {u_enc_2/_119_} {u_enc_2/_120_} {u_enc_2/_121_} {u_enc_2/_122_} {u_enc_2/_123_} {u_enc_2/_124_} {u_enc_2/_125_} {u_enc_2/_126_} {u_enc_2/_127_} {u_enc_2/_128_} {u_enc_2/_129_} {u_enc_2/_130_} {u_enc_2/_131_} {u_enc_2/_132_} {u_enc_2/_133_} {u_enc_2/_134_} {u_enc_2/_135_} {u_enc_2/_136_} {u_enc_2/_137_} {u_enc_2/_138_} {u_enc_2/_139_} {u_enc_2/_140_} {u_enc_2/_141_} {u_enc_2/_142_} {u_enc_2/_143_} {u_enc_2/_144_} {u_enc_2/_145_} {u_enc_2/_146_} {u_enc_2/_147_} {u_enc_2/_148_} {u_enc_2/_149_} {u_enc_2/_150_} {u_enc_2/_151_} {u_enc_2/_152_} {u_enc_2/_153_} {u_enc_2/_154_} {u_enc_2/_155_} {u_enc_2/_156_} {u_enc_2/_157_} {u_enc_2/_158_} {u_enc_2/_159_} {u_enc_2/_160_} {u_enc_2/_161_} {u_enc_2/_162_} {u_enc_2/_163_} {u_enc_2/_164_} {u_enc_2/_165_} {u_enc_2/_166_} {u_enc_2/_167_} {u_enc_2/_168_} {u_enc_2/_169_} {u_enc_2/_170_} {u_enc_2/_171_} {u_enc_2/_172_} {u_enc_2/_173_} {u_enc_2/_174_} {u_enc_2/_175_} {u_enc_2/_176_} {u_enc_2/_177_} {u_enc_2/_178_} {u_enc_2/_179_} {u_enc_2/_181_} {u_enc_2/_182_} {u_enc_2/_183_} {u_enc_2/_184_} {u_enc_2/_185_} {u_enc_2/_186_} {u_enc_2/_187_} {u_enc_2/_188_} {u_enc_2/_189_} {u_enc_2/_190_} {u_enc_2/_191_} {u_enc_2/_192_} {u_enc_2/_193_} {u_enc_2/_194_} {u_enc_2/_195_} {u_enc_2/_196_} {u_enc_2/_197_} {u_enc_2/_198_} {u_enc_2/_199_} {u_enc_2/_200_} {u_enc_2/_201_} {u_enc_2/_202_} {u_enc_2/_203_} {u_enc_2/_204_} {u_enc_2/cnt[1]} {u_enc_2/cnt[2]} {u_enc_2/cnt[3]} {u_enc_2/cnt[4]} {u_enc_2/cnt[5]} {u_enc_2/cnt[6]} {u_enc_2/cnt[7]} {u_enc_2/ctrl_s1[0]} {u_enc_2/ctrl_s1[1]} {u_enc_2/ctrl_s2[0]} {u_enc_2/ctrl_s2[1]} {u_enc_2/ctrl_s3[0]} {u_enc_2/ctrl_s3[1]} {u_enc_2/d_s1[0]} {u_enc_2/d_s1[1]} {u_enc_2/d_s1[2]} {u_enc_2/d_s1[3]} {u_enc_2/d_s1[4]} {u_enc_2/d_s1[5]} {u_enc_2/d_s1[6]} {u_enc_2/d_s1[7]} {u_enc_2/de_s1} {u_enc_2/de_s2} {u_enc_2/de_s3} {u_enc_2/delta_invert_s3[1]} {u_enc_2/delta_invert_s3[2]} {u_enc_2/delta_invert_s3[3]} {u_enc_2/delta_invert_s3[6]} {u_enc_2/delta_keep_s3[1]} {u_enc_2/delta_keep_s3[2]} {u_enc_2/delta_keep_s3[3]} {u_enc_2/delta_keep_s3[6]} {u_enc_2/disp_pos_s3} {u_enc_2/disp_zero_s3} {u_enc_2/net1} {u_enc_2/net13} {u_enc_2/net14} {u_enc_2/net15} {u_enc_2/net159} {u_enc_2/net16} {u_enc_2/net160} {u_enc_2/net161} {u_enc_2/net162} {u_enc_2/net165} {u_enc_2/net166} {u_enc_2/net167} {u_enc_2/net173} {u_enc_2/net174} {u_enc_2/net175} {u_enc_2/net176} {u_enc_2/net177} {u_enc_2/net178} {u_enc_2/net179} {u_enc_2/net180} {u_enc_2/net183} {u_enc_2/net184} {u_enc_2/net185} {u_enc_2/net186} {u_enc_2/net187} {u_enc_2/net188} {u_enc_2/net189} {u_enc_2/net190} {u_enc_2/net2} {u_enc_2/net265} {u_enc_2/net266} {u_enc_2/net288} {u_enc_2/net3} {u_enc_2/net400} {u_enc_2/net401} {u_enc_2/net412} {u_enc_2/net423} {u_enc_2/net426} {u_enc_2/net427} {u_enc_2/net428} {u_enc_2/net429} {u_enc_2/net438} {u_enc_2/net439} {u_enc_2/net445} {u_enc_2/net446} {u_enc_2/net451} {u_enc_2/net452} {u_enc_2/net453} {u_enc_2/net454} {u_enc_2/net463} {u_enc_2/net464} {u_enc_2/net465} {u_enc_2/net466} {u_enc_2/net467} {u_enc_2/net468} {u_enc_2/net469} {u_enc_2/net470} {u_enc_2/net491} {u_enc_2/net492} {u_enc_2/net493} {u_enc_2/net500} {u_enc_2/net501} {u_enc_2/net502} {u_enc_2/net503} {u_enc_2/net504} {u_enc_2/net505} {u_enc_2/net506} {u_enc_2/net519} {u_enc_2/net520} {u_enc_2/net521} {u_enc_2/net522} {u_enc_2/net523} {u_enc_2/net524} {u_enc_2/net525} {u_enc_2/net526} {u_enc_2/net527} {u_enc_2/net528} {u_enc_2/net552} {u_enc_2/net553} {u_enc_2/net558} {u_enc_2/net561} {u_enc_2/net562} {u_enc_2/net572} {u_enc_2/net576} {u_enc_2/net578} {u_enc_2/net579} {u_enc_2/net581} {u_enc_2/net585} {u_enc_2/net587} {u_enc_2/net591} {u_enc_2/net592} {u_enc_2/net597} {u_enc_2/net602} {u_enc_2/qm8_s3} {u_enc_2/qm_s2[0]} {u_enc_2/qm_s2[1]} {u_enc_2/qm_s2[2]} {u_enc_2/qm_s2[3]} {u_enc_2/qm_s2[4]} {u_enc_2/qm_s2[5]} {u_enc_2/qm_s2[6]} {u_enc_2/qm_s2[7]} {u_enc_2/qm_s2[8]} {u_enc_2/use_xnor_s1} {u_enc_2/word_invert_s3[0]} {u_enc_2/word_invert_s3[1]} {u_enc_2/word_invert_s3[2]} {u_enc_2/word_invert_s3[3]} {u_enc_2/word_invert_s3[4]} {u_enc_2/word_invert_s3[5]} {u_enc_2/word_invert_s3[6]} {u_enc_2/word_invert_s3[7]} {u_enc_2/word_invert_s3[9]} {u_enc_2/word_keep_s3[0]} {u_enc_2/word_keep_s3[1]} {u_enc_2/word_keep_s3[2]} {u_enc_2/word_keep_s3[3]} {u_enc_2/word_keep_s3[4]} {u_enc_2/word_keep_s3[5]} {u_enc_2/word_keep_s3[6]} {u_enc_2/word_keep_s3[7]} {u_ser_0/_00_} {u_ser_0/_01_[0]} {u_ser_0/_01_[1]} {u_ser_0/_01_[2]} {u_ser_0/_01_[3]} {u_ser_0/_01_[4]} {u_ser_0/_01_[5]} {u_ser_0/_01_[6]} {u_ser_0/_01_[7]} {u_ser_0/_01_[8]} {u_ser_0/_01_[9]} {u_ser_0/_02_} {u_ser_0/_03_} {u_ser_0/_04_} {u_ser_0/_05_} {u_ser_0/_06_} {u_ser_0/_07_} {u_ser_0/_08_} {u_ser_0/_09_} {u_ser_0/_10_} {u_ser_0/_11_} {u_ser_0/_12_} {u_ser_0/_13_} {u_ser_0/_14_} {u_ser_0/_15_} {u_ser_0/_16_} {u_ser_0/_17_} {u_ser_0/_18_} {u_ser_0/_20_} {u_ser_0/div_fb_q} {u_ser_0/net262} {u_ser_0/net264} {u_ser_0/net490} {u_ser_0/pix_d} {u_ser_0/pix_dd} {u_ser_0/sh[0]} {u_ser_0/sh[1]} {u_ser_0/sh[2]} {u_ser_0/sh[3]} {u_ser_0/sh[4]} {u_ser_0/sh[5]} {u_ser_0/sh[6]} {u_ser_0/sh[7]} {u_ser_0/sh[8]} {u_ser_0/sh[9]} {u_ser_1/_00_} {u_ser_1/_01_[0]} {u_ser_1/_01_[1]} {u_ser_1/_01_[2]} {u_ser_1/_01_[3]} {u_ser_1/_01_[4]} {u_ser_1/_01_[5]} {u_ser_1/_01_[6]} {u_ser_1/_01_[7]} {u_ser_1/_01_[8]} {u_ser_1/_01_[9]} {u_ser_1/_02_} {u_ser_1/_03_} {u_ser_1/_04_} {u_ser_1/_05_} {u_ser_1/_06_} {u_ser_1/_07_} {u_ser_1/_08_} {u_ser_1/_09_} {u_ser_1/_10_} {u_ser_1/_11_} {u_ser_1/_12_} {u_ser_1/_13_} {u_ser_1/_14_} {u_ser_1/_15_} {u_ser_1/_16_} {u_ser_1/_17_} {u_ser_1/_18_} {u_ser_1/_20_} {u_ser_1/div_fb_q} {u_ser_1/net259} {u_ser_1/net260} {u_ser_1/net261} {u_ser_1/net489} {u_ser_1/pix_d} {u_ser_1/pix_dd} {u_ser_1/sh[0]} {u_ser_1/sh[1]} {u_ser_1/sh[2]} {u_ser_1/sh[3]} {u_ser_1/sh[4]} {u_ser_1/sh[5]} {u_ser_1/sh[6]} {u_ser_1/sh[7]} {u_ser_1/sh[8]} {u_ser_1/sh[9]} {u_ser_2/_00_} {u_ser_2/_01_[0]} {u_ser_2/_01_[1]} {u_ser_2/_01_[2]} {u_ser_2/_01_[3]} {u_ser_2/_01_[4]} {u_ser_2/_01_[5]} {u_ser_2/_01_[6]} {u_ser_2/_01_[7]} {u_ser_2/_01_[8]} {u_ser_2/_01_[9]} {u_ser_2/_02_} {u_ser_2/_03_} {u_ser_2/_04_} {u_ser_2/_05_} {u_ser_2/_06_} {u_ser_2/_07_} {u_ser_2/_08_} {u_ser_2/_09_} {u_ser_2/_10_} {u_ser_2/_11_} {u_ser_2/_12_} {u_ser_2/_13_} {u_ser_2/_14_} {u_ser_2/_15_} {u_ser_2/_16_} {u_ser_2/_17_} {u_ser_2/_18_} {u_ser_2/_20_} {u_ser_2/div_fb_q} {u_ser_2/net256} {u_ser_2/net257} {u_ser_2/net258} {u_ser_2/net488} {u_ser_2/pix_d} {u_ser_2/pix_dd} {u_ser_2/sh[0]} {u_ser_2/sh[1]} {u_ser_2/sh[2]} {u_ser_2/sh[3]} {u_ser_2/sh[4]} {u_ser_2/sh[5]} {u_ser_2/sh[6]} {u_ser_2/sh[7]} {u_ser_2/sh[8]} {u_ser_2/sh[9]} {u_ser_clk/_00_} {u_ser_clk/_01_[0]} {u_ser_clk/_01_[1]} {u_ser_clk/_01_[2]} {u_ser_clk/_01_[3]} {u_ser_clk/_01_[4]} {u_ser_clk/_01_[5]} {u_ser_clk/_01_[6]} {u_ser_clk/_01_[7]} {u_ser_clk/_01_[8]} {u_ser_clk/_01_[9]} {u_ser_clk/_02_} {u_ser_clk/_03_} {u_ser_clk/_04_} {u_ser_clk/_05_} {u_ser_clk/_06_} {u_ser_clk/_07_} {u_ser_clk/_08_} {u_ser_clk/_09_} {u_ser_clk/_10_} {u_ser_clk/_11_} {u_ser_clk/_12_} {u_ser_clk/_13_} {u_ser_clk/_14_} {u_ser_clk/_15_} {u_ser_clk/_16_} {u_ser_clk/_17_} {u_ser_clk/_18_} {u_ser_clk/_20_} {u_ser_clk/div_fb_q} {u_ser_clk/net253} {u_ser_clk/net254} {u_ser_clk/net255} {u_ser_clk/net487} {u_ser_clk/pix_d} {u_ser_clk/pix_dd} {u_ser_clk/sh[0]} {u_ser_clk/sh[1]} {u_ser_clk/sh[2]} {u_ser_clk/sh[3]} {u_ser_clk/sh[4]} {u_ser_clk/sh[5]} {u_ser_clk/sh[6]} {u_ser_clk/sh[7]} {u_ser_clk/sh[8]} {u_ser_clk/sh[9]}]
set klt_spef_annotated 0
foreach klt_spef_net $klt_spef_nets {
    set klt_spef_have($klt_spef_net) 1
    if {[llength [get_nets -quiet $klt_spef_net]] > 0} {
        incr klt_spef_annotated
    }
}
set klt_design_total 0
set klt_design_annotated 0
set klt_design_missing {}
set klt_design_missing_limit 20
foreach klt_design_net [get_nets -quiet *] {
    if {![catch {
        set klt_pins [get_pins -quiet -of_objects $klt_design_net]
        expr {(([llength $klt_pins] == 0
                && [[sta::sta_to_db_net $klt_design_net] getTermCount] == 0)
            || ([llength $klt_pins] == 1
            && [get_property [lindex $klt_pins 0] direction] eq "output"))
            && [llength [get_ports -quiet -of_objects $klt_design_net]] == 0}
    } klt_no_load] && $klt_no_load} {continue}
    incr klt_design_total
    if {[info exists klt_spef_have([get_full_name $klt_design_net])]} {
        incr klt_design_annotated
    } elseif {[llength $klt_design_missing] < $klt_design_missing_limit} {
        lappend klt_design_missing [get_full_name $klt_design_net]
    }
}
puts "===KLT_STA_SPEF_NET_CHECK_BEGIN==="
puts "$klt_spef_annotated [llength $klt_spef_nets]"
puts "$klt_design_annotated $klt_design_total"
puts "===KLT_STA_SPEF_NET_CHECK_END==="
puts "===KLT_STA_SPEF_MISSING_NETS_BEGIN==="
foreach klt_missing_net $klt_design_missing {
    puts $klt_missing_net
}
puts "===KLT_STA_SPEF_MISSING_NETS_END==="
puts "===KLT_STA_DELAY_PRE_BEGIN==="
report_checks -path_delay min_max -digits 6 -unconstrained
puts "===KLT_STA_DELAY_PRE_END==="
puts "===KLT_STA_SPEF_READ_BEGIN==="
read_spef /home/ubuntu/GitHub/sky130-tmds-tx/.loom/worktrees/pr-28/layout/tmds_tx_digital.spef
puts "===KLT_STA_SPEF_READ_END==="
puts "===KLT_STA_DELAY_POST_BEGIN==="
report_checks -path_delay min_max -digits 6 -unconstrained
puts "===KLT_STA_DELAY_POST_END==="
puts "===KLT_STA_PARASITIC_ANNOTATION_BEGIN==="
if {[catch {report_parasitic_annotation -report_unannotated} klt_parasitic_annotation_msg]} {
  catch {report_parasitic_annotation} klt_parasitic_annotation_msg
}
puts "===KLT_STA_PARASITIC_ANNOTATION_END==="
puts "===KLT_STA_FLOATING_DRIVERS_BEGIN==="
catch {
  foreach klt_pin [get_pins -hierarchical *] {
    if {[get_property $klt_pin direction] ne "output"} {continue}
    set klt_nets [get_nets -quiet -of_objects $klt_pin]
    set klt_floating [expr {[llength $klt_nets] == 0}]
    if {!$klt_floating} {
      set klt_net [lindex $klt_nets 0]
      set klt_floating [expr {[llength [get_pins -quiet -of_objects $klt_net]] <= 1 && [llength [get_ports -quiet -of_objects $klt_net]] == 0}]
    }
    if {$klt_floating} {
      puts "KLT_FLOATING_DRIVER [get_full_name $klt_pin]"
    }
  }
} klt_floating_drivers_msg
puts "===KLT_STA_FLOATING_DRIVERS_END==="
puts "===KLT_STA_DRIVER_NETS_BEGIN==="
foreach klt_pin [get_pins -hierarchical *] {
  catch {
    if {[get_property $klt_pin direction] eq "output"} {
      set klt_nets [get_nets -quiet -of_objects $klt_pin]
      if {[llength $klt_nets] == 1} {
        set klt_n [llength [get_pins -quiet -of_objects $klt_nets]]
        if {$klt_n <= 1} {
          puts "KLT_DRIVER_NET [get_full_name $klt_pin] $klt_n [get_full_name $klt_nets]"
        }
      }
    }
  } klt_driver_nets_msg
}
puts "===KLT_STA_DRIVER_NETS_END==="
puts "===KLT_STA_CLOCK_LATENCY_BEGIN==="
catch {report_clock_latency -digits 6} klt_clock_latency_msg
puts "===KLT_STA_CLOCK_LATENCY_END==="
puts "===KLT_STA_CLOCK_SINK_COUNT_BEGIN==="
if {[catch {
        set klt_sink_clks [get_clocks clk_pix]
        if {[llength $klt_sink_clks] != 1} {
            error "get_clocks did not name exactly one clock"
        }
        llength [all_registers -clock $klt_sink_clks -clock_pins]
    } klt_sink_msg]} {
        puts "KLT_STA_CLOCK_SINK_COUNT_ERROR [string map [list \n { } \t { }] $klt_sink_msg]"
    } else {
        puts "KLT_STA_CLOCK_SINK_COUNT $klt_sink_msg"
    }
puts "===KLT_STA_CLOCK_SINK_COUNT_END==="
puts "===KLT_STA_MCP_BEGIN==="
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(0) -to $klt_mcp_to(0) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t0\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t0\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(0) -to $klt_mcp_to(0) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t0\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t0\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(1) -to $klt_mcp_to(1) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t1\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t1\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(1) -to $klt_mcp_to(1) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t1\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t1\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(2) -to $klt_mcp_to(2) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t2\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t2\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(2) -to $klt_mcp_to(2) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t2\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t2\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(3) -to $klt_mcp_to(3) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t3\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t3\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(3) -to $klt_mcp_to(3) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t3\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t3\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(4) -to $klt_mcp_to(4) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t4\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t4\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(4) -to $klt_mcp_to(4) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t4\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t4\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(5) -to $klt_mcp_to(5) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t5\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t5\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(5) -to $klt_mcp_to(5) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t5\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t5\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(6) -to $klt_mcp_to(6) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t6\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t6\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(6) -to $klt_mcp_to(6) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t6\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t6\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(7) -to $klt_mcp_to(7) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t7\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t7\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(7) -to $klt_mcp_to(7) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t7\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t7\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(8) -to $klt_mcp_to(8) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t8\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t8\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(8) -to $klt_mcp_to(8) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t8\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t8\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(9) -to $klt_mcp_to(9) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t9\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t9\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(9) -to $klt_mcp_to(9) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t9\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t9\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(10) -to $klt_mcp_to(10) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t10\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t10\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(10) -to $klt_mcp_to(10) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t10\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t10\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(11) -to $klt_mcp_to(11) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t11\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t11\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(11) -to $klt_mcp_to(11) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t11\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t11\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(12) -to $klt_mcp_to(12) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t12\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t12\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(12) -to $klt_mcp_to(12) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t12\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t12\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(13) -to $klt_mcp_to(13) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t13\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t13\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(13) -to $klt_mcp_to(13) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t13\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t13\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(14) -to $klt_mcp_to(14) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t14\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t14\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(14) -to $klt_mcp_to(14) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t14\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t14\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(15) -to $klt_mcp_to(15) -path_delay max -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t15\tmax\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t15\tmax\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
if {[catch {
    foreach klt_pe [find_timing_paths -from $klt_mcp_from(15) -to $klt_mcp_to(15) -path_delay min -group_path_count 100000 -endpoint_path_count 1] {
                puts "MCP\t15\tmin\t[expr {[$klt_pe slack] * 1e9}]\t[get_full_name [get_property $klt_pe endpoint]]"
    }
} klt_mcp_measure_msg]} {
    puts "MCPERR\t15\tmin\t[string map [list \n { } \t { }] $klt_mcp_measure_msg]"
}
puts "===KLT_STA_MCP_END==="
report_worst_slack_metric -setup
report_worst_slack_metric -hold
report_tns_metric -setup
report_tns_metric -hold
report_fmax_metric
report_power_metric
report_clock_skew_metric -setup
puts "===KLT_STA_SETUP_VIOLATIONS_BEGIN==="
report_check_types -max_delay -recovery -clock_gating_setup -violators -format end
puts "===KLT_STA_SETUP_VIOLATIONS_END==="
puts "===KLT_STA_HOLD_VIOLATIONS_BEGIN==="
report_check_types -min_delay -removal -clock_gating_hold -violators -format end
puts "===KLT_STA_HOLD_VIOLATIONS_END==="
puts "===KLT_STA_WORST_PATHS_BEGIN==="
if {[catch {
    foreach klt_path_side {max min} {
        foreach klt_pe [find_timing_paths -path_delay $klt_path_side -group_path_count 1 -endpoint_path_count 1] {
            puts "PATH\t$klt_path_side\t[$klt_pe check_role]\t[$klt_pe slack]\t[get_full_name [get_property $klt_pe startpoint]]\t[get_full_name [get_property $klt_pe endpoint]]"
        }
    }
} klt_worst_path_error]} {
    puts "ERROR\t[string map [list \n { } \t { }] $klt_worst_path_error]"
}
puts "===KLT_STA_WORST_PATHS_END==="
set_cmd_units -time ns -capacitance pF
puts "===KLT_STA_MAX_SLEW_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_slew -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MAX_SLEW_END==="
puts "===KLT_STA_MAX_CAP_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -max_capacitance -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MAX_CAP_END==="
puts "===KLT_STA_MIN_PULSE_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_pulse_width -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MIN_PULSE_END==="
puts "===KLT_STA_MIN_PERIOD_BEGIN==="
set klt_elec_rep {}
if {[catch {
  sta::redirect_string_begin
  report_check_types -min_period -violators -digits 5
  set klt_elec_rep [sta::redirect_string_end]
} klt_elec_msg]} {
  catch {sta::redirect_string_end}
  puts "KLT_ELECTRICAL_UNSUPPORTED"
} else {
  foreach klt_elec_line [split $klt_elec_rep "\n"] {
    puts $klt_elec_line
    if {[string match "*(VIOLATED)*" $klt_elec_line]} {
      if {[catch {lindex $klt_elec_line 0} klt_elec_pin]} {
        set klt_elec_pin [lindex [split [string trim $klt_elec_line]] 0]
      }
      set klt_elec_obj [get_pins -quiet $klt_elec_pin]
      if {[llength $klt_elec_obj]} {
        set klt_elec_net [get_nets -quiet -of_objects $klt_elec_obj]
        set klt_elec_net_name [expr {[llength $klt_elec_net] ? [get_full_name $klt_elec_net] : $klt_elec_pin}]
      } else {
        set klt_elec_net_name $klt_elec_pin
      }
      puts "KLT_ELECTRICAL_NET $klt_elec_pin $klt_elec_net_name"
    }
  }
  puts "KLT_ELECTRICAL_OK"
}
puts "===KLT_STA_MIN_PERIOD_END==="
puts "===KLT_STA_GENERATED_CLOCKS_BEGIN==="
foreach name {klt_gen_clk_0 klt_gen_clk_1 klt_gen_clk_2 klt_gen_clk_3} {
    set clock [get_clocks -quiet $name]
    set period ""; set count ""
    if {[llength $clock] == 1} {
        if {[catch {get_property $clock period} period]} {set period {}}
        if {[catch {llength [all_registers -clock $clock]} count]} {
            set count {}
        }
    }
    puts [join [list $name $period $count] "\t"]
}
puts "===KLT_STA_GENERATED_CLOCKS_END==="
puts "===KLT_STA_CONSTRAINT_COMPLETENESS_BEGIN==="
foreach {klt_cc_check klt_cc_flags} {unconstrained_endpoints {0 0 0 0 1 0 0} unclocked_registers {0 0 0 1 0 0 0}} {
    if {[catch {
        set klt_cc_pins {}
        foreach klt_cc_record [sta::check_timing_cmd {*}$klt_cc_flags] {
            lappend klt_cc_pins {*}[lrange $klt_cc_record 1 end]
        }
        puts "CHECK\t$klt_cc_check\t[llength $klt_cc_pins]"
        foreach klt_cc_pin [lrange $klt_cc_pins 0 19] {
            puts "ITEM\t$klt_cc_check\t[string map [list \n { } \t { }] $klt_cc_pin]"
        }
    } klt_cc_error]} {
        puts "ERROR\t$klt_cc_check\t[string map [list \n { } \t { }] $klt_cc_error]"
    }
}
puts "===KLT_STA_CONSTRAINT_COMPLETENESS_END==="
