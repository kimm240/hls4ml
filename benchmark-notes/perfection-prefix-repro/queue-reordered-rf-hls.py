from pathlib import Path
import json,os,subprocess,time,shutil
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/scalehls_stable_read_fc_interchange_20261210'
native=p/'rf_patched_native_result.json'
out=p/'rf_full_hls';out.mkdir(exist_ok=False)
status=out/'result.json'
def write(**x): status.write_text(json.dumps(x,indent=2)+'\n')
def alive(pid):
 try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
write(status='waiting_for_prior_implementation',native_pid=298295)
while alive(298295):time.sleep(15)
r=json.loads(native.read_text())
if r.get('status')!='completed':write(status='not_started',reason='generated C++ did not pass all native checks',native_result=r);raise SystemExit(1)
write(status='waiting_for_memory',minimum_available_gib=38,native_result=r)
while True:
 mem=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
 if mem>=38*1024*1024:break
 time.sleep(30)
shutil.copy2(p/'generated.cpp',out/'design.cpp')
# Fixtures are independently produced from QONNX for the same 220 inputs.
shutil.copy2(root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',out/'inputs.txt')
shutil.copy2(root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',out/'expected.txt')
tb='''#include <ap_int.h>\n#include <fstream>\n#include <iostream>\nvoid rf_integer8(ap_int<8>[256],ap_int<32>[11]);\nint main(){std::ifstream fi("%s"),fe("%s");if(!fi||!fe)return 2;for(int s=0;s<5;s++){ap_int<8>x[256];ap_int<32>y[11];int v;for(int i=0;i<256;i++){if(!(fi>>v))return 3;x[i]=v;}rf_integer8(x,y);for(int i=0;i<11;i++){if(!(fe>>v))return 4;if(y[i].to_int()!=v){std::cerr<<"Mismatch "<<s<<" "<<i<<" got "<<y[i]<<" expected "<<v<<"\\n";return 1;}}}std::cout<<"PASS 5 samples 55 outputs\\n";return 0;}\n'''%(out/'inputs.txt',out/'expected.txt')
(out/'tb.cpp').write_text(tb)
(out/'run.tcl').write_text('''open_project -reset rf_scalehls_prj
set_top rf_integer8
add_files design.cpp
add_files -tb tb.cpp
open_solution -reset solution1 -flow_target vivado
set_part {xczu7ev-ffvc1156-2-e}
create_clock -period 10
csim_design
csynth_design
cosim_design -rtl verilog
exit
''')
write(status='hls_running',scope='full RF graph, 5 QONNX inputs; native HLS, synthesis, RTL cosimulation',native_result=r)
t=time.monotonic()
with (out/'hls.log').open('w') as log:
 proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && ulimit -s unlimited && vitis_hls -f run.tcl'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
log=(out/'hls.log').read_text(errors='replace');rep=out/'rf_scalehls_prj/solution1/sim/report/rf_integer8_cosim.rpt';synth=out/'rf_scalehls_prj/solution1/syn/report/rf_integer8_csynth.rpt'
cosim=rep.read_text(errors='replace') if rep.exists() else ''
write(status='completed' if proc.returncode==0 and 'C/RTL co-simulation finished: PASS' in log and 'PASS 5 samples 55 outputs' in log and synth.exists() and 'Pass' in cosim else 'failed_or_incomplete',exit_code=proc.returncode,wall_seconds=time.monotonic()-t,csynth_report_present=synth.exists(),cosim_report=cosim,native_result=r)
