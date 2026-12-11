#!/usr/bin/env python3
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=Path(__file__).resolve().parent/'project'
inputs=np.loadtxt(root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',dtype=np.int32).reshape(220,2,1,128)
expected=np.loadtxt(root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64).reshape(220,11)
data=p/'tb_data';data.mkdir(exist_ok=True)
np.savetxt(data/'tb_input_features.dat',inputs.transpose(0,2,3,1).reshape(220,-1),fmt='%d')
np.savetxt(data/'tb_output_predictions.dat',expected,fmt='%d')
(p/'build_opt.tcl').write_text('array set opt { reset 1 csim 1 synth 0 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
print('PREPARED_220')
