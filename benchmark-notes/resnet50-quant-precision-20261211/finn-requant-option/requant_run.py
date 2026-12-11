
from pathlib import Path
import os,sys,json,time,traceback,datetime,hashlib,collections
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from finn.builder.build_dataflow_steps import step_convert_to_hw
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
f=root/'finn';bits=int(sys.argv[1]);p=f/'mixedpc_requant_option_20261212'/('w%d'%bits);p.mkdir(exist_ok=True)
d={'state':'starting','bits_internal':bits,'requant_bitwidth_threshold':8,'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'target':'xczu7ev-ffvc1156-2-e','limits':['FINN graph and CPU generic operator checks, not RTL or FPGA','only four exploratory inputs','approximate uniform thresholds do not prove equality for all boundary values','requant vs thresholding may change numerical output','host compilation timing not agent development time or FPGA latency']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t=time.monotonic();save()
try:
 src=f/('quant%dmixedpc_auto_spatial_conversion_20261211'%bits)/'global_pool_rewrite.onnx'
 d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 original=ModelWrapper(str(src))
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part=d['target'],synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False,requant_bitwidth_threshold=8)
 d['state']='hardware_conversion';save();ts=time.monotonic()
 hw=step_convert_to_hw(original,cfg);d['conversion_seconds']=time.monotonic()-ts
 hw.save(str(p/'hardware_converted.onnx'));d['operator_counts']=dict(collections.Counter(n.op_type for n in hw.graph.node));d['state']='validating';d['cases']=[];save()
 x=np.load(root/'vitis_ai_realcal32_20261211/inputs.npz')['x']
 meta=json.loads((root/'vitis_ai_realcal32_20261211/inputs.json').read_text())['cases']
 for i in [0,1,2,11]:
  ts=time.monotonic()
  a=np.asarray(execute_onnx(original,{original.graph.input[0].name:x[i:i+1]})[original.graph.output[0].name]).reshape(-1)
  b=np.asarray(execute_onnx(hw,{hw.graph.input[0].name:x[i:i+1]})[hw.graph.output[0].name]).reshape(-1)
  assert a.size==b.size==1000 and np.isfinite(a).all() and np.isfinite(b).all()
  diff=np.abs(a-b);d['cases'].append({'name':meta[i]['name'],'input_sha256':meta[i]['input_sha256'],'exact_scores':int(np.count_nonzero(diff==0)),'top1_equal':bool(a.argmax()==b.argmax()),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean()),'seconds':time.monotonic()-ts});save()
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
