from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'engines/scalehls-reduction-private';status=p/'nested_test_result.json';pid=276694
r={'status':'waiting_for_build','ninja_pid':pid};status.write_text(json.dumps(r,indent=2)+'\n')
def alive(n):
 try:return Path(f'/proc/{n}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
while alive(pid):time.sleep(10)
opt=p/'build-private/bin/scalehls-private-opt';trans=p/'build-private/bin/scalehls-private-translate';cgeist=root/'engines/scalehls/polygeist/build-benchmark/bin/cgeist';cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
steps=[([str(cgeist),str(p/'fc_nested.c'),'-function=fc_nested','-S','-memref-fullrank','-raise-scf-to-affine'],p/'nested_input.mlir'),([str(opt),str(p/'nested_input.mlir'),f'-scalehls-dse-pipeline=top-func=fc_nested target-spec={cfg}'],p/'nested_opt.mlir'),([str(trans),'-scalehls-emit-hlscpp',str(p/'nested_opt.mlir')],p/'nested_generated.cpp'),(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'nested_generated.cpp'),str(p/'fc_nested_tb.cpp'),'-o',str(p/'nested_exec')],p/'nested_compile.out'),([str(p/'nested_exec')],p/'nested_run.out')]
r['status']='testing'
for i,(cmd,path) in enumerate(steps):
 with path.open('w') as fo,(p/f'nested_step{i}.log').open('w') as fe:c=subprocess.run(cmd,cwd=p,stdout=fo,stderr=fe)
 r[f'step{i}_exit']=c.returncode
 if c.returncode:r.update(status='failed',failed_step=i);status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
r['status']='nested_native_passed';status.write_text(json.dumps(r,indent=2)+'\n')
full=root/'rf/scalehls_integer8_mark_constants_20261210/frontend.mlir'
with (p/'full_rf_v2_pre.mlir').open('w') as fo,(p/'full_rf_v2_pre.log').open('w') as fe:c=subprocess.run([str(opt),str(full),'-scalehls-func-preprocess=top-func=rf_integer8','-scalehls-materialize-reduction'],cwd=p,stdout=fo,stderr=fe)
r.update(full_rf_pre_exit=c.returncode,status='full_preprocess_passed' if c.returncode==0 else 'full_preprocess_rejected');status.write_text(json.dumps(r,indent=2)+'\n')
