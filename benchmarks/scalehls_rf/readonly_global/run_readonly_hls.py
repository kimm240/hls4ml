from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-readonly-global')
p=root/'hls_readonly';p.mkdir(exist_ok=False)
(p/'run.tcl').write_text('''open_project -reset global_prj
set_top global_test
add_files ../readonly_generated.cpp
add_files -tb ../readonly_test.cpp
open_solution -reset solution1 -flow_target vivado
set_part {xczu7ev-ffvc1156-2-e}
create_clock -period 10
csim_design
csynth_design
cosim_design -rtl verilog
exit
''')
record={'status':'running','scope':'ScaleHLS-generated small read-only global kernel; C, HLS synthesis and RTL cosimulation','target':'xczu7ev-ffvc1156-2-e','clock_ns':10}
(p/'result.json').write_text(json.dumps(record,indent=2)+'\n')
t=time.monotonic()
with (p/'hls.log').open('w') as log:
 proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && vitis_hls -f run.tcl'],cwd=p,stdout=log,stderr=subprocess.STDOUT)
record.update(exit_code=proc.returncode,wall_seconds=time.monotonic()-t)
report=p/'global_prj/solution1/sim/report/global_test_cosim.rpt'
log=(p/'hls.log').read_text(errors='replace')
record['csynth_report_present']=(p/'global_prj/solution1/syn/report/global_test_csynth.rpt').is_file()
record['cosim_report_present']=report.is_file()
record['native_test_passed']='PASS 400 values' in log
if report.is_file():record['cosim_report']=report.read_text(errors='replace')
record['status']='completed' if proc.returncode==0 and record['csynth_report_present'] and record['cosim_report_present'] and 'Pass' in record.get('cosim_report','') and record['native_test_passed'] else 'failed_or_incomplete'
(p/'result.json').write_text(json.dumps(record,indent=2)+'\n')
