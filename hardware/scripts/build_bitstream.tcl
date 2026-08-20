# Synthesize, implement, and generate a Basys 3 bitstream.
set script_dir [file dirname [file normalize [info script]]]
set repo_dir [file normalize [file join $script_dir .. ..]]
set project_dir [file join $repo_dir build vivado]
set project_file [file join $repo_dir build vivado bnn_accelerator.xpr]

if {![file exists $project_file]} {
    source [file join $script_dir create_project.tcl]
} else {
    open_project $project_file
}

launch_runs synth_1 -jobs 8
wait_on_run synth_1
if {[get_property PROGRESS [get_runs synth_1]] ne "100%"} {
    error "Synthesis failed"
}

launch_runs impl_1 -to_step write_bitstream -jobs 8
wait_on_run impl_1
if {[get_property PROGRESS [get_runs impl_1]] ne "100%"} {
    error "Implementation or bitstream generation failed"
}

file mkdir [file join $repo_dir build]
file copy -force \
    [file join $project_dir bnn_accelerator.runs impl_1 top_BNN.bit] \
    [file join $repo_dir build top_BNN_basys3.bit]
puts "Bitstream: [file join $repo_dir build top_BNN_basys3.bit]"
close_project
