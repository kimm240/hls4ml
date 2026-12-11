from pathlib import Path
import json,time,os,subprocess,traceback,hashlib,shutil
root=Path('/home/user/ai-toolchain-benchmark-20261208')
src=root/'rf/scalehls_dse_status_validation_20261211'
p=root/'rf/scalehls_dse_status_mixed_cosim_20261211';p.mkdir(exist_ok=True)
d={'state':'preparing','scope':'Experimental DSE rollback mixed-loop example, Vitis HLS C simulation, synthesis and C/RTL co-simulation on xc7z020clg400-1 40ns','limitations':['single small constructed kernel, not full RF model','HLS reports are estimates, no physical board or post-route timing','one C/RTL transaction','concurrent workload affects wall time'],'stages':{}}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save()
try:
 shutil.copy2(src/'mixed.cpp',p/'design.cpp')
 shutil.copy2(root/'rf/scalehls_mutating_prefix_semantics_20261211/tb.cpp',p/'tb.cpp')
 cfg='''part=xc7z020clg400-1
[hls]
clock=40ns
flow_target=vivado
syn.file=design.cpp
syn.top=prefix
tb.file=tb.cpp
'''
 (p/'hls_config.cfg').write_text(cfg)
 d['design_sha256']=hashlib.sha256((p/'design.cpp').read_bytes()).hexdigest()
 def run(name,command):
  d['state']=name;save();t=time.monotonic()
  with (p/(name+'.log')).open('w') as f:
   r=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && '+command],cwd=p,stdout=f,stderr=subprocess.STDOUT)
  d['stages'][name]={'exit_code':r.returncode,'wall_seconds':time.monotonic()-t};save()
  if r.returncode:raise RuntimeError(name+' exit '+str(r.returncode))
 run('csim','vitis-run --mode hls --config hls_config.cfg --work_dir prefix --csim')
 if 'mismatches=0/1024' not in (p/'csim.log').read_text(errors='replace'):raise RuntimeError('csim expected output not found')
 run('csynth','v++ --compile --mode hls --config hls_config.cfg --work_dir prefix')
 if not (p/'prefix/hls/syn').is_dir():raise RuntimeError('csynth output missing before cosim')
 values={}
 for line in (p/'hls_config.cfg').read_text().splitlines():
  if '=' in line:
   k,v=line.split('=',1);values[k.strip()]=v.strip()
 if not values.get('cosim.argv') and values.get('csim.argv'):
  with (p/'hls_config.cfg').open('a') as f:f.write('cosim.argv='+values['csim.argv']+'\n')
 run('cosim','vitis-run --mode hls --config hls_config.cfg --work_dir prefix --cosim')
 reports=list((p/'prefix/hls').rglob('*cosim.rpt'))
 texts=[x.read_text(errors='replace') for x in reports]
 log=(p/'cosim.log').read_text(errors='replace')
 d['cosim_reports']=[str(x.relative_to(p)) for x in reports]
 d['cosim_pass']=any('Pass' in x for x in texts) and 'mismatches=0/1024' in log
 d['state']='passed' if d['cosim_pass'] else 'needs_report_review'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
