from pathlib import Path
import json,time,subprocess,hashlib
p=Path('/work/scalehls-dse-rollback-typed-20261211')
result=p/'build_result.json'
d={'state':'building','scope':'experimental DSE rollback with explicit unsafe status','limitations':['experimental rollback; unverified semantics and coverage','clean project source build with prebuilt MLIR dependencies','semantic verification required']}
def save():result.write_text(json.dumps(d,indent=2)+'\n')
save()
cmd='cmake -G Ninja -S /work/scalehls-dse-rollback-typed-20261211 -B /work/scalehls-dse-rollback-typed-20261211/build -DMLIR_DIR=/work/scalehls/build-benchmark/lib/cmake/mlir -DLLVM_DIR=/work/scalehls/build-benchmark/lib/cmake/llvm -DCMAKE_BUILD_TYPE=Release -DLLVM_ENABLE_ASSERTIONS=ON -DLLVM_USE_LINKER=lld -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ && ninja -C /work/scalehls-dse-rollback-typed-20261211/build -j1 scalehls-status-opt scalehls-status-translate'
t=time.monotonic()
with (p/'build.log').open('w') as f:r=subprocess.run(['bash','-c',cmd],stdout=f,stderr=subprocess.STDOUT)
d.update(state='completed' if r.returncode==0 else 'failed',exit_code=r.returncode,wall_seconds=time.monotonic()-t)
if r.returncode==0:
 for name in ('scalehls-status-opt','scalehls-status-translate'):
  d[name+'_sha256']=hashlib.sha256((p/'build/bin'/name).read_bytes()).hexdigest()
save()
