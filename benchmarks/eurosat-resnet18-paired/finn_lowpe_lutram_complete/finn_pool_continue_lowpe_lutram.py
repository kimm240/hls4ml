import json,time,datetime,traceback
from pathlib import Path
from finn.builder.build_dataflow import build_dataflow_cfg
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType
from finn.builder.build_dataflow_steps import step_create_dataflow_partition,step_minimize_bit_width_datatype_only,step_specialize_layers,step_loop_rolling
from finn.builder.build_dataflow_phases import phase_optimize_hardware,phase_build_hardware,phase_generate_outputs
root=Path(__file__).resolve().parent/'finn_perchannel'
t=time.monotonic()
d={'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'model':str(root/'pool_rewritten_hw/converted.onnx'),'target':'xczu7ev-ffvc1156-2-e','scope':'continue from experimental converted graph; PE=1 distributed threshold memory experiment, no fresh end-to-end verification'}
steps=[step_create_dataflow_partition,step_minimize_bit_width_datatype_only,step_specialize_layers,step_loop_rolling,phase_optimize_hardware,phase_build_hardware,phase_generate_outputs]
cfg=DataflowBuildConfig(output_dir=str(root/'pool_continued_lowpe_lutram'),fpga_part=d['target'],synth_clk_period_ns=10,folding_config_file=str(root/'folding_lowpe_lutram.json'),generate_outputs=[DataflowOutputType.ESTIMATE_REPORTS],steps=steps,save_intermediate_models=True,verbose=True,enable_build_pdb_debug=False)
try:
 r=build_dataflow_cfg(d['model'],cfg);d.update(builder_status=r,status='failed' if r else 'generated_estimates')
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(root/'pool_continue_lowpe_lutram_build.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
