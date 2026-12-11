from pathlib import Path
import json,time,hashlib,numpy as np,onnxruntime as ort
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
p=root/'finn/fork_rewrite_multiframe_20261211'
d=json.loads((p/'result.json').read_text());assert d['state']=='completed'
x=np.load(p/'inputs.npz')['x']
opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
model=root/'resnet50_imagenet_v2.onnx';t=time.monotonic();session=ort.InferenceSession(str(model),sess_options=opts,providers=['CPUExecutionProvider'])
r={'state':'completed','scope':'Three selected inputs, FP32 ONNX versus original and rewritten 8-bit QONNX top-1; CPU only, not accuracy study','fp32_model_sha256':hashlib.sha256(model.read_bytes()).hexdigest(),'cases':[],'limitations':['different numerical precision','three arbitrary images, no ground-truth validation','one satellite patch is out-of-domain for ImageNet','not FPGA performance']}
for i,c in enumerate(d['cases']):
 t=time.monotonic();y=session.run(None,{session.get_inputs()[0].name:x[i:i+1]})[0]
 assert np.isfinite(y).all() and y.size==1000
 top=int(y.argmax())
 r['cases'].append({'name':c['name'],'input_sha256':c['input_sha256'],'fp32_top1':top,'quantized_top1':c['baseline_top1'],'same_top1':top==c['baseline_top1'],'fp32_run_seconds':time.monotonic()-t})
(p/'fp32_top1_comparison.json').write_text(json.dumps(r,indent=2)+'\n')
