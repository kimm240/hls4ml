from pathlib import Path
import subprocess,json,time,hashlib,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');out=root/'rf/scalehls_initialized_upstream_test_20261211';out.mkdir(exist_ok=True)
up=root/'engines/scalehls-provenance-clean-20261211/test/Transforms/Loop/affine-loop-perfection.mlir'
orig=up.read_text();needle='        %buf = memref.alloc() : memref<2xf32>'
assert orig.count(needle)==1
text=orig.replace(needle,needle+'\n        %zero_init = arith.constant 0.0 : f32\n        affine.store %zero_init, %buf[0] : memref<2xf32>')
(out/'input.mlir').write_text(text)
(out/'tb.cpp').write_text("""#include <cmath>
#include <iostream>
void test_perfection(float alpha,float beta,float a[32][32],float b[32][32],float c[32][32]);
int main() {
 float a[32][32], b[32][32], c[32][32], ref[32][32];
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){a[i][j]=1+(i+j)%3;ref[i][j]=a[i][j];b[i][j]=0.25f;c[i][j]=0.125f;}
 const float alpha=0.5f;
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){
  float saved=ref[i][j]*alpha;
  for(int k=0;k<32;k++) ref[i][j]=(ref[i][j]+(saved*b[i][k])*c[k][j])+0.0f;
  ref[i][j]+=saved;
 }
 test_perfection(alpha,0.0f,a,b,c);
 int wrong=0;float maxerr=0;
 for(int i=0;i<32;i++) for(int j=0;j<32;j++){
  float err=std::fabs(a[i][j]-ref[i][j]);if(err>maxerr)maxerr=err;
  if(err>0.0001f){if(wrong<4)std::cout<<i<<","<<j<<" expected="<<ref[i][j]<<" got="<<a[i][j]<<"\\n";wrong++;}
 }
 std::cout<<"mismatches="<<wrong<<"/1024 maxerr="<<maxerr<<"\\n";return wrong!=0;
}
""")
b=root/'engines/scalehls-qor-nonaffine/build-qor/bin'
g=root/'engines/scalehls-provenance-clean-20261211/build/bin'
opt=b/'scalehls-qor-opt';trans=b/'scalehls-qor-translate';guard=g/'scalehls-prov-opt'
r={'state':'running','scope':'Existing upstream loop perfection test with one deterministic zero initialization inserted; native C++ semantic check','upstream_test_sha256':hashlib.sha256(orig.encode()).hexdigest(),'limitations':['modifies upstream test to initialize an otherwise undefined buffer','baseline optimizer has unrelated QoR change; standalone passes only','native C++, no RTL'],'steps':{}}
def run(name,args):
 t=time.monotonic()
 with (out/(name+'.log')).open('w') as f:p=subprocess.run([str(x) for x in args],cwd=out,stdout=f,stderr=subprocess.STDOUT)
 r['steps'][name]={'exit_code':p.returncode,'wall_seconds':time.monotonic()-t}
 return p.returncode
try:
 steps=[
 ('hoist',[opt,out/'input.mlir','-buffer-loop-hoisting','-o',out/'hoisted.mlir']),
 ('perfect',[opt,out/'input.mlir','-buffer-loop-hoisting','-scalehls-affine-loop-perfection','-o',out/'perfect.mlir']),
 ('guard',[guard,out/'input.mlir','-buffer-loop-hoisting','-scalehls-affine-loop-perfection','-o',out/'guard.mlir']),
 ('original_cpp',[trans,'--scalehls-emit-hlscpp',out/'hoisted.mlir','-o',out/'original.cpp']),
 ('perfect_cpp',[trans,'--scalehls-emit-hlscpp',out/'perfect.mlir','-o',out/'perfect.cpp']),
 ('original_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'original.cpp',out/'tb.cpp','-o',out/'original']),
 ('perfect_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/'perfect.cpp',out/'tb.cpp','-o',out/'perfect'])]
 for name,cmd in steps:
  rc=run(name,cmd)
  if rc and name!='guard':raise RuntimeError(name+' failed')
 for name in ['original','perfect']:
  r[name+'_exit']=run(name+'_run',[out/name]);r[name+'_excerpt']=(out/(name+'_run.log')).read_text()[:1000]
 r['guard_excerpt']=(out/'guard.log').read_text(errors='replace')[:800]
 r['state']='completed'
except Exception as e:r.update(state='failed',error=repr(e),traceback=traceback.format_exc())
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
