from pathlib import Path
import json,os,time,traceback,hashlib,datetime
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
import importlib.util
spec=importlib.util.spec_from_file_location('experimental_im2col','/home/user/ai-toolchain-benchmark-20261208/finn-im2col-worktree/src/finn/transformation/streamline/move_scalar_mul_im2col.py')
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);MoveScalarMulPastIm2Col=mod.MoveScalarMulPastIm2Col
from finn.transformation.streamline import Streamline
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_im2col_hw_20261211';p.mkdir(exist_ok=True)
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Apply experimental scalar Im2Col rewrite to calibrated 8-bit ResNet50, compare three inputs, attempt FINN HW conversion for ZCU104','limitations':['one-image calibration','three examples are not dataset accuracy','CPU QONNX reference; hardware conversion is not synthesis','intermediate rewrite is not bit-exact']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def counts(m):
 x=[str(m.get_tensor_datatype(n.input[0])) for n in m.graph.node if n.op_type in ('MatMul','Im2Col')]
 return {'integer':sum('INT' in y for y in x),'float32':sum(y=='FLOAT32' for y in x),'total':len(x)}
try:
 m=ModelWrapper(str(root/'realcal_fork_multiframe_20261211/fork_rewrite.onnx'))
 d['before']=counts(m);d['state']='im2col_rewrite';save();t=time.monotonic()
 n=m.transform(MoveScalarMulPastIm2Col()).transform(Streamline())
 d['rewrite_seconds']=time.monotonic()-t;d['after']=counts(n)
 n.save(str(p/'im2col_rewrite.onnx'));d['model_sha256']=hashlib.sha256((p/'im2col_rewrite.onnx').read_bytes()).hexdigest()
 m=ModelWrapper(str(root/'quant8_realcal_build/intermediate_models/step_streamline.onnx'))
 meta=json.loads((root/'fork_rewrite_multiframe_20261211/inputs.json').read_text());x=np.load(root/'fork_rewrite_multiframe_20261211/inputs.npz')['x']
 d['cases']=[]
 for i,name in enumerate(meta['names']):
  d['state']='validating';d['current_case']=name;save();ys=[];times=[]
  for v in (m,n):
   t=time.monotonic();y=np.asarray(execute_onnx(v,{v.graph.input[0].name:x[i:i+1]})[v.graph.output[0].name]).copy();times.append(time.monotonic()-t);ys.append(y)
  a,b=ys;delta=np.abs(a-b)
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'exact_matches':int(np.count_nonzero(delta==0)),'max_abs_error':float(delta.max()),'top1_before':int(a.argmax()),'top1_after':int(b.argmax()),'inference_seconds':times});save()
 d['state']='hardware_conversion';save();from finn.builder.build_dataflow_steps import step_convert_to_hw
 from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 t=time.monotonic()
 try:
  hw=step_convert_to_hw(n,cfg);hw.save(str(p/'converted.onnx'))
  d['hardware_conversion']={'status':'completed','seconds':time.monotonic()-t,'node_count':len(hw.graph.node)}
 except Exception as e:d['hardware_conversion']={'status':'failed','seconds':time.monotonic()-t,'error':str(e),'traceback':traceback.format_exc()}
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
