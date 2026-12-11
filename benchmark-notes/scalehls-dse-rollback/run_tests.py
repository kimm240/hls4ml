from pathlib import Path
import json,os,time,subprocess,traceback,hashlib
root=Path('/home/user/ai-toolchain-benchmark-20261208');rf=root/'rf'
engine=root/'engines/scalehls-dse-rollback-20261211'
out=rf/'scalehls_dse_rollback_validation_20261211';out.mkdir(exist_ok=True)
result=out/'result.json';build=engine/'build_result.json'
d={'state':'waiting_for_build','scope':'Experimental DSE rollback: mixed safe/unsafe loop semantics and full RF generated native validation','limitations':['host native C++ only','prebuilt MLIR/LLVM dependencies','experimental patch and finite regression coverage','not a proof of no other pass miscompilation']}
def save():
 p=out/'result.tmp';p.write_text(json.dumps(d,indent=2)+'\n');os.replace(p,result)
def live(pid):
 try:
  a=(Path('/proc')/str(pid)/'stat').read_text().rsplit(') ',1)[1].split()
  return a[0],a[19]
 except (FileNotFoundError,ProcessLookupError):return None
save()
try:
 init=live(877117)
 if not init:raise RuntimeError('build process missing at start')
 while True:
  b=json.loads(build.read_text())
  if b['state']=='completed':break
  if b['state']=='failed':d.update(state='build_failed',build=b);save();raise SystemExit(0)
  now=live(877117)
  if not now or now[0]=='Z' or now[1]!=init[1]:raise RuntimeError('build process disappeared')
  time.sleep(10)
 d.update(state='preparing',build=b,steps={});save()
 opt=engine/'build/bin/scalehls-rollback-opt'; trans=engine/'build/bin/scalehls-rollback-translate'
 cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
 mixed="""module {
  func.func @prefix(%out: memref<8x128xi32>) {
    %factor = arith.constant 100 : i32
    affine.for %c = 0 to 8 {
      affine.for %p = 0 to 128 {
        %ci = arith.index_cast %c : index to i32
        %pi = arith.index_cast %p : index to i32
        %v = arith.muli %ci, %factor : i32
        %sum = arith.addi %v, %pi : i32
        affine.store %sum, %out[%c, %p] : memref<8x128xi32>
      }
    }
    affine.for %c = 0 to 8 {
      %initial = affine.load %out[%c, 0] : memref<8x128xi32>
      affine.for %p = 0 to 128 {
        %old = affine.load %out[%c, %p] : memref<8x128xi32>
        %new = arith.addi %old, %initial : i32
        affine.store %new, %out[%c, %p] : memref<8x128xi32>
      }
    }
    return
  }
}
"""
 (out/'mixed.mlir').write_text(mixed)
 def run(name,cmd,stdout=None):
  d['state']=name;save();t=time.monotonic()
  with (out/(name+'.log')).open('w') as fe:
   if stdout:
    with (out/stdout).open('w') as fo:r=subprocess.run([str(x) for x in cmd],cwd=out,stdout=fo,stderr=fe)
   else:r=subprocess.run([str(x) for x in cmd],cwd=out,stdout=fe,stderr=subprocess.STDOUT)
  d['steps'][name]={'exit_code':r.returncode,'wall_seconds':time.monotonic()-t};save()
  if r.returncode:raise RuntimeError(name+' exit '+str(r.returncode))
 run('mixed_opt',[opt,out/'mixed.mlir',f'-scalehls-dse-pipeline=top-func=prefix target-spec={cfg}'], 'mixed_dse.mlir')
 log=(out/'mixed_opt.log').read_text(errors='replace')
 d['mixed_fallback_seen']='skipping DSE after unsafe loop; restored original function' in log
 if not d['mixed_fallback_seen']:raise RuntimeError('mixed case did not exercise rollback')
 run('mixed_translate',[trans,'--scalehls-emit-hlscpp',out/'mixed_dse.mlir','-o',out/'mixed.cpp'])
 run('mixed_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'mixed.cpp',rf/'scalehls_mutating_prefix_semantics_20261211/tb.cpp','-o',out/'mixed'])
 run('mixed_run',[out/'mixed'])
 d['mixed_run_output']=(out/'mixed_run.log').read_text();save()
 base=rf/'scalehls_integer8_fc_interchange_lower_20261210'
 run('rf_opt',[opt,base/'frontend.mlir',f'-scalehls-dse-pipeline=top-func=rf_integer8 target-spec={cfg}'],'opt.mlir')
 d['rf_fallback_seen']='skipping DSE after unsafe loop; restored original function' in (out/'rf_opt.log').read_text(errors='replace');save()
 run('rf_dce',[opt,out/'opt.mlir','--symbol-dce'],'dce.mlir')
 run('rf_translate',[trans,'--scalehls-emit-hlscpp',out/'dce.mlir'],'generated.cpp')
 verify=(base/'verify.py').read_text().replace('rf/scalehls_integer8_fc_interchange_lower_20261210','rf/scalehls_dse_rollback_validation_20261211')
 (out/'verify.py').write_text(verify)
 run('rf_verify',[root/'hls4ml-isolated-py312/bin/python',out/'verify.py'])
 v=json.loads((out/'rf_patched_native_result.json').read_text());d['rf_validation']=v
 good=v.get('status')=='completed' and v['real220']['matched']==v['real220']['total']==2420 and v['synthetic32']['matched']==v['synthetic32']['total']==352
 d['state']='passed' if good else 'mismatch'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
