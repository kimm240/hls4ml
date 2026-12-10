#!/usr/bin/env python3
import json
from pathlib import Path
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=Path(__file__).resolve().parent/'project'
expected=np.loadtxt(root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',dtype=np.int64).reshape(220,11)
got=np.loadtxt(p/'tb_data/csim_results.log').reshape(220,11)
diff=np.abs(got-expected)
result={'samples':220,'total':int(diff.size),'matched':int(np.count_nonzero(diff==0)),
        'max_abs_error':float(diff.max()),'mismatched_samples':int(np.count_nonzero((diff!=0).any(axis=1))),
        'scope':'host HLS C simulation; same integer RF reference; no RTL or FPGA result'}
(p.parent/'csim_result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
if np.any(diff): raise SystemExit(1)
