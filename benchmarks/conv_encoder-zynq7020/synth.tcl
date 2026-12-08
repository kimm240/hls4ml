read_verilog -sv conv_encoder_rtl.sv
synth_design -top conv_encoder_rtl -part xc7z020clg400-1 -mode out_of_context
create_clock -name clk -period 10 [get_ports clk]
report_utilization -file rtl_utilization.rpt
report_timing_summary -file rtl_timing.rpt
exit
