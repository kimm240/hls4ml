from pathlib import Path
import json, subprocess, numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
trace=root/'rf/scalehls_private_v2_head_trace_20261210'
baseline=root/'rf/scalehls_private_v2_head_only_20261210'
probe=root/'rf/scalehls_private_v2_head_offset_probe_20261210'
out=root/'rf/scalehls_private_v2_head_220_20261210'
out.mkdir(exist_ok=True)
r={'status':'running','scope':'first-layer native C++ on 220 RF dataset inputs; manual generated-code diagnostic only, not RTL'}
def save(): (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
    lines=(root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt').read_text().splitlines()
    if len(lines)!=220:raise ValueError('expected 220 inputs')
    exact=[0,0]; total=0; maxerr=[0,0]; exact_cases=[0,0]
    for line in lines:
        if len(line.split())!=256:raise ValueError('unexpected input shape')
        for directory,executable in [(trace,'reference'),(baseline,'head'),(probe,'head')]:
            p=subprocess.run([str(directory/executable)],cwd=directory,input=line+'\n',text=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
            if p.returncode:raise RuntimeError(str(directory)+': '+p.stderr)
        a=np.loadtxt(trace/'head_reference.txt',dtype=np.int64)
        if a.size!=1024:raise ValueError('reference tensor size')
        for j,directory in enumerate((baseline,probe)):
            b=np.loadtxt(directory/'head_generated.txt',dtype=np.int64)
            if b.size!=1024:raise ValueError('generated tensor size')
            d=np.abs(a-b); exact[j]+=int((d==0).sum()); maxerr[j]=max(maxerr[j],int(d.max())); exact_cases[j]+=int(np.all(d==0))
        total+=a.size
    r.update(status='completed',inputs=len(lines),total_values=total,baseline_matching_values=exact[0],probe_matching_values=exact[1],baseline_matching_cases=exact_cases[0],probe_matching_cases=exact_cases[1],baseline_max_abs_error=maxerr[0],probe_max_abs_error=maxerr[1])
except Exception as e:r.update(status='failed',error=repr(e))
save()
