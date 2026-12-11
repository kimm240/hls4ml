from pathlib import Path
import hashlib,json,os,time
import cv2,numpy as np,onnx,onnxruntime as ort
r=Path('/home/user/ai-toolchain-benchmark-20261208')
p=Path(__file__).resolve().parent
src=r/'yolo/clean.onnx';model=onnx.load(str(src))
heads=['Conv_46_out0','Conv_53_out0','Conv_59_out0']
info={v.name:v for v in model.graph.value_info}
assert all(n in info for n in heads)
for n in heads:model.graph.output.append(info[n])
instrumented=p/'original_with_heads.onnx';onnx.save(model,str(instrumented))
images=sorted((r/'datasets/coco128/images/train2017').glob('*.jpg'))
assert images
im=cv2.imread(str(images[0]));assert im is not None
x=cv2.resize(im,(640,640),interpolation=cv2.INTER_LINEAR)[:,:,::-1].transpose(2,0,1)[None].copy().astype(np.float32)/255
opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
t=time.monotonic()
orig=ort.InferenceSession(str(instrumented),sess_options=opt,providers=['CPUExecutionProvider'])
ref=orig.run(heads,{'global_in':x});del orig
raw=ort.InferenceSession(str(p/'raw_heads.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
got=raw.run(heads,{'global_in':x})
checks=[]
for name,a,b in zip(heads,ref,got):
 assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all()
 d=np.abs(a-b)
 checks.append({'name':name,'shape':list(a.shape),'values':int(a.size),'exact_values':int(np.count_nonzero(d==0)),'max_abs':float(d.max()),'mean_abs':float(d.mean()),'allclose_1e-6':bool(np.allclose(a,b,rtol=1e-6,atol=1e-6))})
result={'state':'completed' if all(c['allclose_1e-6'] for c in checks) else 'mismatch',
 'scope':'one real COCO128 image resized to 640x640; ORT original graph intermediate heads vs extracted graph outputs; decode/NMS and FPGA excluded',
 'image_name':images[0].name,'image_sha256':hashlib.sha256(images[0].read_bytes()).hexdigest(),
 'onnxruntime_version':ort.__version__,'opencv_version':cv2.__version__,'ort_graph_optimization':'disabled','heads':checks,'wall_seconds':time.monotonic()-t}
(p/'ort_equivalence.json').write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
if result['state']!='completed':raise SystemExit(1)
