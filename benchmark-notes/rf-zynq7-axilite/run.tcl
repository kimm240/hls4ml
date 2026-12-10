open_project -reset rf_zynq7_prj
set_top rf_integer8
add_files rf_integer8.cpp
add_files -tb tb.cpp
add_files -tb fixtures.txt
open_solution -reset solution1 -flow_target vivado
set_part {xc7z020clg400-1}
create_clock -period 40
csim_design
csynth_design
cosim_design -rtl verilog
export_design -rtl verilog -format ip_catalog
exit
