open_project -reset probe_prj
set_top probe
add_files probe.cpp
add_files -tb tb.cpp
open_solution -reset sol
set_part {xc7z020clg400-1}
create_clock -period 40
csim_design
csynth_design
cosim_design -rtl verilog
exit
