from pathlib import Path
import json,os,subprocess,time,numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src=root/'hls4ml_serial_broadcast_looped_20261210'
out=root/'hls4ml_looped_real8_csim_20261211'
assert json.loads((src/'comparison.json').read_text())['previous_csim_exact']
out.mkdir(exist_ok=False);(out/'tb_data').mkdir()
(out/'weights').symlink_to(src/'firmware/weights')
(out/'csim.exe').symlink_to(src/'smallcloud_prj/solution1/csim/build/csim.exe')
data=np.load(root/'cloudsen_real_batch_32.npz')
assert data['input'].shape[0]==8 and data['fp32'].shape[0]==8
for k,n in [('input','tb_input_features.dat'),('fp32','tb_output_predictions.dat')]:
 np.savetxt(out/'tb_data'/n,data[k].reshape(8,-1),fmt='%.9g')
r={'status':'running','scope':'8 exploratory real 32x32 cloud images; looped serial/compact host HLS C simulation; not RTL or board'}
def save():
 t=out/'result.tmp';t.write_text(json.dumps(r,indent=2)+'\n');os.replace(t,out/'result.json')
save();start=time.monotonic()
with (out/'csim.log').open('x') as log:
 proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; ./csim.exe'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
try:
 if proc.returncode:raise RuntimeError('csim exit '+str(proc.returncode))
 got=np.loadtxt(out/'tb_data/csim_results.log').reshape(8,4,32,32)
 baseline=np.loadtxt(root/'hls4ml_real_batch_csim_20261210/tb_data/csim_results.log').reshape(8,4,32,32)
 cpu=data['fp32']; delta=np.abs(got-baseline)
 r.update(status='completed',baseline_exact=bool(np.array_equal(got,baseline)),baseline_mismatched_scores=int(np.count_nonzero(delta)),
 baseline_max_abs=float(delta.max()),cpu_pixel_agreement=float(np.mean(got.argmax(1)==cpu.argmax(1))),
 cpu_max_abs=float(np.max(np.abs(got-cpu))),per_image_cpu_pixel_agreement=[float(np.mean(a.argmax(0)==b.argmax(0))) for a,b in zip(got,cpu)])
except Exception as e:r.update(status='failed',error=repr(e))
r.update(exit_code=proc.returncode,wall_seconds=time.monotonic()-start);save()
if r['status']!='completed' or not r.get('baseline_exact'):raise SystemExit(1)
