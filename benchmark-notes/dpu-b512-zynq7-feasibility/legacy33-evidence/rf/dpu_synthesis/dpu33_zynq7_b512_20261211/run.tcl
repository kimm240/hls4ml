set_param general.maxThreads 2
create_project dpu33_project ./project -part xc7z020clg400-1
set_property ip_repo_paths [list [file normalize ../dpu33_official_v1_3_20261211/dpu_ip/DPUCZDX8G_v3_3_0]] [current_project]
update_ip_catalog
set defs [get_ipdefs -all -quiet xilinx.com:ip:DPUCZDX8G:3.3]
puts "IP_DEFINITIONS $defs"
if {[llength $defs] != 1} {error "Expected one DPUCZDX8G 3.3 IP definition"}
create_ip -vlnv [lindex $defs 0] -module_name dpu33
set_property -dict [list CONFIG.ARCH {512} CONFIG.VER_CHIP_PART {1} CONFIG.VER_DPU_NUM {1}] [get_ips dpu33]
foreach p {CONFIG.ARCH CONFIG.VER_CHIP_PART CONFIG.VER_DPU_NUM} {puts "IP_CONFIG $p [get_property $p [get_ips dpu33]]"}
if {[get_property CONFIG.ARCH [get_ips dpu33]] ne "512"} {error "B512 config was not retained"}
generate_target all [get_ips dpu33]
create_ip_run [get_ips dpu33]
launch_runs dpu33_synth_1 -jobs 1
wait_on_run dpu33_synth_1
set s [get_property STATUS [get_runs dpu33_synth_1]]
puts "SYNTH_STATUS $s"
if {![string match {*Complete*} $s]} {error "synthesis failed"}
open_run dpu33_synth_1
report_utilization -file utilization.rpt
set bb [get_cells -quiet -hierarchical -filter {IS_BLACKBOX == 1}]
puts "AUDIT_BLACKBOX_COUNT [llength $bb]"
foreach c $bb {puts "AUDIT_BLACKBOX $c REF=[get_property REF_NAME $c]"}
puts "DPU33_SYNTH_AUDIT_FINISHED"
exit
