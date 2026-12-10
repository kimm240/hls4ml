import sys,copy,json,hashlib,time,traceback
from pathlib import Path
import torch,numpy as np
from PIL import Image
sys.path.insert(0,'/work/upstream/yolov5')
from utils.general import non_max_suppression
root=Path('/work/yolo/vitis_ai_partial_hardswish_zidane_20261210');root.mkdir(exist_ok=False)
r={'status':'running','scope':'single resized zidane image, FP32 CPU, no retraining, exploratory layer-selection sweep; not detection accuracy or DPU runtime'}
def save(): (root/'sweep.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(model,selected):
 count=[0];names=[]
 def visit(mod,prefix=''):
  for key,child in list(mod.named_children()):
   name=(prefix+'.'+key).strip('.')
   if isinstance(child,torch.nn.SiLU):
    i=count[0];count[0]+=1
    if i in selected:setattr(mod,key,Approx());names.append(name)
   else:visit(child,name)
 visit(model)
 return count[0],names
def match(a,b):
 used=set();pairs=[]
 for i,x in enumerate(a):
  candidates=[]
  for j,y in enumerate(b):
   if j in used or int(x[5])!=int(y[5]):continue
   l=max(x[0],y[0]);t=max(x[1],y[1]);rr=min(x[2],y[2]);bb=min(x[3],y[3]);inter=max(0,rr-l)*max(0,bb-t)
   area=lambda z:max(0,z[2]-z[0])*max(0,z[3]-z[1])
   iou=inter/max(area(x)+area(y)-inter,1e-12)
   if iou>=0.5:candidates.append((iou,j))
  if candidates:
   iou,j=max(candidates);used.add(j);pairs.append({'baseline':i,'candidate':j,'iou':iou})
 return pairs
save();start=time.monotonic()
try:
 torch.set_num_threads(1);path=Path('/work/models/yolov5n.pt');r['weights_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 model=torch.load(str(path),map_location='cpu')['model'].float().eval()
 for op in model.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 img=Image.open('/work/upstream/yolov5/data/images/zidane.jpg').convert('RGB').resize((640,640));x=torch.from_numpy(np.asarray(img).copy()).permute(2,0,1).float().unsqueeze(0)/255.0
 with torch.no_grad():base=model(x)[0];base_det=non_max_suppression(base.clone(),conf_thres=0.25,iou_thres=0.45,max_det=300)[0].tolist()
 r['baseline_detections']=base_det;r['patterns']=[];save()
 patterns={'first8':range(0,8),'first16':range(0,16),'first32':range(0,32),'last8':range(49,57),'last16':range(41,57),'last32':range(25,57),'even':range(0,57,2),'odd':range(1,57,2),'all':range(57)}
 for label,indices in patterns.items():
  m=copy.deepcopy(model);total,names=replace(m,set(indices))
  if total!=57:raise RuntimeError('unexpected SiLU count '+str(total))
  with torch.no_grad():z=m(x)[0];det=non_max_suppression(z.clone(),conf_thres=0.25,iou_thres=0.45,max_det=300)[0].tolist()
  d=(base-z).abs();pairs=match(base_det,det)
  r['patterns'].append({'pattern':label,'selected_indices':list(indices),'replaced_names':names,'baseline_count':len(base_det),'candidate_count':len(det),'matched_iou50_class':len(pairs),'matches':pairs,'candidate_detections':det,'max_abs_output':float(d.max()),'mean_abs_output':float(d.mean())});save()
 r.update(status='completed',elapsed_seconds=time.monotonic()-start)
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
