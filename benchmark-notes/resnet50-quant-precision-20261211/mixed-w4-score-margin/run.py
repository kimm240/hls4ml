
from pathlib import Path
import json,time,datetime,traceback,hashlib
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
r=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
f=r/'finn';p=f/'quant4mixedpc_score_margin_20261211'
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'inspect top scores for the one W4 top-1 mismatch on CPU','limits':['one exploratory input','no labels or FPGA execution','small logit margin does not prove numerical root cause']}
t=time.monotonic()
try:
 x=np.load(r/'vitis_ai_realcal32_20261211/inputs.npz')['x'][11:12]
 ref=np.load(f/'quant4mixedpc_coco32cal_20261211/outputs.npz')['brevitas'][11].reshape(-1)
 values={'brevitas':ref}
 for name,path in [('exported_qonnx',f/'quant4mixedpc_coco32cal_20261211/resnet50_qonnx.onnx'),('finn_rewritten',f/'quant4mixedpc_auto_spatial_conversion_20261211/global_pool_rewrite.onnx')]:
  m=ModelWrapper(str(path));values[name]=np.asarray(execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]).reshape(-1)
 d['input_sha256']=hashlib.sha256(x.tobytes()).hexdigest()
 for name,v in values.items():
  assert v.size==1000 and np.isfinite(v).all()
  idx=np.argsort(v)[-5:][::-1]
  d[name]={'top5':[{'class':int(i),'score':float(v[i])} for i in idx],'top1_top2_margin':float(v[idx[0]]-v[idx[1]]),'score_706':float(v[706]),'score_791':float(v[791])}
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
