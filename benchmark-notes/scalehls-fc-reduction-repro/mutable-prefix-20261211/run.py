from pathlib import Path
import json,time,subprocess,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');out=root/'rf/scalehls_mutating_prefix_semantics_20261211';out.mkdir(exist_ok=True)
base=root/'engines/scalehls-qor-nonaffine/build-qor/bin'
guard=root/'engines/scalehls-provenance-clean-20261211/build/bin'
(out/'input.mlir').write_text("""module {
  func.func @prefix(%out: memref<8x128xi32>) {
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
""")
(out/'tb.cpp').write_text("""#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main() {
  ap_int<32> out[8][128];
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) out[c][p]=100*c+p;
  prefix(out);
  int wrong=0;
  for(int c=0;c<8;c++) for(int p=0;p<128;p++) {
    int want=200*c+p, got=out[c][p].to_int();
    if(got!=want) { if(wrong<4) std::cout<<c<<","<<p<<" expected="<<want<<" got="<<got<<"\\n"; ++wrong; }
  }
  std::cout<<"mismatches="<<wrong<<"/1024\\n"; return wrong!=0;
}
""")
r={'scope':'Deterministic mutable-prefix-load semantic counterexample; native C++, not RTL','state':'running','limitations':['small constructed example, not full upstream test or model','baseline includes QoR change though standalone passes used','candidate has multiple experimental changes'],'steps':{}}
def run(name,cmd,stdout=None):
 t=time.monotonic()
 with (out/(name+'.log')).open('w') as e:
  if stdout is None: p=subprocess.run([str(x) for x in cmd],cwd=out,stdout=e,stderr=subprocess.STDOUT)
  else:
   with (out/stdout).open('w') as f:p=subprocess.run([str(x) for x in cmd],cwd=out,stdout=f,stderr=e)
 r['steps'][name]={'exit_code':p.returncode,'wall_seconds':time.monotonic()-t}
 return p.returncode
try:
 opt=base/'scalehls-qor-opt'; trans=base/'scalehls-qor-translate'
 guardopt=guard/'scalehls-prov-opt'
 steps=[
 ('original_translate',[trans,'--scalehls-emit-hlscpp',out/'input.mlir','-o',out/'original.cpp']),
 ('baseline_perfect',[opt,out/'input.mlir','--scalehls-affine-loop-perfection','-o',out/'perfect.mlir']),
 ('baseline_tile',[opt,out/'perfect.mlir','--scalehls-affine-loop-tile=tile-size=4','-o',out/'tile.mlir']),
 ('baseline_translate',[trans,'--scalehls-emit-hlscpp',out/'tile.mlir','-o',out/'tiled.cpp']),
 ('candidate_perfect',[guardopt,out/'input.mlir','--scalehls-affine-loop-perfection','-o',out/'guard.mlir']),
 ('original_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'original.cpp',out/'tb.cpp','-o',out/'original']),
 ('tiled_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'tiled.cpp',out/'tb.cpp','-o',out/'tiled'])]
 for name,cmd in steps:
  rc=run(name,cmd)
  if rc and name!='candidate_perfect':raise RuntimeError(name+' failed')
 r['original_run_exit']=run('original_run',[out/'original'])
 r['tiled_run_exit']=run('tiled_run',[out/'tiled'])
 for name in ['original_run','tiled_run','candidate_perfect']:
  r[name+'_excerpt']=(out/(name+'.log')).read_text(errors='replace')[:1200]
 r['state']='completed'
except Exception as e:r.update(state='failed',error=repr(e),traceback=traceback.format_exc())
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
