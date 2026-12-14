import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.channels_last import ConvertToChannelsLastAndClean
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.fold_constants import FoldConstants
from qonnx.transformation.general import GiveUniqueNodeNames
p=Path(__file__).parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"experimental QONNX automatic AveragePool channels-last conversion of metadata-annotated RF model, compared to original CPU ONNX","limits":["QONNX custom ops are CPU executed here","no hls4ml/RTL/board result","model/layout rewrite must be assessed independently"]}
def save():
 q=p/"automatic_channels_last.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"automatic_channels_last.json")
save()
try:
 m=ModelWrapper(str(p/"rf_squarepool_fp32_metadata.onnx"));t0=time.monotonic()
 for tr in [InferShapes(),ConvertToChannelsLastAndClean(make_input_channels_last=True),InferShapes(),FoldConstants(),GiveUniqueNodeNames()]:m=m.transform(tr)
 d["transform_seconds"]=time.monotonic()-t0
 dest=p/"rf_squarepool_automatic_channels_last.onnx";m.save(str(dest));d["onnx_sha256"]=hashlib.sha256(dest.read_bytes()).hexdigest()
 x=np.load("/home/user/ai-toolchain-benchmark-20261208/rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].copy()
 xx=x.transpose(0,2,3,1).copy();ref=np.load(p/"onnx_outputs.npy")
 d["input_shape"]=list(m.get_tensor_shape(m.graph.input[0].name));d["output_shape"]=list(m.get_tensor_shape(m.graph.output[0].name))
 assert tuple(d["input_shape"])==tuple(xx[0:1].shape)
 out=[];t0=time.monotonic()
 for i in range(len(xx)):
  r=execute_onnx(m,{m.graph.input[0].name:xx[i:i+1]});out.append(np.asarray(r[m.graph.output[0].name]))
 y=np.concatenate(out);diff=np.abs(y-ref)
 d.update(cpu_check_seconds=time.monotonic()-t0,samples=220,scores=int(y.size),exact_scores=int(np.sum(y==ref)),
 top1_agreement=int(np.sum(y.argmax(1)==ref.argmax(1))),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()))
 np.save(p/"automatic_channels_last_outputs.npy",y)
 d["state"]="passed" if d["top1_agreement"]==220 and d["max_abs_error"]<1e-4 else "mismatch"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
