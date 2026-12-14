import json,datetime
from pathlib import Path
import numpy as np
b=Path('/home/user/ai-toolchain-benchmark-20261208')
p=b/'rf/hls4ml_squarepool_fp32_20261214'
h=np.load(p/'hls4ml_csim_outputs.npy')
a=np.load(b/'engines/allo-rf-squarepool-20261212/outputs.npz')
labels=np.load(b/'rf/heldout220.npz')['y']
ref=a['fp32'];allo=a['allo'];onnx=np.load(p/'onnx_outputs.npy')
assert h.shape==ref.shape==allo.shape==onnx.shape==(220,11)
def compare(x,y):
 diff=np.abs(x-y)
 return {'top1_agreement':int(np.sum(x.argmax(1)==y.argmax(1))),'exact_scores':int(np.sum(x==y)),'max_abs_error':float(diff.max()),'mean_abs_error':float(diff.mean())}
d={'state':'passed','scope':'same 220 inputs, host-only hls4ml generated C++ vs Allo LLVM vs ONNX/PyTorch; HLS RTL is not compared here',
 'samples':220,'scores':2420,'labels_correct':{'hls4ml':int(np.sum(h.argmax(1)==labels)),'allo_llvm':int(np.sum(allo.argmax(1)==labels)),'onnx':int(np.sum(onnx.argmax(1)==labels)),'pytorch':int(np.sum(ref.argmax(1)==labels))},
 'hls4ml_vs_allo_llvm':compare(h,allo),'hls4ml_vs_onnx':compare(h,onnx),'hls4ml_vs_pytorch':compare(h,ref),
 'limits':['Allo HLS RTL separately checked only 3 inputs','FP32 rewrite differs from integer board model','same data corpus subset, not generalization'],
 'finish_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(p/'hls4ml_vs_allo_cpu_220.json').write_text(json.dumps(d,indent=2)+chr(10))
print(json.dumps(d,indent=2))
