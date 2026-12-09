"""Run one labeled-as-synthetic QONNX versus stitched RTL prediction check."""
import json,time,traceback
from pathlib import Path
from qonnx.core.modelwrapper import ModelWrapper
from finn.builder.build_dataflow_config import DataflowBuildConfig,DataflowOutputType,VerificationStepType
from finn.builder.build_dataflow_steps import verify_step,prepare_for_stitched_ip_rtlsim
root=Path(__file__).resolve().parent
out=root/'finn_4d_rtlsim'
t=time.monotonic()
d={'status':'started','scope':'one synthetic RF-shaped input; output class only; not dataset accuracy'}
try:
 m=ModelWrapper(str(out/'intermediate_models/step_create_stitched_ip.onnx'))
 cfg=DataflowBuildConfig(output_dir=str(out),fpga_part='xczu7ev-ffvc1156-2-e',synth_clk_period_ns=10,generate_outputs=[DataflowOutputType.STITCHED_IP],verify_steps=[VerificationStepType.STITCHED_IP_RTLSIM],verify_input_npy=str(root/'verify_input_synthetic.npy'),verify_expected_output_npy=str(root/'verify_expected_synthetic.npy'),save_intermediate_models=True,verify_batch_size=1,enable_build_pdb_debug=False)
 m=prepare_for_stitched_ip_rtlsim(m,cfg)
 verify_step(m,cfg,'stitched_synthetic_class',need_parent=True,batched=True)
 folder=out/'verification_output'
 files=list(folder.glob('verify_stitched_synthetic_class_*'))
 d['artifacts']=[str(x) for x in files]
 if len(files)!=1:raise ValueError(f'Expected one verification output, got {len(files)}')
 d['status']='pass' if '_SUCCESS.' in files[0].name else 'fail'
except Exception as e:d.update(status='failed',error=str(e),traceback=traceback.format_exc());print(d['traceback'],flush=True)
d['elapsed_seconds']=time.monotonic()-t
(root/'stitched_synthetic_verify.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2),flush=True)
