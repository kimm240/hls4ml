from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');src=root/'rf/scalehls_integer8_fc_interchange_20261210';out=root/'rf/scalehls_integer8_fc_interchange_lower_20261210';out.mkdir(exist_ok=False)
s=(src/'frontend.mlir').read_text();old='memref.global "private" @';count=s.count(old)
if count!=16:raise ValueError(f'expected 16 read-only globals, found {count}')
(out/'frontend.mlir').write_text(s.replace(old,'memref.global "private" constant @'))
opt=root/'engines/scalehls-qor-nonaffine/build-qor/bin/scalehls-qor-opt';trans=root/'engines/scalehls-qor-nonaffine/build-qor/bin/scalehls-qor-translate';cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
r={'status':'optimizing','scope':'whole RF model, FC loop reordered, binary thresholds; no correctness claim'};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
with (out/'opt.mlir').open('w') as fo,(out/'opt.log').open('w') as fe:
 p=subprocess.run([str(opt),str(out/'frontend.mlir'),f'-scalehls-dse-pipeline=top-func=rf_integer8 target-spec={cfg}'],cwd=out,stdout=fo,stderr=fe)
r.update(opt_exit=p.returncode,opt_seconds=time.monotonic()-t)
if p.returncode:r['status']='opt_failed';(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
with (out/'dce.mlir').open('w') as fo,(out/'dce.log').open('w') as fe:p=subprocess.run([str(opt),str(out/'opt.mlir'),'--symbol-dce'],cwd=out,stdout=fo,stderr=fe)
r['dce_exit']=p.returncode
if p.returncode:r['status']='dce_failed';(out/'result.json').write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(1)
with (out/'generated.cpp').open('w') as fo,(out/'translate.log').open('w') as fe:p=subprocess.run([str(trans),'-scalehls-emit-hlscpp',str(out/'dce.mlir')],cwd=out,stdout=fo,stderr=fe)
r.update(translate_exit=p.returncode,status='generated' if p.returncode==0 else 'translation_failed');(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
