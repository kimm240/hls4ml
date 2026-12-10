#!/bin/bash
set -e
cd /home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/hls4ml/first_layer_minimal
ulimit -s unlimited
ulimit -v 12582912
/usr/bin/time -p /tools/Xilinx/Vitis/2024.2/vcxx/libexec/clang++ -O0 -Wno-unknown-pragmas -I /tools/Xilinx/Vitis/2024.2/include -I ../generated/firmware -I ../generated/firmware/nnet_utils test.cpp -o first_layer_test > build_clang.log 2>&1
/usr/bin/time -p ./first_layer_test > run_clang.log 2>&1
/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python - <<'PY' > compare_clang.log
import json,numpy as np
a=np.fromfile('actual_nhwc.f32',dtype=np.float32)
b=np.fromfile('expected_nhwc.f32',dtype=np.float32)
assert a.shape==b.shape==(112*112*64,) and np.isfinite(a).all()
err=np.abs(a-b)
r={'scope':'first generated convolution only; one real image; fixed vs FP32','count':int(a.size),'max_abs':float(err.max()),'mean_abs':float(err.mean()),'rmse':float(np.sqrt(np.mean((a-b)**2))),'reference_min':float(b.min()),'reference_max':float(b.max()),'hls_min':float(a.min()),'hls_max':float(a.max())}
open('comparison.json','w').write(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
PY
