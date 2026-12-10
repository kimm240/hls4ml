import sys,os,copy,json,hashlib,time,traceback
from pathlib import Path
import torch
from torch.utils.data import Subset,DataLoader
sys.path.insert(0,'/work/upstream/yolov5')
from utils.dataloaders import create_dataloader
from pytorch_nndct.apis import torch_quantizer
import val
variant=os.environ['YOLO_APPROX_VARIANT']; starts={'last16':41,'last32':25,'all57':0}; assert variant in starts
root=Path('/work/yolo/coco128_raw_head_'+variant+'_20261210');root.mkdir(exist_ok=False)
weights=Path('/work/models/yolov5n.pt');dsroot=Path('/work/datasets/coco128')
r={'status':'running','scope':'YOLOv5n approximation with original weights, quantized raw heads plus FP32 CPU decode/NMS, 32/96 disjoint COCO128 training-subset split; CPU fake quant, not DPU execution','weights_sha256':hashlib.sha256(weights.read_bytes()).hexdigest()}
def save():(root/'result.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace_activations(model,start):
 count=[0]
 def visit(node):
  for name,child in list(node.named_children()):
   if isinstance(child,torch.nn.SiLU):
    i=count[0];count[0]+=1
    if i>=start:setattr(node,name,Approx())
   else:visit(child)
 visit(model)
 if count[0]!=57:raise RuntimeError('unexpected activation count')
class RawDetect(torch.nn.Module):
 def __init__(self,head):
  super().__init__();self.m=head.m;self.na=head.na;self.no=head.no;self.nl=head.nl
  for key in ('i','f','type','np'):setattr(self,key,getattr(head,key))
 def forward(self,x):
  z=[]
  for i in range(self.nl):
   y=self.m[i](x[i]);bs,_,ny,nx=y.shape
   z.append(y.view(bs,self.na,self.no,ny,nx).permute(0,1,3,4,2).contiguous())
  return tuple(z)
def decode(raw,head):
 out=[]
 if len(raw)!=head.nl:raise RuntimeError('unexpected raw head count')
 for i,x in enumerate(raw):
  bs,na,ny,nx,no=x.shape;grid,anchor=head._make_grid(nx,ny,i)
  xy,wh,conf=x.sigmoid().split((2,2,head.nc+1),4)
  xy=(xy*2+grid)*head.stride[i];wh=(wh*2)**2*anchor
  out.append(torch.cat((xy,wh,conf),4).view(bs,na*nx*ny,no))
 return torch.cat(out,1)
class Adapter(torch.nn.Module):
 def __init__(self,model,head,names):super().__init__();self.model=model;self.head=head;self.names=names
 def forward(self,x,augment=False):return decode(self.model(x),self.head)
save()
try:
 torch.set_num_threads(1);m=torch.load(str(weights),map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 r['variant']=variant;replace_activations(m,starts[variant])
 original_head=copy.deepcopy(m.model[-1]).eval();rawmodel=copy.deepcopy(m);rawmodel.model[-1]=RawDetect(rawmodel.model[-1]);rawmodel.eval()
 data={'val':str(dsroot/'images/train2017'),'nc':80,'names':m.names}
 unused,ds=create_dataloader(data['val'],640,1,int(m.stride.max()),pad=0.0,rect=False,workers=0)
 if len(ds)!=128:raise RuntimeError('unexpected dataset size')
 ci=[i for i in range(128) if i%4==0];ei=[i for i in range(128) if i%4!=0]
 if len(ci)!=32 or len(ei)!=96 or set(ci)&set(ei):raise RuntimeError('bad split')
 cal=DataLoader(Subset(ds,ci),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn);ev=DataLoader(Subset(ds,ei),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn)
 sample=next(iter(cal))[0].float()/255.0
 with torch.no_grad():
  expected=m(sample)[0];raw=rawmodel(sample);decoded=decode(raw,original_head);diff=(expected-decoded).abs()
 r['cpu_decode_equivalence']={'shape':list(decoded.shape),'max_abs':float(diff.max()),'mean_abs':float(diff.mean())}
 if decoded.shape!=expected.shape or float(diff.max())>0.0001:raise RuntimeError('raw CPU decode mismatch')
 r.update(stage='calibration',calibration_count=32,evaluation_count=96,calibration_images=[Path(ds.im_files[i]).name for i in ci],evaluation_images=[Path(ds.im_files[i]).name for i in ei]);save()
 qdir=root/'quant';qdir.mkdir();q=torch_quantizer('calib',copy.deepcopy(rawmodel),(sample,),output_dir=str(qdir),device=torch.device('cpu'))
 with torch.no_grad():
  for images,_,_,_ in cal:q.quant_model(images.float()/255.0)
 q.export_quant_config();r['stage']='fake_quant_eval';save()
 qt=torch_quantizer('test',copy.deepcopy(rawmodel),(sample,),output_dir=str(qdir),device=torch.device('cpu'))
 adapter=Adapter(qt.quant_model,original_head,m.names)
 dest=root/'evaluation';dest.mkdir()
 vals,maps,times=val.run(data,batch_size=1,imgsz=640,conf_thres=.001,iou_thres=.6,max_det=300,workers=0,half=False,model=adapter,dataloader=ev,save_dir=dest,plots=False,verbose=False)
 r['fake_quant']={'precision':float(vals[0]),'recall':float(vals[1]),'map50':float(vals[2]),'map50_95':float(vals[3]),'reported_preprocess_inference_nms_ms':[float(x) for x in times]}
 r.update(status='completed',stage='done')
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
