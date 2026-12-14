import os,sys,json,time,hashlib,datetime,traceback
from pathlib import Path
from collections import Counter
import numpy as np
import torch,onnx,onnxruntime as ort
base=Path("/home/user/ai-toolchain-benchmark-20261208");p=Path(__file__).parent
work=base/"engines/allo-rf-squarepool-20261212";sys.path.insert(0,str(work))
from rf_square_pool_model import NetSquare
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"limits":["one fixed batch shape","CPU ONNX validation only, not hls4ml or FPGA","FP32 model differs from integer board design","agent development time not independently timed"]}
def save():
 q=p/"result.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"result.json")
save();t=time.monotonic()
try:
 torch.set_num_threads(1);model=NetSquare().eval();model.load_state_dict(torch.load(work/"weights.pt",map_location="cpu",weights_only=True))
 x=np.load(base/"rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
 ref=np.load(work/"outputs.npz")["fp32"]
 prior=json.loads((work/"result.json").read_text())
 assert hashlib.sha256(x.tobytes()).hexdigest()==prior["input_sha256"]
 assert hashlib.sha256(ref.tobytes()).hexdigest()==prior["fp32_output_sha256"]
 target=p/"rf_squarepool_fp32.onnx";t0=time.monotonic()
 torch.onnx.export(model,(torch.from_numpy(x[0:1]),),str(target),input_names=["input"],output_names=["output"],opset_version=13,dynamo=False)
 d["export_seconds"]=time.monotonic()-t0
 net=onnx.load(str(target));onnx.checker.check_model(net);d["operator_counts"]=dict(Counter(n.op_type for n in net.graph.node))
 d["onnx_sha256"]=hashlib.sha256(target.read_bytes()).hexdigest();d["weights_sha256"]=prior["weights_sha256"];d["input_sha256"]=prior["input_sha256"]
 opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
 sess=ort.InferenceSession(str(target),sess_options=opt,providers=["CPUExecutionProvider"]);t0=time.monotonic()
 y=np.concatenate([sess.run(None,{"input":x[i:i+1]})[0] for i in range(len(x))],axis=0)
 d["onnx_cpu_220_seconds"]=time.monotonic()-t0
 diff=np.abs(y-ref);d.update(samples=220,scores=int(y.size),top1_agreement=int(np.sum(y.argmax(1)==ref.argmax(1))),
 exact_scores=int(np.sum(y==ref)),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()))
 assert np.isfinite(y).all() and d["top1_agreement"]==220 and d["max_abs_error"]<1e-4
 np.save(p/"onnx_outputs.npy",y);d["state"]="passed"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
