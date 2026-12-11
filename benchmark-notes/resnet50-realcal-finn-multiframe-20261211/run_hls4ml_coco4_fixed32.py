from pathlib import Path
import os,time,json,traceback,datetime,hashlib,shutil,subprocess
import numpy as np
from PIL import Image
import onnxruntime as ort
base=Path('/home/user/ai-toolchain-benchmark-20261208');root=base/'resnet50_comparison'
p=root/'hls4ml_coco4_fixed32_csim_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Four COCO128 inputs, pretrained FP32 ONNX vs full ResNet50 hls4ml/Vitis HLS C simulation with 57 typedefs fixed32','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[],'limitations':['C simulation on CPU, not RTL, FPGA, AXI transfer or cycle latency','four COCO training images without ImageNet ground-truth labels','direct resize 224x224, not standard ImageNet validation crop','fixed32 intervention alters 57 typedefs; other precisions unchanged','FINN 8-bit and hls4ml fixed precision differ','prebuilt Vitis HLS 2024.2 C simulation binary; per-case time excludes code generation and compilation','shared CPU, per-process virtual memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def available():
 for line in Path('/proc/meminfo').read_text().splitlines():
  if line.startswith('MemAvailable:'):return int(line.split()[1])*1024
 return 0
t0=time.monotonic();save()
try:
 src=root/'hls4ml_real_satellite_fixed32_diagnostic_20261210'
 exe=src/'resnet50_prj/solution1/csim/build/csim.exe';weights=src/'firmware/weights';onnx=root/'resnet50_imagenet_v2.onnx'
 assert exe.is_file() and weights.is_dir();d['csim_executable_sha256']=hashlib.sha256(exe.read_bytes()).hexdigest();d['fp32_model_sha256']=hashlib.sha256(onnx.read_bytes()).hexdigest()
 prior=json.loads((root/'finn/realcal_coco32_consistency_20261211/result.json').read_text());assert prior['state']=='completed'
 files=sorted((base/'datasets/coco128/images/train2017').glob('*.jpg'))[:4];assert len(files)==4
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 session=ort.InferenceSession(str(onnx),sess_options=opts,providers=['CPUExecutionProvider'])
 mean=np.array([.485,.456,.406],dtype=np.float32)[None,:,None,None];std=np.array([.229,.224,.225],dtype=np.float32)[None,:,None,None]
 for i,f in enumerate(files):
  d.update(state='preparing',current_index=i,current_file=f.name);save()
  img=Image.open(f).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
  x=((np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0-mean)/std).astype(np.float32)
  sha=hashlib.sha256(x.tobytes()).hexdigest();assert sha==prior['cases'][i]['input_sha256']
  t=time.monotonic();ref=np.asarray(session.run(None,{session.get_inputs()[0].name:x})[0]);fpsec=time.monotonic()-t
  assert int(ref.argmax())==prior['cases'][i]['fp32_top1'] and np.isfinite(ref).all()
  q=p/('case_%02d'%i);q.mkdir(exist_ok=True);(q/'tb_data').mkdir(exist_ok=True)
  if not (q/'weights').exists():(q/'weights').symlink_to(weights)
  np.savetxt(q/'tb_data/tb_input_features.dat',x.reshape(1,-1),fmt='%.9g')
  np.savetxt(q/'tb_data/tb_output_predictions.dat',ref.reshape(1,-1),fmt='%.9g')
  while available()<12*1024**3 or shutil.disk_usage(p).free<20*1024**3:
   d['state']='waiting_resources';save();time.sleep(10)
  d.update(state='simulating',current_file=f.name);save();t=time.monotonic()
  with (q/'csim.log').open('w') as log:proc=subprocess.run([str(exe)],cwd=q,stdout=log,stderr=subprocess.STDOUT)
  sec=time.monotonic()-t
  case={'name':f.name,'input_sha256':sha,'fp32_top1':int(ref.argmax()),'fp32_cpu_seconds':fpsec,'csim_process_seconds':sec,'csim_exit_code':proc.returncode}
  try:
   if proc.returncode:raise RuntimeError('Csim exited nonzero')
   path=q/'tb_data/csim_results.log';out=np.loadtxt(path).reshape(-1);ref=ref.reshape(-1)
   assert out.size==ref.size==1000 and np.isfinite(out).all()
   delta=np.abs(out-ref);case.update(status='completed',hls_top1=int(out.argmax()),same_top1=int(out.argmax())==int(ref.argmax()),max_abs_error=float(delta.max()),mean_abs_error=float(delta.mean()))
  except Exception as e:case.update(status='failed',error=repr(e))
  d['cases'].append(case);save()
 d['state']='completed';d['summary']={'completed':sum(c['status']=='completed' for c in d['cases']),'failed':sum(c['status']=='failed' for c in d['cases']),'same_top1':sum(c.get('same_top1',False) for c in d['cases'])}
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
