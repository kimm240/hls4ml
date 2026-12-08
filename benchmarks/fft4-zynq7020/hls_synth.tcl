read_verilog [glob hls_project/solution1/syn/verilog/*.v]
synth_design -top fft4 -part xc7z020clg400-1 -mode out_of_context
if { [llength [get_ports -quiet ap_clk]] } { create_clock -name ap_clk -period 10 [get_ports ap_clk] }
report_utilization -file hls_utilization.rpt
report_timing_summary -file hls_timing.rpt
exit
