set base /home/user/ai-toolchain-benchmark-20261208/rf/dpu_synthesis/ref_design/DPUCZDX8G_VAI_v3.0
set hdl $base/dpu_ip
set run /home/user/ai-toolchain-benchmark-20261208/rf/dpu_synthesis/b4096_ooc
file mkdir $run
cd $run
file copy -force $base/prj/Vitis/dpu_settings/DPUCZDX8G_ISA1_B4096.vh dpu_conf.vh
create_project dpu_ooc $run/project -part xczu7ev-ffvc1156-2-e -force
add_files -norecurse [glob $hdl/Vitis/dpu/hdl/*.v $hdl/Vitis/dpu/inc/*.vh $hdl/DPUCZDX8G_*/hdl/DPUCZDX8G_*_dpu.sv $hdl/DPUCZDX8G_*/inc/arch_para.vh $hdl/DPUCZDX8G_*/inc/function.vh $run/dpu_conf.vh]
set_property include_dirs [list $run $hdl/Vitis/dpu/inc $hdl/DPUCZDX8G_v4_1_0/inc] [current_fileset]
set_property top DPUCZDX8G [current_fileset]
update_compile_order -fileset sources_1
synth_design -top DPUCZDX8G -part xczu7ev-ffvc1156-2-e -mode out_of_context
report_utilization -hierarchical -file $run/utilization_hier.rpt
report_utilization -file $run/utilization.rpt
write_checkpoint -force $run/dpu_synth.dcp
exit
