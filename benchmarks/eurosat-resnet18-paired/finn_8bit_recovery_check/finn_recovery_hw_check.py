import json,time,traceback
from pathlib import Path
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
from finn.builder.build_dataflow_steps import step_convert_to_hw
root=Path(__file__).resolve().parent/'finn_perchannel/recovery_check'
start=time.monotonic()
d={'status':'started','scope':'convert rewritten streamlined graph into FINN hardware operators'}
try:
 m=ModelWrapper(str(root.parent/'pool_rewritten.onnx'))
 cfg=DataflowBuildConfig(output_dir=str(root/'pool_rewritten_hw'),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],save_intermediate_models=True,enable_build_pdb_debug=False)
 (root/'pool_rewritten_hw').mkdir(exist_ok=True)
 m=step_convert_to_hw(m,cfg)
 m.save(str(root/'pool_rewritten_hw'/'converted.onnx'))
 d['status']='converted'
except Exception as e:
 d.update(status='failed',error=str(e),traceback=traceback.format_exc())
 print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-start
(root/'pool_rewrite_hw_attempt.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
