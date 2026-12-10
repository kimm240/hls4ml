import sys,copy,json,hashlib,time,traceback
from pathlib import Path
import torch
from torch.utils.data import Subset,DataLoader
sys.path.insert(0,'/work/upstream/yolov5')
from utils.dataloaders import create_dataloader
from pytorch_nndct.apis import torch_quantizer
import val
root=Path('/work/yolo/coco128_fakequant_eval_20261210');root.mkdir(exist_ok=False)
dsroot=Path('/work/datasets/coco128');weights=Path('/work/models/yolov5n.pt')
r={'status':'running','scope':'COCO128 train2017 subset; 32 calibration, 96 disjoint evaluation; FP32 and Vitis AI PyTorch fake quant on CPU, not held-out pretraining data, not DPU','dataset_zip_sha256':hashlib.sha256(Path('/work/datasets/coco128.zip').read_bytes()).hexdigest(),'weights_sha256':hashlib.sha256(weights.read_bytes()).hexdigest(),'results':{}}
def save():(root/'result.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(m,start):
 count=[0]
 def visit(node):
  for name,child in list(node.named_children()):
   if isinstance(child,torch.nn.SiLU):
    i=count[0];count[0]+=1
    if i>=start:setattr(node,name,Approx())
   else:visit(child)
 visit(m)
 if count[0]!=57:raise RuntimeError('unexpected SiLU module count')
class Adapter(torch.nn.Module):
 def __init__(self,model,names,quantized):super().__init__();self.model=model;self.names=names;self.quantized=quantized
 def forward(self,x,augment=False):return self.model(x) if self.quantized else self.model(x,augment=augment)
def metrics(model,data,loader,dest):
 dest.mkdir(exist_ok=True)
 out,maps,times=val.run(data,batch_size=1,imgsz=640,conf_thres=.001,iou_thres=.6,max_det=300,workers=0,half=False,model=model,dataloader=loader,save_dir=dest,plots=False,verbose=False)
 return {'precision':float(out[0]),'recall':float(out[1]),'map50':float(out[2]),'map50_95':float(out[3]),'reported_preprocess_inference_nms_ms':[float(x) for x in times]}
save()
try:
 torch.set_num_threads(1)
 original=torch.load(str(weights),map_location='cpu')['model'].float().eval()
 for op in original.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 data={'val':str(dsroot/'images/train2017'),'nc':80,'names':original.names}
 unused,ds=create_dataloader(data['val'],640,1,int(original.stride.max()),pad=0.0,rect=False,workers=0)
 if len(ds)!=128:raise RuntimeError('expected 128 images')
 ci=[i for i in range(128) if i%4==0];ei=[i for i in range(128) if i%4!=0]
 assert len(ci)==32 and len(ei)==96 and not set(ci)&set(ei)
 r.update(calibration_images=[Path(ds.im_files[i]).name for i in ci],evaluation_images=[Path(ds.im_files[i]).name for i in ei],settings={'imgsz':640,'batch':1,'rect':False,'threads':1,'conf_thres':0.001,'nms_iou':0.6,'max_det':300});save()
 cal=DataLoader(Subset(ds,ci),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn)
 ev=DataLoader(Subset(ds,ei),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn)
 sample=next(iter(cal))[0].float()/255.0
 for label,start in [('original',57),('last16',41),('last32',25),('all57',0)]:
  r['current']=label;r['stage']='fp32';save();m=copy.deepcopy(original);replace(m,start);m.eval();t=time.monotonic()
  row={'fp32':metrics(Adapter(m,original.names,False),data,ev,root/(label+'_fp32'))};r['results'][label]=row;save()
  r['stage']='calibration';save();qdir=root/(label+'_quant');qdir.mkdir()
  q=torch_quantizer('calib',copy.deepcopy(m),(sample,),output_dir=str(qdir),device=torch.device('cpu'))
  with torch.no_grad():
   for images,_,_,_ in cal:q.quant_model(images.float()/255.0)
  q.export_quant_config();r['stage']='fake_quant_eval';save()
  qt=torch_quantizer('test',copy.deepcopy(m),(sample,),output_dir=str(qdir),device=torch.device('cpu'))
  row['fake_quant']=metrics(Adapter(qt.quant_model,original.names,True),data,ev,root/(label+'_fakequant'))
  row['elapsed_seconds']=time.monotonic()-t;save()
 r.update(status='completed');r.pop('current',None);r.pop('stage',None)
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
