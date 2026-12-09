set origin /home/user/ai-toolchain-benchmark-20261208
set out $origin/radioml_vgg10/ooc_synth
open_project $origin/finn_build_vgg10_rtlsim/vivado_stitch_proj_1l9qfgt6/finn_vivado_stitch_proj.xpr
set bd [get_files */finn_design.bd]
if {[llength $bd] != 1} {error "Expected exactly one block design, got [llength $bd]"}
set_property SYNTH_CHECKPOINT_MODE Hierarchical $bd
add_files -fileset constrs_1 -norecurse $out/clock.xdc
set_property top finn_design_wrapper [current_fileset]
set_property -name {STEPS.SYNTH_DESIGN.ARGS.MORE OPTIONS} -value {-mode out_of_context} -objects [get_runs synth_1]
set_param general.maxThreads 4
launch_runs synth_1 -jobs 4
wait_on_run synth_1
set result [get_property STATUS [get_runs synth_1]]
puts "SYNTH_RUN_STATUS $result"
if {![string match "*Complete*" $result]} {error "Synthesis run did not complete: $result"}
open_run synth_1
report_utilization -file $out/utilization.rpt
report_timing_summary -file $out/timing_summary.rpt
write_checkpoint -force $out/synth.dcp
puts "OOC_SYNTH_COMPLETED"
exit
