from pathlib import Path
import hashlib,json,os,time,traceback,datetime
import numpy as np
from PIL import Image
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
base=Path('/home/user/ai-toolchain-benchmark-20261208')
root=base/'resnet50_comparison/finn';p=root/'realcal_optimized_coco32_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'32 COCO128 images, compare rewritten QONNX to optimized FINN partition mapped to generic Python ops','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['COCO128 training images; no ImageNet labels','input resize directly to 224x224, not standard ImageNet validation crop','generic Python ops, not generated HLS, RTL or cycle-accurate simulation; finite-width overflow may not be modeled','compares against rewritten QONNX, not original FP32','CPU host shared; timing is not FPGA latency'],'cases':[]}
def save():
 t=p/'result.tmp';t.write_text(json.dumps(d,indent=2)+'\n');os.replace(t,p/'result.json')
save()
try:
 files=sorted((base/'datasets/coco128/images/train2017').glob('*.jpg'))[:32];assert len(files)==32
 before=root/'realcal_global_pool_reorder_20261211/candidate.onnx'
 after=root/'realcal_optimized_generic_validation_20261211/genericized.onnx'
 prior=json.loads((root/'realcal_coco32_consistency_20261211/result.json').read_text());assert prior['state']=='completed' and len(prior['cases'])==32
 for name,f in [('candidate',before),('genericized_optimized_partition',after)]:d[name+'_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
 a=ModelWrapper(str(before));b=ModelWrapper(str(after))
 mean=np.array([.485,.456,.406],dtype=np.float32)[None,:,None,None]
 std=np.array([.229,.224,.225],dtype=np.float32)[None,:,None,None]
 for i,f in enumerate(files):
  d.update(state='running',current=i,current_file=f.name);save()
  img=Image.open(f).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
  x=((np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0-mean)/std).astype(np.float32)
  sha=hashlib.sha256(x.tobytes()).hexdigest();assert sha==prior['cases'][i]['input_sha256']
  ys=[];times=[]
  for m,xx in [(a,x),(b,x.transpose(0,2,3,1))]:
   t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:xx})[m.graph.output[0].name]).copy();times.append(time.monotonic()-t);ys.append(y)
  y0,y1=ys;assert y0.size==y1.size==1000 and np.isfinite(y0).all() and np.isfinite(y1).all()
  delta=np.abs(y0-y1);top0=int(y0.argmax());top1=int(y1.argmax())
  assert top0==prior['cases'][i]['rewritten_top1']
  d['cases'].append({'name':f.name,'input_sha256':sha,'candidate_top1':top0,'optimized_generic_top1':top1,'top1_equal':top0==top1,'exact_score_matches':int(np.count_nonzero(delta==0)),'max_abs_score_difference':float(delta.max()),'candidate_cpu_seconds':times[0],'optimized_generic_cpu_seconds':times[1]});save()
 d['summary']={'count':len(d['cases']),'same_top1':sum(c['top1_equal'] for c in d['cases']),'exact_score_frames':sum(c['exact_score_matches']==1000 for c in d['cases']),'max_score_difference':max(c['max_abs_score_difference'] for c in d['cases'])};d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
