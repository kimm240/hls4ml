from pathlib import Path
import hashlib,json,os,time,traceback,datetime
import numpy as np
from PIL import Image
import onnxruntime as ort
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
base=Path('/home/user/ai-toolchain-benchmark-20261208')
root=base/'resnet50_comparison/finn';p=root/'realcal_coco32_consistency_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'32 deterministic COCO128 train images, FP32 ResNet50 vs calibrated quantized QONNX vs rewritten QONNX, CPU only','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['COCO128 training images; no ImageNet labels or measured accuracy','direct image resize to 224x224, not standard ImageNet validation crop','calibration used bus.jpg and augmentations, not representative calibration','rewritten QONNX prior to FINN hardware operation conversion, not hardware validation','CPU host shared, wall-clock not FPGA latency'],'cases':[]}
def save():
 t=p/'result.tmp';t.write_text(json.dumps(d,indent=2)+'\n');os.replace(t,p/'result.json')
save()
try:
 files=sorted((base/'datasets/coco128/images/train2017').glob('*.jpg'))[:32];assert len(files)==32
 fp=base/'resnet50_comparison/resnet50_imagenet_v2.onnx'
 before=root/'quant8_realcal_build/intermediate_models/step_streamline.onnx'
 after=root/'realcal_global_pool_reorder_20261211/candidate.onnx'
 for name,f in [('fp32',fp),('quantized_baseline',before),('rewritten',after)]:d[name+'_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 session=ort.InferenceSession(str(fp),sess_options=opts,providers=['CPUExecutionProvider'])
 a=ModelWrapper(str(before));b=ModelWrapper(str(after))
 mean=np.array([.485,.456,.406],dtype=np.float32)[None,:,None,None]
 std=np.array([.229,.224,.225],dtype=np.float32)[None,:,None,None]
 for i,f in enumerate(files):
  d.update(state='running',current=i,current_file=f.name);save()
  img=Image.open(f).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
  x=((np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0-mean)/std).astype(np.float32)
  t=time.monotonic();yfp=np.asarray(session.run(None,{session.get_inputs()[0].name:x})[0]);dtfp=time.monotonic()-t
  ys=[];times=[]
  for m in [a,b]:
   t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]);times.append(time.monotonic()-t);ys.append(y)
  y0,y1=ys;assert y0.size==y1.size==yfp.size==1000 and all(np.isfinite(z).all() for z in [yfp,y0,y1])
  delta=np.abs(y0-y1);topfp=int(yfp.argmax());top0=int(y0.argmax());top1=int(y1.argmax())
  d['cases'].append({'name':f.name,'file_sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'input_sha256':hashlib.sha256(x.tobytes()).hexdigest(),'fp32_top1':topfp,'baseline_top1':top0,'rewritten_top1':top1,'baseline_vs_fp32_top1':top0==topfp,'rewritten_vs_fp32_top1':top1==topfp,'rewrite_vs_baseline_top1':top0==top1,'exact_score_matches':int(np.count_nonzero(delta==0)),'max_abs_score_difference':float(delta.max()),'mean_abs_score_difference':float(delta.mean()),'fp32_cpu_seconds':dtfp,'baseline_cpu_seconds':times[0],'rewritten_cpu_seconds':times[1]})
  save()
 d['summary']={'count':len(d['cases']),'baseline_vs_fp32_top1':sum(c['baseline_vs_fp32_top1'] for c in d['cases']),'rewritten_vs_fp32_top1':sum(c['rewritten_vs_fp32_top1'] for c in d['cases']),'rewritten_vs_baseline_top1':sum(c['rewrite_vs_baseline_top1'] for c in d['cases']),'max_score_difference':max(c['max_abs_score_difference'] for c in d['cases'])}
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
