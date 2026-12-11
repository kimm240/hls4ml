from pathlib import Path
import json,time,traceback
import numpy as np,onnxruntime as ort
p=Path(__file__).resolve().parent
out=p/"cap64_lut8192_detection_compare.json"
d={"state":"running","scope":"one resized COCO128 image; HLS C-simulation raw heads vs FP32 ONNX Runtime; CPU ONNX decode and class-aware NMS; no ground-truth accuracy or FPGA performance","confidence_threshold":0.25,"nms_iou_threshold":0.45,"matching_iou_threshold":0.5}
def iou(box,others):
 xy1=np.maximum(box[:2],others[:,:2]);xy2=np.minimum(box[2:],others[:,2:])
 wh=np.maximum(xy2-xy1,0);inter=wh[:,0]*wh[:,1]
 a=np.prod(np.maximum(box[2:]-box[:2],0));b=np.prod(np.maximum(others[:,2:]-others[:,:2],0),axis=1)
 return inter/np.maximum(a+b-inter,1e-12)
def nms(pred):
 pred=pred[0];score_mat=pred[:,5:]*pred[:,4,None]
 cls=score_mat.argmax(axis=1);score=score_mat[np.arange(len(cls)),cls]
 keep=score>0.25
 box=pred[keep,:4].copy();score=score[keep];cls=cls[keep]
 box=np.concatenate((box[:,:2]-box[:,2:]/2,box[:,:2]+box[:,2:]/2),axis=1)
 order=np.argsort(-score,kind="stable");kept=[]
 while order.size and len(kept)<300:
  i=int(order[0]);kept.append(i);rest=order[1:]
  if not len(rest):break
  order=rest[~((cls[rest]==cls[i])&(iou(box[i],box[rest])>0.45))]
 return [{"class":int(cls[i]),"score":float(score[i]),"xyxy":[float(x) for x in box[i]]} for i in kept]
def matched(a,b):
 used=set();pairs=[]
 for i,x in enumerate(a):
  candidates=[j for j,y in enumerate(b) if j not in used and y["class"]==x["class"]]
  if not candidates:continue
  scores=iou(np.array(x["xyxy"]),np.array([b[j]["xyxy"] for j in candidates]))
  k=int(scores.argmax())
  if scores[k]>=0.5:
   j=candidates[k];used.add(j);pairs.append({"reference_index":i,"hls_index":j,"iou":float(scores[k]),"score_abs_difference":abs(x["score"]-b[j]["score"])})
 return pairs
start=time.monotonic()
try:
 opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
 opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
 decoder=ort.InferenceSession(str(p/"raw_heads_decode.onnx"),sess_options=opt,providers=["CPUExecutionProvider"])
 ref=np.load(p/"ort_reference_one.npz");actual=np.load(p/"cap64_lut8192_outputs_one.npz")
 names=["Conv_46_out0","Conv_53_out0","Conv_59_out0"]
 pred0=decoder.run(["global_out"],{n:ref[f"head{i}"] for i,n in enumerate(names)})[0]
 pred1=decoder.run(["global_out"],{n:actual[f"head{i}"] for i,n in enumerate(names)})[0]
 assert np.isfinite(pred0).all() and np.isfinite(pred1).all()
 det0=nms(pred0);det1=nms(pred1);pairs=matched(det0,det1)
 d.update(state="completed",reference_detections=det0,hls_detections=det1,matched_pairs=pairs,
          reference_count=len(det0),hls_count=len(det1),matched_count=len(pairs),
          reference_unmatched=len(det0)-len(pairs),hls_unmatched=len(det1)-len(pairs))
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-start
out.write_text(json.dumps(d,indent=2)+chr(10));print(json.dumps(d,indent=2))
if d["state"]!="completed":raise SystemExit(1)
