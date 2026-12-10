from pathlib import Path
import json,hashlib,shutil,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208')
src=root/'rf/direct_integer8_static_bounds_20261210'
out=root/'rf/zynq7_rf_axilite_20261210';out.mkdir(exist_ok=False)
r={'status':'preparing','scope':'same integer RF graph and weights, xc7z020clg400-1 target, AXI-Lite arrays, 25 MHz requested; no board execution yet'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 for f in ['rf_integer8.hpp','weights.h','tb.cpp','fixtures.txt']:shutil.copy2(src/f,out/f)
 code=(src/'rf_integer8.cpp').read_text()
 for line in ['    #pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem_in depth=256\n','    #pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem_out depth=11\n']:
  if code.count(line)!=1:raise RuntimeError('unexpected interface pragma')
  code=code.replace(line,'')
 for p in ['#pragma HLS INTERFACE s_axilite port=input bundle=control','#pragma HLS INTERFACE s_axilite port=output bundle=control','#pragma HLS INTERFACE s_axilite port=return bundle=control']:
  if code.count(p)!=1:raise RuntimeError('AXI-Lite pragma missing')
 (out/'rf_integer8.cpp').write_text(code)
 (out/'run.tcl').write_text('''open_project -reset rf_zynq7_prj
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
''')
 r.update(status='native_check',hashes={f:hashlib.sha256((out/f).read_bytes()).hexdigest() for f in ['rf_integer8.cpp','rf_integer8.hpp','weights.h','tb.cpp','fixtures.txt']});save();t=time.monotonic()
 cmd=['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(out/'rf_integer8.cpp'),str(out/'tb.cpp'),'-o',str(out/'native_test')]
 with (out/'native_compile.log').open('w') as f:p=subprocess.run(cmd,cwd=out,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode:raise RuntimeError('native compile failed')
 with (out/'native_test.log').open('w') as f:p=subprocess.run([str(out/'native_test')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
 if p.returncode or 'PASS: 5 samples, all 55 integer outputs matched QONNX' not in (out/'native_test.log').read_text():raise RuntimeError('native correctness failed')
 r.update(status='native_passed_hls_not_started',native_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e))
save()
