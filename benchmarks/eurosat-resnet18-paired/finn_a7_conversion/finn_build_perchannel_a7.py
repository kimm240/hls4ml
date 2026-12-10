import os,json,time,traceback,datetime
from finn.builder.build_dataflow import build_dataflow_cfg
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root='/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/finn_perchannel_a7'
t=time.monotonic()
d={'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model':root+'/model_qonnx.onnx','target':'xczu7ev-ffvc1156-2-e','quantization':'8-bit per-channel weights and input, 7-bit ReLU PTQ; calibrated with 100 validation images'}
cfg=DataflowBuildConfig(output_dir=root+'/finn_estimates',fpga_part=d['target'],synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
try:
 r=build_dataflow_cfg(d['model'],cfg);d['builder_status']=r;d['status']='failed' if r else 'generated_estimates'
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
open(root+'/build_attempt.json','w').write(json.dumps(d,indent=2));print(json.dumps(d,indent=2),flush=True)
