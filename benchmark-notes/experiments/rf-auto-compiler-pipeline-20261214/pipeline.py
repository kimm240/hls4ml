import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import numpy as np,onnx,hls4ml
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.transformation.channels_last import ConvertToChannelsLastAndClean
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.fold_constants import FoldConstants
from qonnx.transformation.gemm_to_matmul import GemmToMatMul
from qonnx.transformation.general import GiveUniqueNodeNames
base=Path("/home/user/ai-toolchain-benchmark-20261208");p=Path(__file__).parent
raw=base/"rf/hls4ml_squarepool_fp32_20261214/rf_squarepool_fp32.onnx"
reference=base/"rf/hls4ml_squarepool_fp32_20261214/onnx_outputs.npy"
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"single scripted raw RF ONNX -> QONNX -> patched hls4ml -> host C simulation","stages":[],
"limits":["experimental three hls4ml changes and QONNX AveragePool patch","graph inputs/outputs limited to this single fixed-shape model","channels-last transform and Gemm lowering are compiler steps, not unmodified hls4ml","host C simulation is not RTL or FPGA execution","agent development time not independently measured"]}
def save():
 q=p/"result.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"result.json")
def stage(name,fn):
 d["state"]=name;save();t=time.monotonic()
 try:
  v=fn();d["stages"].append({"name":name,"status":"passed","seconds":time.monotonic()-t});save();return v
 except BaseException as e:
  d["stages"].append({"name":name,"status":"failed","seconds":time.monotonic()-t,"error":repr(e),"traceback":traceback.format_exc()});save();raise
save();start=time.monotonic()
try:
 original=onnx.load(str(raw));d["raw_onnx_sha256"]=hashlib.sha256(raw.read_bytes()).hexdigest()
 d["raw_initializers"]=len(original.graph.initializer);d["raw_value_info"]=len(original.graph.value_info)
 assert len(original.graph.input)==1 and len(original.graph.output)==1
 def transform():
  m=ModelWrapper(original)
  for tr in [InferShapes(),ConvertToChannelsLastAndClean(make_input_channels_last=True),InferShapes(),GemmToMatMul(),InferShapes(),FoldConstants(),GiveUniqueNodeNames()]:
   m=m.transform(tr)
  if m.graph.input[0].name=="input":m.rename_tensor("input","rf_iq")
  assert all(n.domain=="qonnx.custom_op.channels_last" for n in m.graph.node if n.op_type=="AveragePool")
  m.save(str(p/"transformed.onnx"));return m
 m=stage("qonnx_transform",transform);d["transformed_sha256"]=hashlib.sha256((p/"transformed.onnx").read_bytes()).hexdigest()
 cfg=stage("hls_config",lambda:hls4ml.utils.config_from_onnx_model(m,granularity="name",backend="Vitis",default_precision="float",default_reuse_factor=64))
 h=stage("hls_convert",lambda:hls4ml.converters.convert_from_onnx_model(m,output_dir=str(p/"project"),project_name="rf_auto",backend="Vitis",hls_config=cfg,part="xc7z020clg400-1",clock_period=40))
 stage("hls_write",h.write);stage("host_compile",h.compile)
 x=np.load(base/"rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].transpose(0,2,3,1).copy();ref=np.load(reference)
 def predict():return np.asarray(h.predict(x)).reshape(220,11)
 y=stage("host_csim_220",predict);diff=np.abs(y-ref)
 d["comparison"]={"samples":len(y),"scores":int(y.size),"top1_agreement":int(np.sum(y.argmax(1)==ref.argmax(1))),
 "exact_scores":int(np.sum(y==ref)),"max_abs_error":float(diff.max()),"mean_abs_error":float(diff.mean())}
 np.save(p/"outputs.npy",y)
 d["generated_cpp_sha256"]=hashlib.sha256((p/"project/firmware/rf_auto.cpp").read_bytes()).hexdigest()
 d["state"]="passed" if np.isfinite(y).all() and d["comparison"]["top1_agreement"]==220 and d["comparison"]["max_abs_error"]<1e-4 else "mismatch"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-start;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
