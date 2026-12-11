from pathlib import Path
import json,subprocess,time,hashlib,os
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/scalehls_stable_read_fc_interchange_20261210'
out=p/'recheck_20261211';out.mkdir(exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
d={'scope':'Recheck of already-built ScaleHLS guarded native generated C++ executable, whole RF; not RTL or FPGA','limitations':['binary was not rebuilt during this recheck','experimental compiler includes multiple modifications','passing finite inputs is not proof of correctness'],'binary_sha256':sha(p/'rf_patched_native'),'generated_cpp_sha256':sha(p/'generated.cpp'),'current_compiler_binary_sha256':sha(root/'engines/scalehls-reduction-private/build-private/bin/scalehls-private-opt'),'state':'running'}
def save():
 tmp=out/'result.tmp';tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,out/'result.json')
save()
cases=[('real220',root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',220),('synthetic32',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/inputs.txt',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/qonnx_reference.txt',32)]
try:
 for name,inp,ref,count in cases:
  t=time.monotonic()
  with inp.open('rb') as fi,(out/(name+'.txt')).open('wb') as fo,(out/(name+'.log')).open('wb') as fe:
   rc=subprocess.run([str(p/'rf_patched_native')],stdin=fi,stdout=fo,stderr=fe).returncode
  a=[int(x) for x in (out/(name+'.txt')).read_text().split()];b=[int(x) for x in ref.read_text().split()]
  assert rc==0 and len(a)==len(b)==count*11,(rc,len(a),len(b))
  diff=[abs(x-y) for x,y in zip(a,b)]
  d[name]={'input_sha256':sha(inp),'reference_sha256':sha(ref),'matched':sum(x==0 for x in diff),'total':len(diff),'max_abs_error':max(diff),'wall_seconds':time.monotonic()-t}
  save()
 d['state']='passed' if all(d[n]['matched']==d[n]['total'] for n,*_ in cases) else 'mismatch'
except Exception as e:d.update(state='failed',error=repr(e))
save()
