from pathlib import Path
import os,time,json,traceback,datetime,hashlib
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_datatypes import InferDataTypes
from finn.transformation.streamline.reorder import MoveScalarLinearPastInvariants,MoveScalarMulPastMatMul
from finn.transformation.fpgadataflow.convert_to_hw_layers import InferGlobalAccPoolLayer
from finn.builder.build_dataflow_steps import step_convert_to_hw
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_global_pool_reorder_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Convert global average pooling early, move reciprocal across Flatten and MatMul, then attempt FINN HW conversion','target':'xczu7ev-ffvc1156-2-e','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limitations':['experimental graph rewrite; floating point reassociation changes values','three samples are not a correctness or accuracy proof','partial builder step only, no synthesis or FPGA performance']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
try:
 source=root/'realcal_im2col_hw_20261211/im2col_rewrite.onnx'
 m=ModelWrapper(str(source));t=time.monotonic()
 n=m.transform(InferGlobalAccPoolLayer()).transform(MoveScalarLinearPastInvariants()).transform(MoveScalarMulPastMatMul()).transform(InferDataTypes())
 d['transform_seconds']=time.monotonic()-t;n.save(str(p/'candidate.onnx'));d['model_sha256']=hashlib.sha256((p/'candidate.onnx').read_bytes()).hexdigest()
 d['tail']=[{'op':v.op_type,'name':v.name,'inputs':[{'name':i,'dtype':str(n.get_tensor_datatype(i))} for i in v.input]} for v in list(n.graph.node)[-8:]]
 m=ModelWrapper(str(source));meta=json.loads((root/'fork_rewrite_multiframe_20261211/inputs.json').read_text());x=np.load(root/'fork_rewrite_multiframe_20261211/inputs.npz')['x'];d['cases']=[]
 for i,name in enumerate(meta['names']):
  d.update(state='validating',current_case=name);save();ys=[];times=[]
  for v in (m,n):
   t=time.monotonic();y=np.asarray(execute_onnx(v,{v.graph.input[0].name:x[i:i+1]})[v.graph.output[0].name]).copy();times.append(time.monotonic()-t);ys.append(y)
  a,b=ys;assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all();diff=np.abs(a-b)
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'exact_matches':int(np.count_nonzero(diff==0)),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean()),'top1_before':int(a.argmax()),'top1_after':int(b.argmax()),'inference_seconds':times});save()
 d['state']='hardware_conversion';save()
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part=d['target'],synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 t=time.monotonic()
 try:
  hw=step_convert_to_hw(n,cfg);hw.save(str(p/'converted.onnx'));d['hardware_conversion']={'status':'completed','node_count':len(hw.graph.node)}
 except Exception as e:d['hardware_conversion']={'status':'failed','error':str(e),'traceback':traceback.format_exc()}
 d['hardware_conversion']['seconds']=time.monotonic()-t;d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
