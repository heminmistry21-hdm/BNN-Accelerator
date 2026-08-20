# Create the project if needed, launch behavioral simulation, and run to $finish.
set script_dir [file dirname [file normalize [info script]]]
set repo_dir [file normalize [file join $script_dir .. ..]]
set project_file [file join $repo_dir build vivado bnn_accelerator.xpr]

if {![file exists $project_file]} {
    source [file join $script_dir create_project.tcl]
} else {
    open_project $project_file
}

launch_simulation
run all
close_sim
close_project
