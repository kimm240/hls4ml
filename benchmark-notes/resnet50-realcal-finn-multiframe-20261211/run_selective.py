from pathlib import Path
import json, os, time, traceback, hashlib
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline import *
import inspect
import finn.transformation.streamline.reorder as reorder
source=inspect.getsource(reorder.MoveScalarMulPastMatMul).replace("class MoveScalarMulPastMatMul(", "class SelectiveMoveScalarMulPastMatMul(").replace("if all(x == 1 for x in A.shape):", "if all(x == 1 for x in A.shape) and n.name not in {'Mul_0', 'Mul_1'}:")
ns=dict(vars(reorder));exec(source,ns);SelectiveMoveScalarMulPastMatMul=ns['SelectiveMoveScalarMulPastMatMul']

root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_streamline_skip_first2_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Experimental Streamline with first two scalar MatMul reorder candidates excluded after fork rewrite','limitations':['three inputs do not prove equivalence','CPU QONNX only; no FPGA or full FINN conversion','bus image used for calibration'],'cases':[]}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def counts(m):
 x=[str(m.get_tensor_datatype(n.input[0])) for n in m.graph.node if n.op_type in ('MatMul','Im2Col')]
 return {'integer':sum('INT' in y for y in x),'float32':sum(y=='FLOAT32' for y in x),'total':len(x)}
try:
 baseline=ModelWrapper(str(root/'quant8_realcal_build/intermediate_models/step_streamline.onnx'))
 model=ModelWrapper(str(root/'realcal_fork_stages_20261211/fork_only.onnx'))
 transforms=[ConvertSubToAdd(),ConvertDivToMul(),BatchNormToAffine(),ConvertSignToThres(),MoveMulPastMaxPool(),AbsorbScalarBiasIntoMultiThreshold(),MoveScalarLinearPastInvariants(),MoveAddPastMul(),MoveScalarAddPastMatMul(),MoveAddPastConv(),SelectiveMoveScalarMulPastMatMul(),MoveScalarMulPastConv(),MoveAddPastMul(),CollapseRepeatedAdd(),CollapseRepeatedMul(),MoveMulPastMaxPool(),AbsorbAddIntoMultiThreshold(),FactorOutMulSignMagnitude(),AbsorbMulIntoMultiThreshold(),Absorb1BitMulIntoMatMul(),Absorb1BitMulIntoConv()]
 t=time.monotonic()
 for i,trn in enumerate(transforms):
  d['current_transform']=type(trn).__name__;save()
  model=model.transform(trn)
  for clean in [RemoveIdentityOps(),GiveUniqueNodeNames(),GiveReadableTensorNames(),InferDataTypes()]:model=model.transform(clean)
 d['transform_seconds']=time.monotonic()-t;d['before']=counts(baseline);d['after']=counts(model)
 model.save(str(p/'skip_scalar.onnx'));d['model_sha256']=hashlib.sha256((p/'skip_scalar.onnx').read_bytes()).hexdigest()
 inputs=root/'fork_rewrite_multiframe_20261211'; x=np.load(inputs/'inputs.npz')['x'];meta=json.loads((inputs/'inputs.json').read_text())
 for i,name in enumerate(meta['names']):
  d['current_case']=name;save();ys=[];dur=[]
  for m in (baseline,model):
   t=time.monotonic();y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[i:i+1]})[m.graph.output[0].name]).copy();dur.append(time.monotonic()-t);ys.append(y)
  a,b=ys;assert a.size==b.size==1000 and np.isfinite(a).all() and np.isfinite(b).all()
  d['cases'].append({'name':name,'sha256':meta['input_sha256'][i],'exact_matches':int(np.count_nonzero(a==b)),'max_abs_error':float(np.abs(a-b).max()),'top1_before':int(a.argmax()),'top1_after':int(b.argmax()),'inference_seconds':dur});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
