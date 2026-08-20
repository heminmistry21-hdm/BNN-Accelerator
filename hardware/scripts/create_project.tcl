# Rebuild the Vivado project from source.
# Run from the repository root:
#   vivado -mode batch -source hardware/scripts/create_project.tcl

set script_dir [file dirname [file normalize [info script]]]
set repo_dir [file normalize [file join $script_dir .. ..]]
set project_dir [file join $repo_dir build vivado]

create_project bnn_accelerator $project_dir -part xc7a35tcpg236-1 -force
set_property target_language Verilog [current_project]
set_property simulator_language Mixed [current_project]

add_files -norecurse [glob [file join $repo_dir hardware rtl *.v]]
add_files -fileset constrs_1 -norecurse \
    [file join $repo_dir hardware constraints basys3.xdc]
add_files -fileset sim_1 -norecurse \
    [file join $repo_dir hardware tb tb_BNN.v]

set memory_files [glob [file join $repo_dir hardware mem *.hex]]
add_files -norecurse $memory_files
set_property file_type {Memory Initialization Files} [get_files $memory_files]

set_property top top_BNN [get_filesets sources_1]
set_property top tb_BNN [get_filesets sim_1]
set_property verilog_define {SIMULATION} [get_filesets sim_1]

create_ip -name clk_wiz -vendor xilinx.com -library ip \
    -module_name clk_wiz_0 -dir [file join $project_dir ip]
set_property -dict [list \
    CONFIG.PRIM_IN_FREQ {100.000} \
    CONFIG.CLKOUT1_REQUESTED_OUT_FREQ {25.000} \
    CONFIG.USE_LOCKED {false} \
    CONFIG.USE_RESET {false}] [get_ips clk_wiz_0]
generate_target all [get_ips clk_wiz_0]

update_compile_order -fileset sources_1
update_compile_order -fileset sim_1
puts "Project created at: $project_dir"
