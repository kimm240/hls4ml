from pathlib import Path
import json,os,time,traceback,datetime,hashlib
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant8_coco32cal_rewrite_eval32_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'32 held-out inputs: matched-calibration Brevitas outputs versus FINN-rewritten QONNX','limits':['CPU Python QONNX graph, no generated hardware, DPU or FPGA execution','32 COCO training images no ImageNet classification labels; top-1 agreement not accuracy','direct 224x224 resize; quantization and calibration algorithms differ from Vitis AI','experimental floating-point rewrites may alter scores','shared CPU wall times, not hardware latency'],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 modelpath=root/'quant8_coco32cal_finn_conversion_20261211/global_pool_rewrite.onnx'
 source=root/'quant8_coco32cal_20261211';inputs=root.parent/'vitis_ai_realcal32_20261211'
 d['rewritten_sha256']=hashlib.sha256(modelpath.read_bytes()).hexdigest()
 bre=json.loads((source/'result.json').read_text());meta=json.loads((inputs/'inputs.json').read_text())
 assert bre['state']=='completed' and meta['state']=='completed'
 x=np.load(inputs/'inputs.npz')['x'];z=np.load(source/'outputs.npz');ys=z['brevitas'];refs=z['fp32']
 m=ModelWrapper(str(modelpath))
 for i in range(32):
  info=meta['cases'][i];b=bre['evaluation'][i];assert info['name']==b['name'] and info['input_sha256']==b['input_sha256']
  assert hashlib.sha256(x[i:i+1].tobytes()).hexdigest()==info['input_sha256']
  d.update(state='running',current=i,current_file=info['name']);save();t=time.monotonic()
  y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[i:i+1]})[m.graph.output[0].name]).reshape(-1)
  duration=time.monotonic()-t;ref=ys[i].reshape(-1);fp=refs[i].reshape(-1)
  assert y.size==ref.size==fp.size==1000 and all(np.isfinite(q).all() for q in (y,ref,fp))
  delta=np.abs(y-ref);d['cases'].append({'name':info['name'],'input_sha256':info['input_sha256'],'fp32_top1':int(fp.argmax()),'brevitas_top1':int(ref.argmax()),'rewritten_top1':int(y.argmax()),'rewritten_eq_brevitas':int(y.argmax())==int(ref.argmax()),'rewritten_eq_fp32':int(y.argmax())==int(fp.argmax()),'exact_score_matches':int(np.count_nonzero(delta==0)),'max_abs_error_vs_brevitas':float(delta.max()),'mean_abs_error_vs_brevitas':float(delta.mean()),'seconds':duration});save()
 d['summary']={'count':len(d['cases']),'rewritten_eq_brevitas':sum(c['rewritten_eq_brevitas'] for c in d['cases']),'rewritten_eq_fp32':sum(c['rewritten_eq_fp32'] for c in d['cases']),'fully_exact_frames':sum(c['exact_score_matches']==1000 for c in d['cases']),'max_abs_error':max(c['max_abs_error_vs_brevitas'] for c in d['cases'])};d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
