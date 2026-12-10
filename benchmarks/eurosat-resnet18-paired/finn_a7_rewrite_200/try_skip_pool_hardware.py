from pathlib import Path
import inspect,json,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.transformation.fpgadataflow.convert_to_hw_layers import InferGlobalAccPoolLayer
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
from finn.builder.build_dataflow_steps import step_convert_to_hw
import finn.transformation.streamline as sl
import finn.transformation.streamline.reorder as reorder
root=Path(__file__).resolve().parents[1];d=root/'finn_perchannel_a7'
result={'status':'started','scope':'one-node exclusion; CPU samples then FINN hardware-operator conversion, no RTL'}
t=time.monotonic()
try:
 ref=ModelWrapper(str(d/'disagreement_before_target.onnx'))
 n=next(n for n in ref.graph.node if n.name=='MatMul_10')
 target_weight=ref.get_initializer(n.input[1]).copy()
 def is_target(model,node):
  for inp in node.input:
   w=model.get_initializer(inp)
   if w is not None and w.shape==target_weight.shape and np.array_equal(w,target_weight):return True
  return False
 src=inspect.getsource(reorder.MoveScalarMulPastMatMul).replace('class MoveScalarMulPastMatMul(', 'class SelectiveMove(')
 old='consumer is not None and consumer.op_type == "MatMul":'
 new='consumer is not None and consumer.op_type == "MatMul" and not is_target(model, consumer):'
 assert src.count(old)==1
 env=dict(vars(reorder));env['is_target']=is_target;exec(src.replace(old,new),env)
 selective=env['SelectiveMove']
 passes=['ConvertSubToAdd','ConvertDivToMul','BatchNormToAffine','ConvertSignToThres','MoveMulPastMaxPool','AbsorbScalarBiasIntoMultiThreshold','MoveScalarLinearPastInvariants','MoveScalarMulPastIm2Col','MoveAddPastMul','MoveScalarAddPastMatMul','MoveAddPastConv','MoveScalarMulPastMatMul','MoveScalarMulPastConv','MoveAddPastMul','CollapseRepeatedAdd','CollapseRepeatedMul','MoveMulPastMaxPool','AbsorbAddIntoMultiThreshold','FactorOutMulSignMagnitude','AbsorbMulIntoMultiThreshold','Absorb1BitMulIntoMatMul','Absorb1BitMulIntoConv']
 m=ModelWrapper(str(d/'rewritten_skip_matmul10_hash.onnx'))
 m=m.transform(InferGlobalAccPoolLayer())
 m=m.transform(sl.MoveScalarLinearPastInvariants())
 m=m.transform(selective())
 for name in passes:
  m=m.transform(selective() if name=='MoveScalarMulPastMatMul' else getattr(sl,name)())
  for cleanup in ('RemoveIdentityOps','GiveUniqueNodeNames','GiveReadableTensorNames','InferDataTypes'):
   m=m.transform(getattr(sl,cleanup)())
 m.save(str(d/'pool_rewritten_skip_hash.onnx'))
 before=ModelWrapper(str(d/'finn_estimates/intermediate_models/step_streamline.onnx'))
 data=np.load(root/'test_subset.npz')
 checks=[]
 for index in (0,79,159,166):
  x=data['x'][index:index+1]
  a=execute_onnx(before,{before.graph.input[0].name:x})[before.graph.output[0].name]
  b=execute_onnx(m,{m.graph.input[0].name:x})[m.graph.output[0].name]
  checks.append({'index':index,'before_top1':int(a.argmax()),'after_top1':int(b.argmax()),'max_abs_diff':float(np.max(np.abs(a-b)))})
 result['checks']=checks
 print('CPU_CHECKS',json.dumps(checks),flush=True)
 target_nodes=[n for n in m.graph.node if n.op_type=='MatMul' and is_target(m,n)]
 result['matching_target_nodes']=[{'name':n.name,'input_dtype':str(m.get_tensor_datatype(n.input[0]))} for n in target_nodes]
 hwdir=d/'pool_rewritten_skip_hash_hw'
 hwdir.mkdir(exist_ok=True)
 cfg=DataflowBuildConfig(output_dir=str(hwdir),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,enable_build_pdb_debug=False)
 h=step_convert_to_hw(m,cfg)
 h.save(str(hwdir/'converted.onnx'))
 result['status']='converted'
except Exception as e:
 result.update(status='failed',error=str(e),traceback=traceback.format_exc())
 print(result['traceback'],flush=True)
result['elapsed_seconds']=time.monotonic()-t
(d/'skip_pool_hardware_attempt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
