open_project -reset hls_project
set_top conv_encoder
add_files conv_encoder.cpp
add_files -tb test.cpp
open_solution -reset solution1 -flow_target vivado
set_part {xc7z020clg400-1}
create_clock -period 10
csim_design
csynth_design
cosim_design -rtl verilog
exit
