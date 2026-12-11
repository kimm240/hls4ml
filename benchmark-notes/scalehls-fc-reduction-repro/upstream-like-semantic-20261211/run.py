from pathlib import Path
import json,time,subprocess,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');out=root/'rf/scalehls_upstream_like_semantics_20261211';out.mkdir(exist_ok=True)
base=root/'engines/scalehls-qor-nonaffine/build-qor/bin'
guard=root/'engines/scalehls-provenance-clean-20261211/build/bin'
(out/'input.mlir').write_text("""module {
  func.func @prefix(%a: memref<8x8xi32>, %b: memref<8x8xi32>, %c: memref<8x8xi32>) {
    affine.for %i = 0 to 8 {
      affine.for %j = 0 to 8 {
        %saved = affine.load %a[%i, %j] : memref<8x8xi32>
        affine.for %k = 0 to 8 {
          %bv = affine.load %b[%i, %k] : memref<8x8xi32>
          %cv = affine.load %c[%k, %j] : memref<8x8xi32>
          %x = arith.muli %saved, %bv : i32
          %y = arith.muli %x, %cv : i32
          %old = affine.load %a[%i, %j] : memref<8x8xi32>
          %new = arith.addi %old, %y : i32
          affine.store %new, %a[%i, %j] : memref<8x8xi32>
        }
        %last = affine.load %a[%i, %j] : memref<8x8xi32>
        %done = arith.addi %last, %saved : i32
        affine.store %done, %a[%i, %j] : memref<8x8xi32>
      }
    }
    return
  }
}
""")
(out/'tb.cpp').write_text("""#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> a[8][8], ap_int<32> b[8][8], ap_int<32> c[8][8]);
int main() {
  ap_int<32> a[8][8], b[8][8], c[8][8];
  for(int i=0;i<8;i++) for(int j=0;j<8;j++) { a[i][j]=1+2*i+j; b[i][j]=1+(i+j)%3; c[i][j]=1+(i+j)%2; }
  prefix(a,b,c);
  int wrong=0;
  for(int i=0;i<8;i++) for(int j=0;j<8;j++) {
    int saved=1+2*i+j, want=2*saved;
    for(int k=0;k<8;k++) want+=saved*(1+(i+k)%3)*(1+(k+j)%2);
    int got=a[i][j].to_int();
    if(got!=want) { if(wrong<4) std::cout<<i<<","<<j<<" expected="<<want<<" got="<<got<<"\\n"; ++wrong; }
  }
  std::cout<<"mismatches="<<wrong<<"/64\\n"; return wrong!=0;
}
""")
r={'scope':'Deterministic initialized upstream-like nested-loop semantic comparison; native C++, not RTL','state':'running','limitations':['adapted initialized integer analogue, not the exact upstream test or model','baseline includes QoR change though standalone passes used','candidate has multiple experimental changes'],'steps':{}}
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
 ('perfect_translate',[trans,'--scalehls-emit-hlscpp',out/'perfect.mlir','-o',out/'perfect.cpp']),
 ('baseline_tile',[opt,out/'perfect.mlir','--scalehls-affine-loop-tile=tile-size=4','-o',out/'tile.mlir']),
 ('baseline_translate',[trans,'--scalehls-emit-hlscpp',out/'tile.mlir','-o',out/'tiled.cpp']),
 ('candidate_perfect',[guardopt,out/'input.mlir','--scalehls-affine-loop-perfection','-o',out/'guard.mlir']),
 ('original_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'original.cpp',out/'tb.cpp','-o',out/'original']),
 ('perfect_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'perfect.cpp',out/'tb.cpp','-o',out/'perfect']),
 ('tiled_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'tiled.cpp',out/'tb.cpp','-o',out/'tiled'])]
 for name,cmd in steps:
  rc=run(name,cmd)
  if rc and name!='candidate_perfect':raise RuntimeError(name+' failed')

 r['original_run_exit']=run('original_run',[out/'original'])
 r['perfect_run_exit']=run('perfect_run',[out/'perfect'])
 r['tiled_run_exit']=run('tiled_run',[out/'tiled'])
 for name in ['original_run','perfect_run','tiled_run','candidate_perfect']:
  r[name+'_excerpt']=(out/(name+'.log')).read_text(errors='replace')[:1200]
 r['state']='completed'
except Exception as e:r.update(state='failed',error=repr(e),traceback=traceback.format_exc())
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
