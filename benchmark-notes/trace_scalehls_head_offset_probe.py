from pathlib import Path
import subprocess, json, time
import numpy as np
root = Path('/home/user/ai-toolchain-benchmark-20261208')
prior = root/'rf/scalehls_private_v2_head_only_20261210'
trace = root/'rf/scalehls_private_v2_head_trace_20261210'
out = root/'rf/scalehls_private_v2_head_offset_probe_20261210'
out.mkdir(exist_ok=True)
result = {'status':'preparing', 'scope':'manual diagnostic edit of generated first layer on one RF input; not a compiler fix or RTL'}
def save(): (out/'result.json').write_text(json.dumps(result, indent=2)+'\n')
save()
try:
    code=(prior/'head.cpp').read_text()
    for dest, correct, old in [('v17','v15','v16'),('v2071','v2070','v17'),('v4125','v4124','v2071'),('v6179','v6178','v4125')]:
        before=f'int {dest} = ((v11 * 16) == 0) ? {correct} : {old};'
        after=f'int {dest} = {correct};'
        if code.count(before)!=1: raise ValueError('unexpected generated source: '+dest)
        code=code.replace(before,after)
    (out/'head.cpp').write_text(code)
    result['status']='compiling'; save(); start=time.monotonic()
    cmd=['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(out/'head.cpp'),str(trace/'generated_tb.cpp'),'-o',str(out/'head')]
    with (out/'compile.log').open('w') as f:p=subprocess.run(cmd,cwd=out,stdout=f,stderr=subprocess.STDOUT)
    result['compile_seconds']=time.monotonic()-start
    if p.returncode: raise RuntimeError('compile failed')
    with (trace/'input.txt').open() as fi,(out/'output.log').open('w') as fo:p=subprocess.run([str(out/'head')],cwd=out,stdin=fi,stdout=fo,stderr=subprocess.STDOUT)
    if p.returncode:raise RuntimeError('execution failed')
    a=np.loadtxt(trace/'head_reference.txt',dtype=np.int64); b=np.loadtxt(out/'head_generated.txt',dtype=np.int64)
    if len(a)!=1024 or len(b)!=1024: raise ValueError('wrong tensor count')
    d=np.abs(a-b); ix=np.flatnonzero(d)
    result.update(status='completed',matching_values=int((d==0).sum()),total_values=int(d.size),max_abs_error=int(d.max()),first_mismatches=[{'index':int(i),'reference':int(a[i]),'generated':int(b[i])} for i in ix[:10]])
except Exception as e:result.update(status='failed',error=repr(e))
save()
