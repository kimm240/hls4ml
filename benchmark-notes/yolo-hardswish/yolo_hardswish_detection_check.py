import sys,json,copy,traceback
from pathlib import Path
import torch,numpy as np
from PIL import Image
sys.path.insert(0,'/work/upstream/yolov5')
from utils.general import non_max_suppression
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(m):
 for name,child in list(m.named_children()):
  if isinstance(child,torch.nn.SiLU):setattr(m,name,Approx())
  else:replace(child)
root=Path('/work/yolo/vitis_ai_hardswish_zero_20261210')
r={'status':'running','scope':'single simply-resized bus image, pre-trained weights, approximate activation, FP32 CPU NMS; no dataset mAP or DPU execution'}
try:
 torch.set_num_threads(1)
 m=torch.load('/work/models/yolov5n.pt',map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 alt=copy.deepcopy(m);replace(alt)
 image=Image.open('/work/yolo/bus.jpg').convert('RGB').resize((640,640))
 x=torch.from_numpy(np.asarray(image).copy()).permute(2,0,1).float().unsqueeze(0)/255.0
 with torch.no_grad():
  a=m(x)[0];b=alt(x)[0]
  na=non_max_suppression(a.clone(),conf_thres=0.25,iou_thres=0.45,max_det=300)[0]
  nb=non_max_suppression(b.clone(),conf_thres=0.25,iou_thres=0.45,max_det=300)[0]
 r.update(status='completed',baseline_detections=na.tolist(),approx_detections=nb.tolist(),baseline_count=len(na),approx_count=len(nb),conf_threshold=0.25,iou_threshold=0.45)
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
(root/'detection_check.json').write_text(json.dumps(r,indent=2)+'\n')
