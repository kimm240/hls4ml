from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'engines/scalehls-reduction-private';ref=root/'engines/scalehls-qor-nonaffine';status=p/'test_result_v2.json';pid=276694
r={'status':'waiting_for_build','ninja_pid':pid};status.write_text(json.dumps(r,indent=2)+'\n')
def alive(n):
 try:return Path(f'/proc/{n}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
while alive(pid):time.sleep(15)
opt=p/'build-private/bin/scalehls-private-opt';trans=p/'build-private/bin/scalehls-private-translate'
if not opt.exists() or not trans.exists():r['status']='build_failed_or_incomplete';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
original=(ref/'fc_repro.mlir').read_text();needle='affine.for %arg4 = 0 to 11'
if original.count(needle)!=1:raise ValueError('unexpected FC IR')
(p/'nonzero_input.mlir').write_text(original.replace(needle,'affine.for %arg4 = 1 to 11'))
for name,fixture in [('original',ref/'fc_repro.mlir'),('interchanged',ref/'fc_repro_interchanged.mlir'),('nonzero',p/'nonzero_input.mlir')]:
 with (p/f'{name}.mlir').open('w') as fo,(p/f'{name}.log').open('w') as fe:
  c=subprocess.run([str(opt),str(fixture),f'-scalehls-dse-pipeline=top-func=fc_repro target-spec={cfg}'],cwd=p,stdout=fo,stderr=fe)
 r[name+'_exit']=c.returncode;r[name+'_diagnostic']=(p/f'{name}.log').read_text(errors='replace')[:500]
 if name=='nonzero':
  if c.returncode<=0 or 'unsupported parallel reduction bounds' not in r[name+'_diagnostic']:r['status']='unsupported_not_rejected';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
  continue
 if c.returncode:r['status']='positive_lowering_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
 with (p/f'{name}.cpp').open('w') as fo,(p/f'{name}_translate.log').open('w') as fe:c=subprocess.run([str(trans),'-scalehls-emit-hlscpp',str(p/f'{name}.mlir')],cwd=p,stdout=fo,stderr=fe)
 if c.returncode:r['status']='translate_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
 with (p/f'{name}_compile.log').open('w') as log:c=subprocess.run(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/f'{name}.cpp'),str(ref/'fc_repro_tb.cpp'),'-o',str(p/f'{name}_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
 if c.returncode:r['status']='native_compile_failed';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
 with (p/f'{name}_native.log').open('w') as log:c=subprocess.run([str(p/f'{name}_test')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
 r[name+'_native_exit']=c.returncode
 if c.returncode:r['status']='native_mismatch';status.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
r['status']='passed';status.write_text(json.dumps(r,indent=2)+'\n')
