from pathlib import Path
import json,os,time,traceback,datetime,hashlib,subprocess,shutil
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
p=root/'hls4ml_coco_first_fixed24_compare_20261211';p.mkdir(exist_ok=True);(p/'tb_data').mkdir(exist_ok=True)
d={'state':'starting','scope':'Full ResNet50 hls4ml fixed24 Csim on same COCO image as fixed32 experiment','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['CPU C simulation from prebuilt executable, not FPGA, RTL or cycle latency','one COCO train image without ImageNet class labels, no accuracy claim','fixed24 and fixed32 differ only in selected typedefs; executable hashes differ','shared host and 6 GiB per-process virtual memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 s=root/'hls4ml_coco4_fixed32_csim_20261211';prev=json.loads((s/'result.json').read_text());prior=prev['cases'][0];assert prior['status']=='completed'
 source=s/'case_00/tb_data';proj=root/'hls4ml_fixed_names/generated_compact_fixed24';exe=proj/'resnet50_prj/solution1/csim/build/csim.exe';weights=proj/'firmware/weights'
 assert exe.is_file() and weights.is_dir()
 if not (p/'weights').exists():(p/'weights').symlink_to(weights)
 for name in ['tb_input_features.dat','tb_output_predictions.dat']:shutil.copy2(source/name,p/'tb_data'/name)
 d['input_sha256']=prior['input_sha256'];d['name']=prior['name'];d['executable_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest();d['fixed32_seconds']=prior['csim_process_seconds'];d['fixed32_top1']=prior['hls_top1'];d['fixed32_max_abs_error']=prior['max_abs_error']
 d['state']='simulating';save();t=time.monotonic()
 with (p/'csim.log').open('w') as log:r=subprocess.run([str(exe)],cwd=p,stdout=log,stderr=subprocess.STDOUT)
 d['csim_seconds']=time.monotonic()-t;d['exit_code']=r.returncode
 if r.returncode:raise RuntimeError('fixed24 Csim failed')
 y=np.loadtxt(p/'tb_data/csim_results.log').reshape(-1);ref=np.loadtxt(p/'tb_data/tb_output_predictions.dat').reshape(-1)
 assert y.size==ref.size==1000 and np.isfinite(y).all() and np.isfinite(ref).all()
 delta=np.abs(y-ref);d.update(state='completed',fp32_top1=int(ref.argmax()),fixed24_top1=int(y.argmax()),fixed24_max_abs_error=float(delta.max()),fixed24_mean_abs_error=float(delta.mean()))
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
