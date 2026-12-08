open_project -reset rf_resnet_prj
set_top rf_resnet
add_files rf_resnet.cpp
add_files -tb tb.cpp -cflags "-I."
open_solution -reset solution1 -flow_target vivado
set_part xc7z020clg400-1
create_clock -period 16 -name default
csim_design
csynth_design
cosim_design -rtl verilog
exit
