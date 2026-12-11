from pathlib import Path
import json,subprocess,time,os,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208');engine=root/'engines/scalehls-skip-unsafe-20261211';rf=root/'rf'
out=rf/'scalehls_skip_unsafe_tests_20261211';out.mkdir(exist_ok=True);result=out/'result.json'
d={'state':'waiting_for_build','scope':'Experimental standalone pass skips rejected bands; check numerical semantics and later tiling','limitations':['not a DSE pipeline fix','not RTL or FPGA','existing upstream FileCheck still expects transformation']}
def save():
 q=out/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,result)
def live(pid):
 try:
  a=(Path('/proc')/str(pid)/'stat').read_text().rsplit(') ',1)[1].split()
  return a[0],a[19]
 except (FileNotFoundError,ProcessLookupError):return None
save()
try:
 st=live(874492)
 if not st:raise RuntimeError('build container process absent on startup')
 while True:
  b=json.loads((engine/'build_result.json').read_text())
  if b['state']=='completed':break
  if b['state']=='failed':d.update(state='not_started',build=b);save();raise SystemExit(0)
  now=live(874492)
  if not now or now[0]=='Z' or now[1]!=st[1]:raise RuntimeError('build process vanished before terminal record')
  time.sleep(10)
 d.update(state='running',build=b,cases={});save()
 opt=engine/'build/bin/scalehls-skip-opt';trans=engine/'build/bin/scalehls-skip-translate'
 cases=[
  ('upstream_initialized',rf/'scalehls_initialized_upstream_test_20261211/input.mlir',rf/'scalehls_initialized_upstream_test_20261211/tb.cpp',True,False),
  ('mutable_prefix',rf/'scalehls_mutating_prefix_semantics_20261211/input.mlir',rf/'scalehls_mutating_prefix_semantics_20261211/tb.cpp',False,False),
  ('mutable_prefix_plus_tiling',rf/'scalehls_mutating_prefix_semantics_20261211/input.mlir',rf/'scalehls_mutating_prefix_semantics_20261211/tb.cpp',False,True),
  ('pure_prefix_plus_tiling',rf/'scalehls_perfection_prefix.mlir',rf/'scalehls_perfection_prefix_tb.cpp',False,True)]
 for name,source,tb,hoist,tile in cases:
  c={'steps':{}};d['cases'][name]=c;save()
  steps=[('pass',[opt,source]+(['-buffer-loop-hoisting'] if hoist else [])+['--scalehls-affine-loop-perfection','-o',out/(name+'.mlir')])]
  if tile:steps.append(('tile',[opt,out/(name+'.mlir'),'--scalehls-affine-loop-tile=tile-size=4','-o',out/(name+'_tile.mlir')]))
  target=out/(name+('_tile.mlir' if tile else '.mlir'))
  steps += [('translate',[trans,'--scalehls-emit-hlscpp',target,'-o',out/(name+'.cpp')]),
  ('compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',out/(name+'.cpp'),tb,'-o',out/name]),
  ('run',[out/name])]
  for step,cmd in steps:
   t=time.monotonic()
   with (out/(name+'_'+step+'.log')).open('w') as f:r=subprocess.run([str(x) for x in cmd],cwd=out,stdout=f,stderr=subprocess.STDOUT)
   c['steps'][step]={'exit_code':r.returncode,'wall_seconds':time.monotonic()-t}
   if step=='run':c['run_output']=(out/(name+'_run.log')).read_text()[:1000]
   save()
   if r.returncode:break
  c['pass_report']=(out/(name+'_pass.log')).read_text(errors='replace')[:500]
 d['state']='completed';save()
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc());save()
