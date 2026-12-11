from pathlib import Path
import json, subprocess, time
root=Path('/home/user/ai-toolchain-benchmark-20261208')
base=root/'rf/scalehls_integer8_fc_interchange_lower_20261210'
out=root/'rf/scalehls_stable_read_fc_freshcompile_20261211'
out.mkdir(exist_ok=False)
engine=root/'engines/scalehls-reduction-private/build-private/bin'
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
r={'status':'preparing','scope':'full RF with guard plus FC loop interchange, same RF model and weights; native correctness must pass before synthesis'}
def save(): (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
    (out/'frontend.mlir').write_text((base/'frontend.mlir').read_text())
    steps=[('opt',[str(engine/'scalehls-private-opt'),str(out/'frontend.mlir'),f'-scalehls-dse-pipeline=top-func=rf_integer8 target-spec={cfg}'],out/'opt.mlir'),('dce',[str(engine/'scalehls-private-opt'),str(out/'opt.mlir'),'--symbol-dce'],out/'dce.mlir'),('translate',[str(engine/'scalehls-private-translate'),'--scalehls-emit-hlscpp',str(out/'dce.mlir')],out/'generated.cpp')]
    for name,cmd,dest in steps:
        r['status']=name;save();t=time.monotonic()
        with dest.open('w') as fo,(out/(name+'.log')).open('w') as fe:p=subprocess.run(cmd,cwd=out,stdout=fo,stderr=fe)
        r[name+'_seconds']=time.monotonic()-t;r[name+'_exit']=p.returncode
        if p.returncode:raise RuntimeError(name+' failed')
    verify=(base/'verify.py').read_text().replace('rf/scalehls_integer8_fc_interchange_lower_20261210','rf/scalehls_stable_read_fc_freshcompile_20261211')
    (out/'verify.py').write_text(verify)
    r['status']='native_verification';save()
    with (out/'verify.log').open('w') as f:p=subprocess.run([str(root/'hls4ml-isolated-py312/bin/python'),str(out/'verify.py')],cwd=out,stdout=f,stderr=subprocess.STDOUT)
    r.update(status='finished',verifier_exit=p.returncode,verification=json.loads((out/'rf_patched_native_result.json').read_text()))
except Exception as e:r.update(status='failed',error=repr(e))
save()
