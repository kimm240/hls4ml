set out /home/user/ai-toolchain-benchmark-20261208/radioml_vgg10/ooc_synth
open_checkpoint $out/synth.dcp
if {[llength [get_clocks -quiet ap_clk]] != 1} {
    error "Expected one ap_clk timing constraint from synthesized design"
}
set_param general.maxThreads 4
opt_design
place_design
route_design
report_utilization -file $out/routed_utilization.rpt
report_timing_summary -file $out/routed_timing_summary.rpt
write_checkpoint -force $out/routed.dcp
puts "OOC_ROUTE_COMPLETED"
exit
