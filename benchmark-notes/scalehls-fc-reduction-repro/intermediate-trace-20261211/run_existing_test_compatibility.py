from pathlib import Path
import json,subprocess,time,hashlib
root=Path('/home/user/ai-toolchain-benchmark-20261208')
base=root/'engines/scalehls-qor-nonaffine/build-qor/bin/scalehls-qor-opt'
candidate=root/'engines/scalehls-provenance-clean-20261211/build/bin/scalehls-prov-opt'
test=root/'engines/scalehls-provenance-clean-20261211/test/Transforms/Loop/affine-loop-perfection.mlir'
out=root/'rf/scalehls_existing_perfection_test_20261211';out.mkdir(exist_ok=True)
r={'scope':'Existing upstream affine-loop-perfection test, baseline and experimental guard; pass/fail only, no RTL','test_sha256':hashlib.sha256(test.read_bytes()).hexdigest(),'commands':{}}
for name,exe in [('baseline',base),('candidate',candidate)]:
 t=time.monotonic()
 with (out/(name+'.mlir')).open('w') as fo,(out/(name+'.log')).open('w') as fe:
  proc=subprocess.run([str(exe),'-buffer-loop-hoisting','-scalehls-affine-loop-perfection',str(test)],stdout=fo,stderr=fe)
 r['commands'][name]={'exit_code':proc.returncode,'wall_seconds':time.monotonic()-t,'binary_sha256':hashlib.sha256(exe.read_bytes()).hexdigest(),'stderr_first_lines':(out/(name+'.log')).read_text(errors='replace').splitlines()[:8]}
check=root/'engines/scalehls/build-benchmark/bin/FileCheck'
with (out/'baseline_filecheck.log').open('w') as f:
 proc=subprocess.run([str(check),str(test),'--input-file='+str(out/'baseline.mlir')],stdout=f,stderr=subprocess.STDOUT)
r['baseline_filecheck_exit']=proc.returncode
r['state']='completed'
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
