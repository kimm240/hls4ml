import argparse,ctypes,hashlib,json,os,sys,time,traceback
from pathlib import Path
import numpy as np,onnxruntime as ort,torch
from torch.utils.data import DataLoader,Subset
root=Path("/home/user/ai-toolchain-benchmark-20261208")
sys.path.insert(0,str(root/"upstream/yolov5"))
from utils.dataloaders import create_dataloader
import val
p=Path(__file__).resolve().parent
out=p/"scalar_lut8192_same96_eval_20261214";out.mkdir(exist_ok=True)
cache=out/"cache";cache.mkdir(exist_ok=True)
parser=argparse.ArgumentParser();parser.add_argument("--limit",type=int,default=96);args=parser.parse_args()
assert 1<=args.limit<=96
record=out/("result_smoke.json" if args.limit==1 else "result_96.json")
d={"state":"running","scope":f"{args.limit} COCO128 train-subset images; original FP32 ONNX CPU versus scalar-buffer generated HLS C simulation with CPU decode and NMS; no FPGA performance or held-out accuracy","precision":"default fixed<32,12>, max fixed<64,32>, sigmoid table 8192 fixed<24,2>","processed_hls":0,"hls_cache_hits":0,"frame_timings":[]}
def save():
 q=record.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,record)
save()
try:
 torch.set_num_threads(1)
 base=torch.load(str(root/"models/yolov5n.pt"),map_location="cpu",weights_only=False)["model"].float().eval()
 names=base.names;stride=int(base.stride.max());del base
 expected=json.loads((root/"yolo/coco128_fp32_same96_20261211/result.json").read_text())["evaluation_images"]
 _,ds=create_dataloader(str(root/"datasets/coco128/images/train2017"),640,1,stride,pad=0.0,rect=False,workers=0)
 indices=[i for i in range(len(ds)) if i%4!=0]
 assert len(indices)==96
 selected=[Path(ds.im_files[i]).name for i in indices]
 assert selected==expected
 indices=indices[:args.limit]
 d["evaluation_images"]=selected[:args.limit]
 libs=list((p/"cap64_lut8192_scalar_zcu104_20261211"/"firmware").glob("myproject-*.so"))
 assert len(libs)==1,libs
 libsha=hashlib.sha256(libs[0].read_bytes()).hexdigest();assert libsha=="6d8c585a9f25426e91a4315440ec32a26617aac9c3bbb35284522baeb3f58d84";d["library_sha256"]=libsha
 lib=ctypes.CDLL(str(libs[0]));ptr=ctypes.POINTER(ctypes.c_float);fn=lib.myproject_float;fn.argtypes=[ptr,ptr,ptr,ptr];fn.restype=None
 options=ort.SessionOptions();options.intra_op_num_threads=1;options.inter_op_num_threads=1
 options.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
 original=ort.InferenceSession(str(root/"yolo/clean.onnx"),sess_options=options,providers=["CPUExecutionProvider"])
 decode=ort.InferenceSession(str(p/"raw_heads_decode.onnx"),sess_options=options,providers=["CPUExecutionProvider"])
 headnames=["Conv_46_out0","Conv_53_out0","Conv_59_out0"]
 class Model(torch.nn.Module):
  def __init__(self,mode):
   super().__init__();self.dummy=torch.nn.Parameter(torch.zeros(1),requires_grad=False);self.names=names;self.mode=mode
  def forward(self,im,augment=False):
   x=np.ascontiguousarray(im.detach().cpu().numpy(),dtype=np.float32)
   assert x.shape==(1,3,640,640)
   if self.mode=="ort":
    return torch.from_numpy(original.run(["global_out"],{"global_in":x})[0])
   input_sha=hashlib.sha256(x.tobytes()).hexdigest()
   f=cache/(input_sha+"_"+libsha+".npz")
   if f.exists():
    with np.load(f,allow_pickle=False) as z:
     assert str(z["input_sha"])==input_sha and str(z["library_sha"])==libsha
     decoded=z["decoded"].copy()
    d["hls_cache_hits"]+=1
   else:
    shapes=[(1,255,80,80),(1,255,40,40),(1,255,20,20)]
    outputs=[np.zeros(sh,dtype=np.float32) for sh in shapes]
    t=time.monotonic();fn(x.ctypes.data_as(ptr),*[a.ctypes.data_as(ptr) for a in outputs]);hls_time=time.monotonic()-t
    assert all(np.isfinite(a).all() for a in outputs)
    t=time.monotonic();decoded=decode.run(["global_out"],dict(zip(headnames,outputs)))[0];decode_time=time.monotonic()-t
    assert decoded.shape==(1,25200,85) and np.isfinite(decoded).all()
    tmp=f.with_suffix(".tmp")
    with tmp.open("wb") as handle:np.savez(handle,decoded=decoded,input_sha=input_sha,library_sha=libsha)
    os.replace(tmp,f)
    d["frame_timings"].append({"input_sha256":input_sha,"hls_csim_seconds":hls_time,"cpu_decode_seconds":decode_time})
   d["processed_hls"]+=1;save()
   return torch.from_numpy(decoded)
 def loader():return DataLoader(Subset(ds,indices),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn)
 data={"val":str(root/"datasets/coco128/images/train2017"),"nc":80,"names":names}
 def evaluate(mode):
  model=Model(mode).eval()
  t=time.monotonic()
  metrics,_,timing=val.run(data,batch_size=1,imgsz=640,conf_thres=.001,iou_thres=.6,max_det=300,workers=0,
                           half=False,model=model,dataloader=loader(),save_dir=out,plots=False,verbose=False)
  return {"precision":float(metrics[0]),"recall":float(metrics[1]),"map50":float(metrics[2]),
          "map50_95":float(metrics[3]),"reported_preprocess_inference_nms_ms":[float(v) for v in timing],
          "wall_seconds":time.monotonic()-t}
 d["phase"]="fp32_onnx";save();d["fp32_onnx"]=evaluate("ort");save()
 d["phase"]="hls_csim";save();d["hls_csim"]=evaluate("hls")
 d.update(state="completed",phase="done")
except Exception as e:
 d.update(state="failed",error=repr(e),traceback=traceback.format_exc());save();raise
save();print(json.dumps(d,indent=2))
