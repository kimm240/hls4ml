import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import onnx,hls4ml
p=Path(__file__).parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"same FP32 ONNX model into hls4ml Vitis backend on xc7z020; raw ONNX first","stages":[],"limits":["raw ONNX route before layout adaptation","host C simulation is not RTL or board execution","agent development time not independently measured"]}
def save():
 q=p/"hls4ml_raw.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"hls4ml_raw.json")
def stage(name,fn):
 d["state"]=name;save();a=time.monotonic()
 try:
  v=fn();d["stages"].append({"name":name,"status":"passed","seconds":time.monotonic()-a});save();return v
 except BaseException as e:
  d["stages"].append({"name":name,"status":"failed","seconds":time.monotonic()-a,"error":repr(e),"traceback":traceback.format_exc()});save();raise
try:
 m=onnx.load(str(p/"rf_squarepool_fp32.onnx"))
 cfg=stage("configure",lambda:hls4ml.utils.config_from_onnx_model(m,granularity="name",backend="Vitis",default_precision="float",default_reuse_factor=64))
 h=stage("convert",lambda:hls4ml.converters.convert_from_onnx_model(m,output_dir=str(p/"hls4ml_raw"),project_name="rf_square",backend="Vitis",hls_config=cfg,part="xc7z020clg400-1",clock_period=40))
 stage("write",h.write);d["layers"]=[{"name":x.name,"type":x.class_name} for x in h.get_layers()]
 d["state"]="generated"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
