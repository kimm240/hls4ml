from pathlib import Path
import json, os, time, traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline import *
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_streamline_trace_20261211';p.mkdir(exist_ok=True)
model=ModelWrapper(str(root/'realcal_fork_stages_20261211/fork_only.onnx'))
x=np.load(root/'fork_rewrite_multiframe_20261211/inputs.npz')['x'][1:2]
data={'state':'running','input':'zidane.jpg','scope':'Find first Streamline subtransformation changing calibrated ResNet50 output after MoveLinearPastFork','stages':[]}
def save():
 tmp=p/'result.tmp';tmp.write_text(json.dumps(data,indent=2)+'\n');os.replace(tmp,p/'result.json')
def evaluate(m):
 t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]).copy()
 assert y.size==1000 and np.isfinite(y).all()
 return y,time.monotonic()-t
def diff(a,b):
 d=np.abs(a-b)
 return {'exact_matches':int(np.count_nonzero(a==b)),'max_abs_error':float(d.max()),'mean_abs_error':float(d.mean()),'top1_before':int(a.argmax()),'top1_after':int(b.argmax())}
try:
 ybase,secs=evaluate(model);previous=ybase;data['initial_inference_seconds']=secs;save()
 transforms=[ConvertSubToAdd(),ConvertDivToMul(),BatchNormToAffine(),ConvertSignToThres(),MoveMulPastMaxPool(),AbsorbScalarBiasIntoMultiThreshold(),MoveScalarLinearPastInvariants(),MoveAddPastMul(),MoveScalarAddPastMatMul(),MoveAddPastConv(),MoveScalarMulPastMatMul(),MoveScalarMulPastConv(),MoveAddPastMul(),CollapseRepeatedAdd(),CollapseRepeatedMul(),MoveMulPastMaxPool(),AbsorbAddIntoMultiThreshold(),FactorOutMulSignMagnitude(),AbsorbMulIntoMultiThreshold(),Absorb1BitMulIntoMatMul(),Absorb1BitMulIntoConv()]
 for i,trn in enumerate(transforms):
  name=type(trn).__name__;data['current_stage']=i;data['current_transform']=name;save()
  t=time.monotonic();model=model.transform(trn)
  for clean in [RemoveIdentityOps(),GiveUniqueNodeNames(),GiveReadableTensorNames(),InferDataTypes()]:model=model.transform(clean)
  duration=time.monotonic()-t;y,inf=evaluate(model)
  entry={'index':i,'transform':name,'transform_and_cleanup_seconds':duration,'inference_seconds':inf,'versus_previous':diff(previous,y),'versus_original':diff(ybase,y)}
  data['stages'].append(entry);save()
  if entry['versus_previous']['exact_matches']<1000:
   model.save(str(p/'first_changed.onnx'));data['state']='first_difference_found';data['note']='Includes cleanup transformations after named transform.';break
  previous=y
 else:data['state']='completed_without_difference'
except Exception as e:data.update(state='failed',error=repr(e),traceback=traceback.format_exc())
data['finished_utc']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());save()
