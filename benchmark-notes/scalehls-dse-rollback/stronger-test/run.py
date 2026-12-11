from pathlib import Path
import re,json,time,subprocess,difflib,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');rf=root/'rf'
p=rf/'scalehls_dse_rollback_stronger_20261211';p.mkdir(exist_ok=True)
prior=rf/'scalehls_dse_rollback_validation_20261211'
s=(prior/'mixed.mlir').read_text()
old='''    affine.for %c = 0 to 8 {
      affine.for %p = 0 to 128 {
        %ci = arith.index_cast %c : index to i32
        %pi = arith.index_cast %p : index to i32
        %v = arith.muli %ci, %factor : i32
        %sum = arith.addi %v, %pi : i32'''
new='''    affine.for %c = 0 to 8 {
      %ci = arith.index_cast %c : index to i32
      %v = arith.muli %ci, %factor : i32
      affine.for %p = 0 to 128 {
        %pi = arith.index_cast %p : index to i32
        %sum = arith.addi %v, %pi : i32'''
assert s.count(old)==1;s=s.replace(old,new);(p/'mixed_imperfect.mlir').write_text(s)
eng=root/'engines/scalehls-dse-rollback-20261211/build/bin'
opt=eng/'scalehls-rollback-opt';trans=eng/'scalehls-rollback-translate'
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
d={'state':'running','scope':'Imperfect safe prefix band followed by unsafe mutable-load band; standalone optimization, full DSE rollback and native comparison','limitations':['one constructed case, not RTL or FPGA','standalone first-band mutation is not direct proof DSE mutated it before rejection','known hardware metadata excluded from text comparison']}
def save():(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
def run(name,cmd):
 t=time.monotonic()
 with (p/(name+'.log')).open('w') as f:r=subprocess.run([str(x) for x in cmd],cwd=p,stdout=f,stderr=subprocess.STDOUT)
 d.setdefault('steps',{})[name]={'exit_code':r.returncode,'wall_seconds':time.monotonic()-t}
 if r.returncode:raise RuntimeError(name+' exit '+str(r.returncode))
try:
 run('pre',[opt,p/'mixed_imperfect.mlir','-scalehls-func-preprocess=top-func=prefix','-scalehls-materialize-reduction','-buffer-loop-hoisting','-o',p/'pre.mlir'])
 run('standalone',[opt,p/'pre.mlir','-scalehls-affine-loop-perfection','-o',p/'standalone.mlir'])
 run('full_dse',[opt,p/'mixed_imperfect.mlir',f'-scalehls-dse-pipeline=top-func=prefix target-spec={cfg}','-o',p/'post.mlir'])
 log=(p/'full_dse.log').read_text(errors='replace')
 d['fallback_seen']='skipping DSE after unsafe loop; restored original function' in log
 def norm(s):
  s=re.sub(r' attributes \{[^}]*\}','',s)
  s=re.sub(r' \{(?:timing|partition_indices|loop_info|parallel)[^}]*\}','',s)
  return '\n'.join(x.strip() for x in s.splitlines())+'\n'
 a=norm((p/'pre.mlir').read_text());b=norm((p/'post.mlir').read_text());c=norm((p/'standalone.mlir').read_text())
 d['pre_post_normalized_match']=a==b
 d['standalone_changed_normalized_ir']=a!=c
 (p/'standalone_vs_pre.diff').write_text(''.join(difflib.unified_diff(a.splitlines(True),c.splitlines(True),fromfile='pre',tofile='standalone')))
 (p/'post_vs_pre.diff').write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='pre',tofile='post')))
 run('translate',[trans,'--scalehls-emit-hlscpp',p/'post.mlir','-o',p/'post.cpp'])
 run('compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',p/'post.cpp',rf/'scalehls_mutating_prefix_semantics_20261211/tb.cpp','-o',p/'test'])
 run('execute',[p/'test']);d['run_output']=(p/'execute.log').read_text()
 d['state']='passed' if d['fallback_seen'] and d['pre_post_normalized_match'] and d['standalone_changed_normalized_ir'] else 'unexpected'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
