from pathlib import Path
import json,os,time,traceback,datetime
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_steps import step_generate_estimate_reports
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_full_codegen_legal_simd_20261211'
d={'state':'running','scope':'Re-estimate generated ResNet50 partition after manual legal SIMD adjustments','limits':['analytical estimate only; no HLS synthesis or cycle-accurate simulation','does not include stream-width converters, FIFOs, memory controllers or CPU Transpose','manual folding and potential connection mismatch not validated','target does not fit before or after this estimate'],'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
def save():
 q=p/'estimate.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'estimate_result.json')
save()
try:
 cfg=DataflowBuildConfig(output_dir=str(p/'estimate'),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,enable_build_pdb_debug=False)
 m=ModelWrapper(str(p/'result_model.onnx'));t=time.monotonic();m=step_generate_estimate_reports(m,cfg);d['seconds']=time.monotonic()-t
 report=p/'estimate/report';d['resources']=json.loads((report/'estimate_layer_resources.json').read_text())['total'];d['performance']=json.loads((report/'estimate_network_performance.json').read_text());d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
