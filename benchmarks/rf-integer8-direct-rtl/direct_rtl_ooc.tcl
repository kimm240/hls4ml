set_param general.maxThreads 4
set t0 [clock milliseconds]
read_verilog -sv rf_integer8_rtl.sv
synth_design -top rf_integer8_rtl -part xczu7ev-ffvc1156-2-e -mode out_of_context
create_clock -period 10.000 [get_ports clk]
report_utilization -file utilization_synth.rpt
report_timing_summary -file timing_synth.rpt
write_checkpoint -force synth.dcp
set t1 [clock milliseconds]
puts "SYNTH_WALL_SECONDS=[expr {($t1-$t0)/1000.0}]"
opt_design
place_design
route_design
set t2 [clock milliseconds]
report_utilization -file utilization_routed.rpt
report_timing_summary -file timing_routed.rpt
write_checkpoint -force routed.dcp
puts "IMPLEMENT_WALL_SECONDS=[expr {($t2-$t1)/1000.0}]"
puts "TOTAL_WALL_SECONDS=[expr {($t2-$t0)/1000.0}]"
puts "RTL_OOC_PASS"
exit
