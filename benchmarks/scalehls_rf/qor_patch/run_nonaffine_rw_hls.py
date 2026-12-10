from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-qor-nonaffine')
p=root/'hls_nonaffine_rw';p.mkdir(exist_ok=False)
(p/'run.tcl').write_text('''open_project -reset nonaffine_rw_prj
set_top nonaffine_rw
add_files ../nonaffine_rw_generated.cpp
add_files -tb ../nonaffine_rw_test.cpp
open_solution -reset solution1 -flow_target vivado
set_part {xczu7ev-ffvc1156-2-e}
create_clock -period 10
csim_design
csynth_design
cosim_design -rtl verilog
exit
''')
record={'status':'running','scope':'ScaleHLS-generated small non-affine read/write kernel; C, HLS synthesis and RTL cosimulation','target':'xczu7ev-ffvc1156-2-e','clock_ns':10}
(p/'result.json').write_text(json.dumps(record,indent=2)+'\n')
t=time.monotonic()
with (p/'hls.log').open('w') as log:
 proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && vitis_hls -f run.tcl'],cwd=p,stdout=log,stderr=subprocess.STDOUT)
record.update(exit_code=proc.returncode,wall_seconds=time.monotonic()-t)
report=p/'nonaffine_rw_prj/solution1/sim/report/nonaffine_rw_cosim.rpt'
log=(p/'hls.log').read_text(errors='replace')
record['csynth_report_present']=(p/'nonaffine_rw_prj/solution1/syn/report/nonaffine_rw_csynth.rpt').is_file()
record['cosim_report_present']=report.is_file()
record['native_test_passed']='PASS 3200 output and 3200 memory values across 200 transactions' in log
if report.is_file():record['cosim_report']=report.read_text(errors='replace')
record['status']='completed' if proc.returncode==0 and record['csynth_report_present'] and record['cosim_report_present'] and 'Pass' in record.get('cosim_report','') and record['native_test_passed'] else 'failed_or_incomplete'
(p/'result.json').write_text(json.dumps(record,indent=2)+'\n')
