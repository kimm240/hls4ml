from pathlib import Path
import json,os,time,traceback,datetime
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_steps import step_generate_estimate_reports
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_link_rtl_codegen_20261211'
d={'state':'running','scope':'Estimate generated ResNet50 partition including inserted width converters and placeholder FIFOs','limits':['analytical estimate only; no HLS synthesis or cycle-accurate simulation','includes depth-2 placeholder FIFOs and width converters, but excludes memory controllers and CPU Transpose','manual folding and FIFO deadlock, behavior and timing not validated','target does not fit before or after this estimate'],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 q=p/'estimate.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'estimate_result.json')
save()
try:
 cfg=DataflowBuildConfig(output_dir=str(p/'estimate'),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,enable_build_pdb_debug=False)
 m=ModelWrapper(str(p/'result_model.onnx'));t=time.monotonic();m=step_generate_estimate_reports(m,cfg);d['seconds']=time.monotonic()-t
 report=p/'estimate/report';d['resources']=json.loads((report/'estimate_layer_resources.json').read_text())['total'];d['performance']=json.loads((report/'estimate_network_performance.json').read_text());d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
