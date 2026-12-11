from pathlib import Path
import os,time,json,traceback,datetime
p=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_im2col_hw_20261211')
d={'state':'importing','scope':'FINN step_convert_to_hw for experimentally rewritten calibrated ResNet50; no synthesis','target':'xczu7ev-ffvc1156-2-e','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 q=p/'hw_result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'hw_result.json')
save()
try:
 from qonnx.core.modelwrapper import ModelWrapper
 from finn.builder.build_dataflow_steps import step_convert_to_hw
 from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
 n=ModelWrapper(str(p/'im2col_rewrite.onnx'))
 cfg=DataflowBuildConfig(output_dir=str(p/'build'),fpga_part=d['target'],synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 d['state']='converting';save();t=time.monotonic()
 try:
  hw=step_convert_to_hw(n,cfg);hw.save(str(p/'converted.onnx'));d['conversion']={'status':'completed','node_count':len(hw.graph.node)}
 except Exception as e:d['conversion']={'status':'failed','error':str(e),'traceback':traceback.format_exc()}
 d['conversion']['seconds']=time.monotonic()-t;d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
