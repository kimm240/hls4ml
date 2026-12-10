from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'engines/scalehls-reduction-guard';ref=root/'engines/scalehls-qor-nonaffine';status=p/'test_result_retry.json';pid=270109
r={'status':'waiting_for_build','ninja_pid':pid};status.write_text(json.dumps(r,indent=2)+'\n')
def alive(n):
 try:return Path(f'/proc/{n}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
while alive(pid):time.sleep(15)
opt=p/'build-reduction/bin/scalehls-reduction-opt';trans=p/'build-reduction/bin/scalehls-reduction-translate'
if not opt.exists() or not trans.exists():r['status']='build_failed_or_incomplete';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
for name,fixture in [('unsafe',ref/'fc_repro.mlir'),('interchanged',ref/'fc_repro_interchanged.mlir')]:
 with (p/f'{name}.mlir').open('w') as fo,(p/f'{name}.log').open('w') as fe:
  c=subprocess.run([str(opt),str(fixture),f'-scalehls-dse-pipeline=top-func=fc_repro target-spec={cfg}'],cwd=p,stdout=fo,stderr=fe)
 r[name+'_exit']=c.returncode;r[name+'_diagnostic']=(p/f'{name}.log').read_text(errors='replace')[:500]
 if name=='unsafe' and (c.returncode<=0 or 'requires private accumulators' not in r[name+'_diagnostic']):r['status']='unsafe_not_rejected';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
 if name=='interchanged' and c.returncode:r['status']='control_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
with (p/'interchanged.cpp').open('w') as fo,(p/'translate.log').open('w') as fe:c=subprocess.run([str(trans),'-scalehls-emit-hlscpp',str(p/'interchanged.mlir')],cwd=p,stdout=fo,stderr=fe)
if c.returncode:r['status']='translate_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
with (p/'compile.log').open('w') as log:c=subprocess.run(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'interchanged.cpp'),str(ref/'fc_repro_tb.cpp'),'-o',str(p/'regression_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
if c.returncode:r['status']='native_compile_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
with (p/'native.log').open('w') as log:c=subprocess.run([str(p/'regression_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
r.update(status='passed' if c.returncode==0 else 'native_failed',native_exit=c.returncode);status.write_text(json.dumps(r,indent=2)+'\n')
