from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208')
out=root/'rf/scalehls_integer8_full_probe_20261210'
opt=root/'engines/scalehls/build-benchmark/bin/scalehls-opt'
trans=root/'engines/scalehls/build-benchmark/bin/scalehls-translate'
config=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
r={'status':'running','scope':'ScaleHLS full RF graph lowering; frontend MLIR has not been semantically validated'}
(out/'lower_result.json').write_text(json.dumps(r,indent=2))
t=time.monotonic()
with (out/'optimized.mlir').open('w') as output,(out/'opt.log').open('w') as log:
    p=subprocess.run([str(opt),str(out/'frontend.mlir'),f'-scalehls-dse-pipeline=top-func=rf_integer8 target-spec={config}'],cwd=out,stdout=output,stderr=log)
r.update(opt_exit=p.returncode,opt_wall_seconds=time.monotonic()-t)
if p.returncode==0:
    t=time.monotonic()
    with (out/'generated.cpp').open('w') as output,(out/'translate.log').open('w') as log:
        p=subprocess.run([str(trans),'-scalehls-emit-hlscpp',str(out/'optimized.mlir')],cwd=out,stdout=output,stderr=log)
    r.update(translate_exit=p.returncode,translate_wall_seconds=time.monotonic()-t,status='generated' if p.returncode==0 else 'translate_failed')
else:r.update(status='opt_failed')
(out/'lower_result.json').write_text(json.dumps(r,indent=2)+'\n')
