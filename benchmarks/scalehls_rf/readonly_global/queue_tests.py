from pathlib import Path
import json,subprocess,time
p=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-readonly-global')
out=p/'test_result.json'
def save(r):out.write_text(json.dumps(r,indent=2)+'\n')
r={'status':'waiting_for_build','ninja_pid':264370};save(r)
def alive(pid):
 try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
while alive(264370):time.sleep(15)
opt=p/'build-global/bin/scalehls-global-opt';trans=p/'build-global/bin/scalehls-global-translate'
if not opt.exists() or not trans.exists():r.update(status='build_failed_or_incomplete');save(r);raise SystemExit(1)
cfg='/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
r.update(status='testing');save(r)
for kind in ('readonly','declared_constant','mutable'):
 with (p/f'{kind}_optimized.mlir').open('w') as fo,(p/f'{kind}_optimized.log').open('w') as fe:
  proc=subprocess.run([str(opt),str(p/f'{kind}.mlir'),f'-scalehls-dse-pipeline=top-func=global_test target-spec={cfg}'],cwd=p,stdout=fo,stderr=fe)
 r[kind+'_exit']=proc.returncode;save(r)
 if kind!='mutable' and proc.returncode: r.update(status='positive_test_failed');save(r);raise SystemExit(1)
 if kind=='mutable' and (proc.returncode==0 or proc.returncode<0):r.update(status='mutable_not_safely_rejected');save(r);raise SystemExit(1)
with (p/'readonly_dce.mlir').open('w') as fo,(p/'readonly_dce.log').open('w') as fe:
 proc=subprocess.run([str(opt),str(p/'readonly_optimized.mlir'),'--symbol-dce'],cwd=p,stdout=fo,stderr=fe)
if proc.returncode:r.update(status='symbol_dce_failed');save(r);raise SystemExit(1)
with (p/'readonly_generated.cpp').open('w') as fo,(p/'readonly_translate.log').open('w') as fe:
 proc=subprocess.run([str(trans),'-scalehls-emit-hlscpp',str(p/'readonly_dce.mlir')],cwd=p,stdout=fo,stderr=fe)
if proc.returncode:r.update(status='translation_failed');save(r);raise SystemExit(1)
source='''#include <ap_int.h>\n#include <iostream>\nvoid global_test(ap_int<32> a[4],ap_int<32> b[4]);\nint main(){ap_int<32>a[4],b[4];for(int t=0;t<100;t++){for(int i=0;i<4;i++)a[i]=t*3-i;global_test(a,b);for(int i=0;i<4;i++)if(b[i].to_int()!=a[i].to_int()+i+1)return 1;}std::cout<<"PASS 400 values\\n";}\n'''
(p/'readonly_test.cpp').write_text(source)
with (p/'readonly_build.log').open('w') as log:
 proc=subprocess.run(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'readonly_generated.cpp'),str(p/'readonly_test.cpp'),'-o',str(p/'readonly_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
if proc.returncode:r.update(status='native_compile_failed');save(r);raise SystemExit(1)
with (p/'readonly_test.log').open('w') as log:proc=subprocess.run([str(p/'readonly_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
r.update(status='passed' if proc.returncode==0 else 'native_test_failed',native_exit=proc.returncode);save(r)
