from pathlib import Path
import subprocess,json,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');rf=root/'rf'
opt=root/'engines/scalehls-reduction-private/build-private/bin/scalehls-private-opt'
trans=root/'engines/scalehls-reduction-private/build-private/bin/scalehls-private-translate'
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
out=rf/'scalehls_perfection_guard_tests_20261210';out.mkdir(exist_ok=True)
r={'status':'running','scope':'native C++ arithmetic regressions and deliberate compiler rejection; not full model or RTL'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
  for name in ['prefix','indexcast','bounds','addi','subi']:
    tb=rf/('scalehls_perfection_bounds_tb.cpp' if name=='bounds' else 'scalehls_perfection_prefix_tb.cpp')
    cmds=[[str(opt),str(rf/f'scalehls_perfection_{name}.mlir'),'--scalehls-affine-loop-perfection','-o',str(out/f'{name}_perfect.mlir')],[str(opt),str(out/f'{name}_perfect.mlir'),'--scalehls-affine-loop-tile=tile-size=2','-o',str(out/f'{name}_tile.mlir')],[str(trans),'--scalehls-emit-hlscpp',str(out/f'{name}_tile.mlir'),'-o',str(out/f'{name}.cpp')],['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(out/f'{name}.cpp'),str(tb),'-o',str(out/f'{name}_test')],[str(out/f'{name}_test')]]
    for j,cmd in enumerate(cmds):
      p=subprocess.run(cmd,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
      (out/f'{name}_{j}.log').write_text(p.stdout)
      if p.returncode:raise RuntimeError(f'{name} step {j} exit {p.returncode}: {p.stdout[:300]}')
    r[name]='passed 1024 outputs';save()
  read=rf/'scalehls_perfection_read_prefix.mlir'
  cmd=[str(opt),str(read),'--scalehls-affine-loop-perfection']
  p=subprocess.run(cmd,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  (out/'read_direct.log').write_text(p.stderr)
  if p.returncode==0 or 'unsafe loop perfection' not in p.stderr:raise RuntimeError('unsafe memory prefix was not rejected')
  r['memory_direct']='rejected with diagnostic';save()
  cmd=[str(opt),str(read),f'-scalehls-dse-pipeline=top-func=prefix target-spec={cfg}']
  p=subprocess.run(cmd,cwd=out,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
  (out/'read_dse.log').write_text(p.stderr)
  r['memory_dse_exit']=p.returncode;r['memory_dse_diagnostic']='unsafe loop perfection' in p.stderr
  if p.returncode==0 or not r['memory_dse_diagnostic']:raise RuntimeError('DSE did not propagate unsafe perfection failure')
  r.update(status='completed',memory_dse='rejected with propagated diagnostic')
except Exception as e:r.update(status='failed',error=repr(e))
save()
