from pathlib import Path
import json,os,time,traceback,hashlib,datetime,importlib.util
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_datatypes import InferDataTypes
from finn.transformation.streamline import Streamline
from finn.transformation.streamline.reorder import MoveLinearPastFork,MoveScalarLinearPastInvariants,MoveScalarMulPastMatMul
from finn.transformation.fpgadataflow.convert_to_hw_layers import InferGlobalAccPoolLayer
from finn.builder.build_dataflow_steps import step_qonnx_to_finn,step_tidy_up,step_streamline,step_convert_to_hw
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant4mixedpc_auto_spatial_conversion_20261211';p.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('experimental_im2col','/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src/finn/transformation/streamline/move_scalar_mul_im2col.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
d={'state':'starting','scope':'w4 full pipeline with combined spatial mean and multithreshold-bias fixes','target':'xczu7ev-ffvc1156-2-e','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stages':[],'limits':['new 32-image calibration, differs from earlier FINN hardware graph','three sample CPU comparisons do not prove accuracy or bit equivalence','experimental floating point rewrites can change output; W4 prior 31/32 top1 agreed with pre-rewrite quantized model','hardware operation conversion is not synthesis, timing or FPGA execution','shared host with per-process memory limit']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 src=root/'quant4mixedpc_coco32cal_20261211/resnet50_qonnx.onnx';d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part=d['target'],synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 m=ModelWrapper(str(src))
 transforms=[
  ('qonnx_to_finn',lambda z:step_qonnx_to_finn(z,cfg)),
  ('tidy_up',lambda z:step_tidy_up(z,cfg)),
  ('streamline',lambda z:step_streamline(z,cfg)),
  ('fork_rewrite',lambda z:z.transform(MoveLinearPastFork()).transform(Streamline())),
  ('im2col_rewrite',lambda z:z.transform(mod.MoveScalarMulPastIm2Col()).transform(Streamline())),
  ('global_pool_rewrite',lambda z:z.transform(InferGlobalAccPoolLayer()).transform(MoveScalarLinearPastInvariants()).transform(MoveScalarMulPastMatMul()).transform(InferDataTypes())),
 ]
 for name,fn in transforms:
  d.update(state='transforming',current_stage=name);save();t=time.monotonic()
  try:m=fn(m)
  except Exception as e:
   d['stages'].append({'name':name,'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()});d['state']='failed';break
  elapsed=time.monotonic()-t;path=p/(name+'.onnx');m.save(str(path))
  d['stages'].append({'name':name,'status':'completed','seconds':elapsed,'nodes':len(m.graph.node),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()});save()
 else:
  inp=root.parent/'vitis_ai_realcal32_20261211';x=np.load(inp/'inputs.npz')['x'];meta=json.loads((inp/'inputs.json').read_text())
  baseline=np.load(root/'quant4mixedpc_coco32cal_20261211/outputs.npz')['brevitas'];d['cases']=[]
  for i in range(3):
   d.update(state='validating',current_case=meta['cases'][i]['name']);save();t=time.monotonic()
   y=np.asarray(execute_onnx(m,{m.graph.input[0].name:x[i:i+1]})[m.graph.output[0].name]).reshape(-1);ref=baseline[i].reshape(-1)
   assert y.size==ref.size==1000 and np.isfinite(y).all() and np.isfinite(ref).all()
   delta=np.abs(y-ref);d['cases'].append({'name':meta['cases'][i]['name'],'input_sha256':meta['cases'][i]['input_sha256'],'exact_matches':int(np.count_nonzero(delta==0)),'max_abs_error':float(delta.max()),'mean_abs_error':float(delta.mean()),'brevitas_top1':int(ref.argmax()),'converted_top1':int(y.argmax()),'seconds':time.monotonic()-t});save()
  d.update(state='hardware_conversion',current_stage='step_convert_to_hw');save();t=time.monotonic()
  try:
   m=step_convert_to_hw(m,cfg);m.save(str(p/'hardware_converted.onnx'));d['hardware_conversion']={'status':'completed','seconds':time.monotonic()-t,'nodes':len(m.graph.node)}
  except Exception as e:d['hardware_conversion']={'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()}
  d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
