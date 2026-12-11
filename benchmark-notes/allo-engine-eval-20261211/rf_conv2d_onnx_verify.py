from pathlib import Path
import os,sys,time,json,traceback,hashlib,datetime,collections
import numpy as np
import torch,onnx,onnxruntime as ort
base=Path('/home/user/ai-toolchain-benchmark-20261208')
p=base/'engines/allo-rf-conv2d-eval-20261211';p.mkdir(exist_ok=True)
sys.path.insert(0,str(p))
from rf_rewrite_model import Net2
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'ONNX export and CPU runtime verification of Conv2d rewrite of same RF model','limits':['FP32 ONNX CPU execution, not Allo, HLS, RTL or FPGA','220 held-out same-corpus frames are not a general equivalence proof','Conv2d and AvgPool graph differs from original Conv1d/mean even though weights and function correspond']}
def save():
 q=p/'onnx_verify.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'onnx_verify.json')
t=time.monotonic();save()
try:
 torch.set_num_threads(1);model=Net2().eval();wp=base/'engines/allo-rf-eval-20261211/rf_conv2d_equivalent.pt'
 model.load_state_dict(torch.load(wp,map_location='cpu',weights_only=True),strict=True)
 data=np.load(base/'rf/heldout220.npz');x=np.asarray(data['x'],np.float32)[:,:,None,:].copy();ref=np.load(base/'engines/allo-rf-eval-20261211/rewrite_equivalence_outputs.npz')['rewrite']
 assert x.shape==(220,2,1,128) and ref.shape==(220,11)
 path=p/'rf_conv2d_fp32.onnx';d['state']='exporting';save();ts=time.monotonic()
 torch.onnx.export(model,torch.from_numpy(x[:1]),str(path),input_names=['iq'],output_names=['logits'],opset_version=17,dynamo=False)
 d['export_seconds']=time.monotonic()-ts;m=onnx.load(str(path));onnx.checker.check_model(m)
 d['onnx_sha256']=hashlib.sha256(path.read_bytes()).hexdigest();d['operators']=dict(collections.Counter(n.op_type for n in m.graph.node))
 opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
 session=ort.InferenceSession(str(path),sess_options=opt,providers=['CPUExecutionProvider'])
 d['state']='evaluating';save();ts=time.monotonic()
 y=np.concatenate([session.run(None,{'iq':x[j:j+1]})[0] for j in range(len(x))])
 d['evaluation_seconds']=time.monotonic()-ts;delta=np.abs(y-ref)
 d.update(state='completed',samples=len(x),elements=int(y.size),top1_agreement=int(np.sum(y.argmax(1)==ref.argmax(1))),max_abs_error=float(delta.max()),mean_abs_error=float(delta.mean()),input_sha256=hashlib.sha256(x.tobytes()).hexdigest())
 assert np.isfinite(y).all() and np.allclose(y,ref,rtol=1e-5,atol=1e-5)
 np.savez_compressed(p/'onnx_verify_outputs.npz',onnx=y,pytorch=ref)
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();print(json.dumps(d,indent=2))
