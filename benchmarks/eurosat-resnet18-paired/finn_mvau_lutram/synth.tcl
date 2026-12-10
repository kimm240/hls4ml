open_project lutram_project
set_top MVAU_hls_4
add_files top_MVAU_hls_4.cpp -cflags "-std=c++14 -I$::env(FINN_ROOT)/deps/finn-hlslib -I$::env(FINN_ROOT)/custom_hls"
open_solution sol1
set_part xczu7ev-ffvc1156-2-e
set_param hls.enable_hidden_option_error false
config_compile -disable_unroll_code_size_check -pipeline_style flp
config_interface -m_axi_addr64
config_rtl -module_auto_prefix
config_rtl -deadlock_detection none
create_clock -period 10 -name default
csynth_design
exit
