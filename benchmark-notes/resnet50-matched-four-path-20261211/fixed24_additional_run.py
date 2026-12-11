from pathlib import Path
import json,os,time,traceback,datetime,hashlib,subprocess,shutil,resource
import numpy as np
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
p=base/'hls4ml_coco4_fixed24_additional_20261211';p.mkdir(exist_ok=True)
source=base/'hls4ml_coco4_fixed32_csim_20261211'
proj=base/'hls4ml_fixed_names/generated_compact_fixed24'
exe=proj/'resnet50_prj/solution1/csim/build/csim.exe'
weights=proj/'firmware/weights'
d={'state':'starting','scope':'fixed24 Csim on the remaining shared COCO images','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[],'limits':['CPU C simulation from prebuilt binary, no FPGA latency','4 COCO images lack ImageNet labels','shared host with memory guard and 6 GiB child virtual memory limit','FP32 input/reference taken from fixed32 run; per-case Csim wall excludes preparation and builds']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def available():
 for ln in Path('/proc/meminfo').read_text().splitlines():
  if ln.startswith('MemAvailable:'):return int(ln.split()[1])*1024
 return 0
def still_parent():
 try:return b'hls4ml_coco4_fixed32_csim_20261211/run.py' in Path('/proc/1349621/cmdline').read_bytes()
 except OSError:return False
def limit():
 resource.setrlimit(resource.RLIMIT_STACK,(resource.RLIM_INFINITY,resource.RLIM_INFINITY))
 resource.setrlimit(resource.RLIMIT_AS,(6*1024**3,6*1024**3))
t=time.monotonic();save()
try:
 assert exe.is_file() and weights.is_dir()
 d['csim_executable_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest()
 for i in range(1,4):
  while True:
   prev=json.loads((source/'result.json').read_text())
   if len(prev['cases'])>i:
    entry=prev['cases'][i]
    if entry['status']!='completed':raise RuntimeError('fixed32 reference case failed')
    break
   if not still_parent():raise RuntimeError('fixed32 reference unavailable and producer no longer live')
   d.update(state='waiting_reference',current_index=i);save();time.sleep(20)
  q=p/('case_%02d'%i);q.mkdir(exist_ok=True);(q/'tb_data').mkdir(exist_ok=True)
  if not (q/'weights').exists():(q/'weights').symlink_to(weights)
  src=source/('case_%02d'%i)/'tb_data'
  for name in ['tb_input_features.dat','tb_output_predictions.dat']:shutil.copy2(src/name,q/'tb_data'/name)
  while available()<12*1024**3 or shutil.disk_usage(p).free<20*1024**3:
   d.update(state='waiting_resources',current_index=i);save();time.sleep(20)
  d.update(state='simulating',current_index=i,current_file=entry['name']);save();ts=time.monotonic()
  with (q/'csim.log').open('w') as log:r=subprocess.run([str(exe)],cwd=q,stdout=log,stderr=subprocess.STDOUT,preexec_fn=limit)
  case={'name':entry['name'],'input_sha256':entry['input_sha256'],'csim_seconds':time.monotonic()-ts,'exit_code':r.returncode,'fixed32_top1':entry['hls_top1']}
  if r.returncode:raise RuntimeError('C simulation exited '+str(r.returncode))
  ref=np.loadtxt(q/'tb_data/tb_output_predictions.dat').reshape(-1)
  out=np.loadtxt(q/'tb_data/csim_results.log').reshape(-1)
  assert out.size==ref.size==1000 and np.isfinite(out).all() and np.isfinite(ref).all()
  delta=np.abs(ref-out);case.update(status='completed',fp32_top1=int(ref.argmax()),fixed24_top1=int(out.argmax()),max_abs_error=float(delta.max()),mean_abs_error=float(delta.mean()))
  assert case['fp32_top1']==entry['fp32_top1']
  d['cases'].append(case);save()
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
