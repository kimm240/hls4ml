open_project firstconv_hls_project
set_top euro_firstconv
add_files firstconv.cpp
add_files -tb firstconv_tb.cpp
add_files -tb input.bin
add_files -tb weight.bin
add_files -tb expected.bin
open_solution solution1 -flow_target vivado
set_part xczu7ev-ffvc1156-2-e
create_clock -period 10 -name default
set t0 [clock seconds]
csim_design
puts "DIRECT_CSIM_PASS elapsed_seconds=[expr {[clock seconds] - $t0}]"
set t1 [clock seconds]
csynth_design
puts "DIRECT_CSYNTH_PASS elapsed_seconds=[expr {[clock seconds] - $t1}]"
exit
