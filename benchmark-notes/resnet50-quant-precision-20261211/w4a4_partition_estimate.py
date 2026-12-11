from pathlib import Path
import os,time,json,traceback,datetime
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
from finn.builder.build_dataflow_steps import step_create_dataflow_partition,step_minimize_bit_width_datatype_only,step_specialize_layers,step_loop_rolling
from finn.builder.build_dataflow_phases import phase_optimize_hardware
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant4_gap_partition_estimate_20261211';p.mkdir(exist_ok=True)
out=p/'build';(out/'intermediate_models').mkdir(parents=True,exist_ok=True)
d={'state':'running','scope':'FINN partition, specialization and analytical estimate for experimentally rewritten 4-bit ResNet50','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'folding':'default, no target FPS','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stages':[],'limitations':['Analytical estimates only, not RTL simulation, synthesis, timing closure or board measurement','default folding is not optimized','partition may omit CPU preprocessing or postprocessing','three-image graph comparisons do not prove correctness','4-bit fake quant agreed with FP32 on 0/32 unlabeled inputs; feasibility only']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
try:
 cfg=DataflowBuildConfig(output_dir=str(out),fpga_part=d['target'],synth_clk_period_ns=d['clock_ns'],generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
 m=ModelWrapper(str(root/'quant4_reducemean_gap_retry_20261211/hardware_converted.onnx'))
 for fn in [step_create_dataflow_partition,step_minimize_bit_width_datatype_only,step_specialize_layers,step_loop_rolling,phase_optimize_hardware]:
  name=fn.__name__;d.update(state='running',current_stage=name);save();t=time.monotonic()
  try:m=fn(m,cfg)
  except Exception as e:
   d['stages'].append({'name':name,'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()});d['state']='failed';break
  d['stages'].append({'name':name,'status':'completed','seconds':time.monotonic()-t,'nodes':len(m.graph.node)})
  m.save(str(p/(name+'.onnx')));save()
 else:d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
