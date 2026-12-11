from pathlib import Path
import json,os,time,traceback,hashlib,datetime,shutil
import numpy as np
from onnx import helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_datatypes import InferDataTypes
from finn.transformation.streamline.reorder import MoveScalarLinearPastInvariants,MoveScalarMulPastMatMul
from finn.transformation.fpgadataflow.convert_to_hw_layers import InferGlobalAccPoolLayer
from finn.builder.build_dataflow_steps import step_convert_to_hw
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant4_reducemean_gap_retry_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'4-bit ResNet50 ReduceMean to GlobalAveragePool rewrite and FINN hardware conversion retry','stages':[],'limits':['naive 4-bit model agreed with FP32 top1 on 0/32 unlabeled inputs; feasibility only','experimental floating-point reordering may change outputs','3 sample output comparisons are not general proof','no synthesis, connected RTL, FPGA latency or resources','shared host with per-process memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def available(key):
 for l in Path('/proc/meminfo').read_text().splitlines():
  if l.startswith(key+':'):return int(l.split()[1])*1024
 return 0
t=time.monotonic();save()
try:
 while available('MemAvailable')<12*1024**3 or available('SwapFree')<10*1024**3 or shutil.disk_usage(p).free<20*1024**3:
  d['state']='waiting_resources';save();time.sleep(20)
 src=root/'quant4_coco32cal_finn_conversion_20261211/im2col_rewrite.onnx'
 m=ModelWrapper(str(src));old=ModelWrapper(str(src));d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 matches=[(j,n) for j,n in enumerate(m.graph.node) if n.op_type=='ReduceMean']
 assert len(matches)==1
 idx,node=matches[0];shape=m.get_tensor_shape(node.input[0]);axes=m.get_initializer(node.input[1])
 attrs={a.name:helper.get_attribute_value(a) for a in node.attribute}
 assert len(shape)==4 and axes is not None and sorted((int(a)%4 for a in axes.reshape(-1)))==[2,3] and attrs.get('keepdims',1)==1
 d['rewritten_node']={'name':node.name,'shape':shape,'axes':axes.tolist(),'keepdims':1}
 replacement=helper.make_node('GlobalAveragePool',[node.input[0]],list(node.output),name=node.name+'_as_GlobalAveragePool')
 m.graph.node[idx].CopyFrom(replacement)
 pre=p/'gap_before_streamline.onnx';m.save(str(pre))
 inp=root.parent/'vitis_ai_realcal32_20261211';x=np.load(inp/'inputs.npz')['x'];meta=json.loads((inp/'inputs.json').read_text())
 d['state']='validate_gap_equivalence';save();rows=[]
 for j in range(3):
  ts=time.monotonic();a=np.asarray(execute_onnx(old,{old.graph.input[0].name:x[j:j+1]})[old.graph.output[0].name]).reshape(-1)
  b=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[j:j+1]})[m.graph.output[0].name]).reshape(-1)
  assert a.size==b.size==1000 and np.isfinite(a).all() and np.isfinite(b).all()
  diff=np.abs(a-b);rows.append({'name':meta['cases'][j]['name'],'input_sha256':meta['cases'][j]['input_sha256'],'exact_scores':int(np.count_nonzero(diff==0)),'max_abs_error':float(diff.max()),'top1_equal':bool(a.argmax()==b.argmax()),'seconds':time.monotonic()-ts})
  assert np.allclose(a,b,rtol=1e-5,atol=1e-5)
 d['gap_equivalence_cases']=rows;save()
 d['state']='lowering_pool';save();ts=time.monotonic()
 m=m.transform(MoveScalarLinearPastInvariants()).transform(InferDataTypes()).transform(InferGlobalAccPoolLayer()).transform(MoveScalarLinearPastInvariants()).transform(MoveScalarMulPastMatMul()).transform(InferDataTypes())
 d['pool_lower_seconds']=time.monotonic()-ts;d['global_acc_pool_count']=sum(n.op_type=='GlobalAccPool' for n in m.graph.node)
 assert d['global_acc_pool_count']>=1
 m.save(str(p/'pool_lowered.onnx'));d['state']='validate_lowered';save();rows=[]
 for j in range(3):
  ts=time.monotonic();a=np.asarray(execute_onnx(old,{old.graph.input[0].name:x[j:j+1]})[old.graph.output[0].name]).reshape(-1)
  b=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[j:j+1]})[m.graph.output[0].name]).reshape(-1)
  diff=np.abs(a-b);rows.append({'name':meta['cases'][j]['name'],'exact_scores':int(np.count_nonzero(diff==0)),'max_abs_error':float(diff.max()),'top1_equal':bool(a.argmax()==b.argmax()),'seconds':time.monotonic()-ts})
 d['lowered_cases']=rows;save()
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 d['state']='hardware_conversion';save();ts=time.monotonic()
 try:
  m=step_convert_to_hw(m,cfg);m.save(str(p/'hardware_converted.onnx'));d['hardware_conversion']={'status':'completed','seconds':time.monotonic()-ts,'nodes':len(m.graph.node)}
 except Exception as e:d['hardware_conversion']={'status':'failed','seconds':time.monotonic()-ts,'error':repr(e),'traceback':traceback.format_exc()}
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
