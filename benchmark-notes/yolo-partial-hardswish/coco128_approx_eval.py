import sys,copy,json,hashlib,time,traceback
from pathlib import Path
import torch
sys.path.insert(0,'/work/upstream/yolov5')
from utils.dataloaders import create_dataloader
import val
root=Path('/work/yolo/coco128_approx_eval_20261210');root.mkdir(exist_ok=False)
dataset=Path('/work/datasets/coco128');weights=Path('/work/models/yolov5n.pt')
r={'status':'running','scope':'COCO128 first 128 COCO train2017 images; FP32 CPU, same pretrained weights and preprocessing, not independent test, not quantized or DPU','dataset_zip_sha256':hashlib.sha256(Path('/work/datasets/coco128.zip').read_bytes()).hexdigest(),'weights_sha256':hashlib.sha256(weights.read_bytes()).hexdigest(),'variants':{}}
def save(): (root/'result.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(model,start):
 count=[0];selected=[]
 def visit(mod):
  for name,child in list(mod.named_children()):
   if isinstance(child,torch.nn.SiLU):
    i=count[0];count[0]+=1
    if i>=start:setattr(mod,name,Approx());selected.append(i)
   else:visit(child)
 visit(model)
 if count[0]!=57:raise RuntimeError('unexpected SiLU count')
 return selected
save()
try:
 torch.set_num_threads(1)
 m=torch.load(str(weights),map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 data={'val':str(dataset/'images/train2017'),'nc':80,'names':m.names}
 loader,ds=create_dataloader(data['val'],640,1,int(m.stride.max()),pad=0.5,rect=True,workers=0)
 if len(ds)!=128:raise RuntimeError('unexpected dataset size: '+str(len(ds)))
 r['images']=len(ds);r['settings']={'imgsz':640,'batch':1,'conf_thres':0.001,'nms_iou':0.6,'max_det':300,'rect':True,'threads':1};save()
 for name,start in [('original',57),('last16',41),('last32',25),('all57',0)]:
  model=copy.deepcopy(m);selected=replace(model,start);run=root/name;run.mkdir()
  r['current']=name;save();t=time.monotonic()
  metrics,maps,timing=val.run(data,batch_size=1,imgsz=640,conf_thres=0.001,iou_thres=0.6,max_det=300,workers=0,half=False,model=model,dataloader=loader,save_dir=run,plots=False,verbose=False)
  r['variants'][name]={'replaced_count':len(selected),'precision':float(metrics[0]),'recall':float(metrics[1]),'map50':float(metrics[2]),'map50_95':float(metrics[3]),'elapsed_seconds':time.monotonic()-t,'per_class_ap50_95':[float(x) for x in maps],'reported_preprocess_inference_nms_ms':[float(x) for x in timing]};save()
 r['status']='completed';r.pop('current',None)
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
