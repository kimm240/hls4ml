set_param general.maxThreads 2
set_param board.repoPaths [list [file normalize board_files]]
create_project rf_board ./vivado -part xc7z020clg400-1 -force
set_property board_part digilentinc.com:arty-z7-20:part0:1.1 [current_project]
set_property ip_repo_paths [list [file normalize rf_integer8/hls/impl/ip]] [current_project]
update_ip_catalog
create_bd_design system
create_bd_cell -type ip -vlnv xilinx.com:ip:processing_system7:* ps
apply_bd_automation -rule xilinx.com:bd_rule:processing_system7 -config {make_external {FIXED_IO, DDR} apply_board_preset {1}} [get_bd_cells ps]
set_property -dict [list CONFIG.PCW_USE_M_AXI_GP0 {1} CONFIG.PCW_EN_CLK0_PORT {1} CONFIG.PCW_FPGA0_PERIPHERAL_FREQMHZ {25}] [get_bd_cells ps]
create_bd_cell -type ip -vlnv xilinx.com:ip:axi_interconnect:* ic
set_property -dict [list CONFIG.NUM_MI {1} CONFIG.NUM_SI {1}] [get_bd_cells ic]
create_bd_cell -type ip -vlnv xilinx.com:ip:proc_sys_reset:* rst
create_bd_cell -type ip -vlnv xilinx.com:hls:rf_integer8:* accel
connect_bd_intf_net [get_bd_intf_pins ps/M_AXI_GP0] [get_bd_intf_pins ic/S00_AXI]
connect_bd_intf_net [get_bd_intf_pins ic/M00_AXI] [get_bd_intf_pins accel/s_axi_control]
connect_bd_net [get_bd_pins ps/FCLK_CLK0] [get_bd_pins ps/M_AXI_GP0_ACLK] [get_bd_pins ic/ACLK] [get_bd_pins ic/S00_ACLK] [get_bd_pins ic/M00_ACLK] [get_bd_pins rst/slowest_sync_clk] [get_bd_pins accel/ap_clk]
connect_bd_net [get_bd_pins ps/FCLK_RESET0_N] [get_bd_pins rst/ext_reset_in]
connect_bd_net [get_bd_pins rst/peripheral_aresetn] [get_bd_pins ic/ARESETN] [get_bd_pins ic/S00_ARESETN] [get_bd_pins ic/M00_ARESETN] [get_bd_pins accel/ap_rst_n]
assign_bd_address
validate_bd_design
puts "RESET_POLARITY_CONFIG [get_property CONFIG.C_EXT_RESET_HIGH [get_bd_cells rst]]"
puts "PS_GP0_MHZ [get_property CONFIG.PCW_M_AXI_GP0_FREQMHZ [get_bd_cells ps]]"
puts "FCLK0_HZ [get_property CONFIG.FREQ_HZ [get_bd_pins ps/FCLK_CLK0]]"
foreach s [get_bd_addr_segs -of_objects [get_bd_addr_spaces ps/Data]] {puts "ADDRESS $s OFFSET=[get_property OFFSET $s] RANGE=[get_property RANGE $s]"}
save_bd_design
make_wrapper -files [get_files system.bd] -top
add_files -norecurse [glob ./vivado/rf_board.gen/sources_1/bd/system/hdl/system_wrapper.v]
set_property top system_wrapper [current_fileset]
update_compile_order -fileset sources_1
puts "HLS_BD_VALIDATION_PASS"
