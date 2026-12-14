import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import numpy as np,onnx,onnxruntime as ort
from onnx import helper
p=Path(__file__).parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"infer intermediate ONNX shapes and attach initializer value_info, preserving arithmetic and weights"}
def save():
 q=p/"metadata_adapt.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"metadata_adapt.json")
save()
try:
 raw=onnx.load(str(p/"rf_squarepool_fp32.onnx"));orig={w.name:hashlib.sha256(w.SerializeToString()).hexdigest() for w in raw.graph.initializer}
 m=onnx.shape_inference.infer_shapes(raw,strict_mode=True)
 present={x.name for x in list(m.graph.value_info)+list(m.graph.input)+list(m.graph.output)}
 added=[]
 for w in m.graph.initializer:
  if w.name not in present:m.graph.value_info.append(helper.make_tensor_value_info(w.name,w.data_type,w.dims));added.append(w.name)
 assert {w.name:hashlib.sha256(w.SerializeToString()).hexdigest() for w in m.graph.initializer}==orig
 onnx.checker.check_model(m);dest=p/"rf_squarepool_fp32_metadata.onnx";onnx.save(m,str(dest))
 so=ort.SessionOptions();so.intra_op_num_threads=1;so.inter_op_num_threads=1
 a=ort.InferenceSession(str(p/"rf_squarepool_fp32.onnx"),so,providers=["CPUExecutionProvider"])
 b=ort.InferenceSession(str(dest),so,providers=["CPUExecutionProvider"])
 x=np.load("/home/user/ai-toolchain-benchmark-20261208/rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
 ya=np.concatenate([a.run(None,{"input":x[i:i+1]})[0] for i in range(len(x))])
 yb=np.concatenate([b.run(None,{"input":x[i:i+1]})[0] for i in range(len(x))])
 assert np.array_equal(ya,yb)
 d.update(state="passed",initializer_metadata_added=len(added),initializer_names=added,
 weights_unchanged=True,onnx_sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
 samples=220,exact_scores=int(np.sum(ya==yb)),scores=int(ya.size),max_abs_error=float(np.max(np.abs(ya-yb))))
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
