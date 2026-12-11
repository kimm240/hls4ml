from pathlib import Path
import json,os,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.streamline import *
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_threshold_trace_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Compare corresponding boundary tensors around scalar multiply and MatMul reorder before cleanup on zidane.jpg','limits':['one image','QONNX CPU execution','tensor differences do not establish root cause','not FPGA inference']}
def save():
 t=p/'result.tmp';t.write_text(json.dumps(d,indent=2)+'\n');os.replace(t,p/'result.json')
try:
 m=ModelWrapper(str(root/'realcal_fork_stages_20261211/fork_only.onnx'))
 ts=[ConvertSubToAdd(),ConvertDivToMul(),BatchNormToAffine(),ConvertSignToThres(),MoveMulPastMaxPool(),AbsorbScalarBiasIntoMultiThreshold(),MoveScalarLinearPastInvariants(),MoveAddPastMul(),MoveScalarAddPastMatMul(),MoveAddPastConv()]
 t=time.monotonic()
 for trn in ts:
  m=m.transform(trn)
  for c in [RemoveIdentityOps(),GiveUniqueNodeNames(),GiveReadableTensorNames(),InferDataTypes()]:m=m.transform(c)
 d['prepare_seconds']=time.monotonic()-t
 m.save(str(p/'before.onnx'))
 pairs=[]
 for n in m.graph.node:
  if n.op_type!='Mul' or m.is_fork_node(n) or m.is_join_node(n):continue
  c=m.find_consumer(n.output[0])
  if c is None or c.op_type!='MatMul':continue
  a=m.get_initializer(n.input[1])
  if a is None or not all(z==1 for z in a.shape):continue
  pairs.append({'mul_name':n.name,'matmul_name':c.name,'input':n.input[0],'weight':n.input[1],'scale':float(a.reshape(-1)[0]),'middle':n.output[0],'boundary':c.output[0]})
 d['candidate_pairs']=pairs;d['state']='transforming';save()
 n=m.transform(MoveScalarMulPastMatMul());n.save(str(p/'after.onnx'))
 m=ModelWrapper(str(p/'before.onnx'))
 x=np.load(root/'fork_rewrite_multiframe_20261211/inputs.npz')['x'][1:2]
 d['state']='executing_before';save();t=time.monotonic();a=execute_onnx(m,{m.graph.input[0].name:x},return_full_exec_context=True);d['before_seconds']=time.monotonic()-t
 d['state']='executing_after';save();t=time.monotonic();b=execute_onnx(n,{n.graph.input[0].name:x},return_full_exec_context=True);d['after_seconds']=time.monotonic()-t
 d['comparisons']=[]
 for pair in pairs:
  key=pair['boundary']
  if key not in a or key not in b or a[key].shape!=b[key].shape:continue
  aa,bb=a[key],b[key];diff=np.abs(aa-bb)
  d['comparisons'].append({'boundary':key,'shape':list(aa.shape),'elements':int(aa.size),'changed':int(np.count_nonzero(aa!=bb)),'max_abs':float(diff.max()),'mean_abs':float(diff.mean()),'reference_max_abs':float(np.max(np.abs(aa)))})
  if len(d['comparisons'])>=80:break
 d['threshold_comparisons']=[]
 for node in m.graph.node:
  if node.op_type!='MultiThreshold':continue
  key=node.output[0];inp=node.input[0]
  if key not in a or key not in b or a[key].shape!=b[key].shape:continue
  e=np.abs(a[key]-b[key])
  if not np.any(e):continue
  in_delta=np.abs(a[inp]-b[inp])
  d['threshold_comparisons'].append({'name':node.name,'input':inp,'output':key,'output_changed':int(np.count_nonzero(e)),'output_elements':int(e.size),'output_max_abs':float(e.max()),'input_max_abs':float(in_delta.max()),'input_mean_abs':float(in_delta.mean())})
  if len(d['threshold_comparisons'])>=5:break
 out=m.graph.output[0].name;delta=np.abs(a[out]-b[out]);d['output']={'changed':int(np.count_nonzero(delta)),'max_abs':float(delta.max()),'top1_before':int(a[out].argmax()),'top1_after':int(b[out].argmax())}
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
