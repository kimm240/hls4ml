import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import onnx,hls4ml,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
p=Path(__file__).parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"same FP32 ONNX model into hls4ml Vitis io_stream backend on xc7z020; experimental lowered graph; CPU equivalence passed for pre-rename graph","stages":[],"limits":["ONNX graph required shape metadata, channel layout and Gemm adaptations","host C simulation is not RTL or board execution","agent development time not independently measured"]}
def save():
 q=p/"hls4ml_stream_fix_csim.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"hls4ml_stream_fix_csim.json")
def stage(name,fn):
 d["state"]=name;save();a=time.monotonic()
 try:
  v=fn();d["stages"].append({"name":name,"status":"passed","seconds":time.monotonic()-a});save();return v
 except BaseException as e:
  d["stages"].append({"name":name,"status":"failed","seconds":time.monotonic()-a,"error":repr(e),"traceback":traceback.format_exc()});save();raise
try:
 m=ModelWrapper(str(p/"rf_squarepool_channels_last_lowered.onnx"))
 m.rename_tensor("input","rf_iq")
 cfg=stage("configure",lambda:hls4ml.utils.config_from_onnx_model(m,granularity="name",backend="Vitis",default_precision="float",default_reuse_factor=64))
 h=stage("convert",lambda:hls4ml.converters.convert_from_onnx_model(m,output_dir=str(p/"hls4ml_stream_fix_csim"),project_name="rf_square",backend="Vitis",hls_config=cfg,part="xc7z020clg400-1",clock_period=40,io_type="io_stream"))
 stage("write",h.write);d["layers"]=[{"name":x.name,"type":x.class_name} for x in h.get_layers()]
 stage("compile",h.compile)
 def predict220():
  x=np.load("/home/user/ai-toolchain-benchmark-20261208/rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].transpose(0,2,3,1).copy()
  ref=np.load(p/"onnx_outputs.npy")
  y=np.asarray(h.predict(x)).reshape(220,11)
  diff=np.abs(y-ref)
  d["csim"]={"samples":220,"scores":int(y.size),"top1_agreement":int(np.sum(y.argmax(1)==ref.argmax(1))),"exact_scores":int(np.sum(y==ref)),"max_abs_error":float(diff.max()),"mean_abs_error":float(diff.mean())}
  np.save(p/"hls4ml_stream_fix_outputs.npy",y)
  if not np.isfinite(y).all():raise RuntimeError("non-finite HLS outputs")
  return y
 stage("predict220",predict220)
 d["state"]="passed" if d["csim"]["top1_agreement"]==220 and d["csim"]["max_abs_error"]<1e-4 else "mismatch"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
