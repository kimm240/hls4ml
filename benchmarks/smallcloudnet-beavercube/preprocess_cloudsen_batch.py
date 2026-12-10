from pathlib import Path
import json,time,traceback
import numpy as np,torch,torch.nn.functional as F,onnxruntime as ort
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
p=Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube');t=time.monotonic();r={'scope':'4 validation and 4 test ROIs, exploratory preprocessing; original training overlap unknown','status':'started','preprocessing':'RGB bands 4,3,2 /10000 clipped; Gaussian sigma 1.6 and area resize 512->32; label 16x16 majority'}
try:
 torch.set_num_threads(2);raw=np.load(p/'cloudsen_real_batch_raw.npz');img=raw['rgb'].astype(np.float32);label=raw['label'].astype(np.int64);assert img.shape==(8,3,512,512)
 x=torch.from_numpy(np.clip(img/10000.0,0,1));g=torch.arange(-5,6,dtype=torch.float32);k=torch.exp(-(g**2)/(2*1.6**2));k=k/k.sum();k2=(k[:,None]*k[None,:])[None,None].repeat(3,1,1,1)
 x=F.conv2d(F.pad(x,(5,5,5,5),mode='reflect'),k2,groups=3);x=F.interpolate(x,size=(32,32),mode='area').numpy().astype(np.float32)
 block=label.reshape(8,32,16,32,16).transpose(0,1,3,2,4).reshape(8,32,32,256);votes=np.stack([(block==c).sum(-1) for c in range(4)],axis=-1);y=votes.argmax(-1);valid=(block<4).any(-1)
 o=ort.SessionOptions();o.intra_op_num_threads=2;o.inter_op_num_threads=1;s=ort.InferenceSession(str(p/'smallcloudnet_32_fp32.onnx'),sess_options=o,providers=['CPUExecutionProvider']);ref=np.concatenate([s.run(None,{'image':xi[None]})[0] for xi in x]);q=ModelWrapper(str(p/'finn_quant8/model_qonnx_clean.onnx'));z=np.concatenate([execute_onnx(q,{q.graph.input[0].name:xi[None]})[q.graph.output[0].name] for xi in x]);agreement=[float((a.argmax(0)==b.argmax(0)).mean()) for a,b in zip(ref,z)]
 np.savez_compressed(p/'cloudsen_real_batch_32.npz',input=x,label=y,valid=valid,fp32=ref,finn_quant_synthetic=z)
 r.update(status='completed',synthetic_calibrated_finn_pixel_agreement_per_image=agreement,validation_indices=[0,1,2,3],test_indices=[4,5,6,7])
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
r['elapsed_seconds']=time.monotonic()-t;(p/'cloudsen_real_batch_preprocess.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2),flush=True)
