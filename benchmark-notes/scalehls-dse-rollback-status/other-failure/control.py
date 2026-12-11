from pathlib import Path
import subprocess,time,json,re
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'rf/scalehls_status_other_failure_20261211'
opt=root/'engines/scalehls-dse-rollback-typed-20261211/build/bin/scalehls-status-opt'
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
d=json.loads((p/'result.json').read_text());t=time.monotonic()
with (p/'control.log').open('w') as f:r=subprocess.run([str(opt),str(p/'input.mlir'),f'-scalehls-dse-pipeline=top-func=compute target-spec={cfg}','-o',str(p/'control.mlir')],cwd=p,stdout=f,stderr=subprocess.STDOUT)
text=(p/'control.mlir').read_text() if (p/'control.mlir').exists() else ''
d['control']={'dsp_budget':256,'exit_code':r.returncode,'wall_seconds':time.monotonic()-t,'output_present':bool(text),'fallback_seen':'skipping DSE after unsafe loop; restored original function' in (p/'control.log').read_text()}
m=re.search(r'#hls.r<lut=\d+, dsp=(\d+), bram=\d+>',text)
assert m
d['control']['hls_estimated_dsp']=int(m.group(1))
d['scope']='Zero DSP constraint with float multiply and preexisting experimental marker; non-unsafe failure check with positive control'
d['limitations']=list(dict.fromkeys(d['limitations']+['zero-budget command exited without a diagnostic; direct cause is consistent with configuration but not proven by error message']))
(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
