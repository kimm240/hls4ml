import copy,hashlib,json,os,sys,time,traceback
from pathlib import Path
import torch,torchvision,cv2,numpy as np
from torch.utils.data import Subset,DataLoader
r=Path('/home/user/ai-toolchain-benchmark-20261208')
sys.path.insert(0,str(r/'upstream/yolov5'))
from utils.dataloaders import create_dataloader
import val
out=r/'yolo/coco128_fp32_approximations_same96_20261211'
out.mkdir(exist_ok=False)
status=out/'result.json'
record={'state':'running','scope':'FP32 original weights with selective SiLU approximations on same 96 COCO128 train subset; CPU only, not independent dataset',
        'environment':{'torch':torch.__version__,'torchvision':torchvision.__version__,'opencv':cv2.__version__,'numpy':np.__version__},
        'weights_sha256':hashlib.sha256((r/'models/yolov5n.pt').read_bytes()).hexdigest()}
def save():
 t=status.with_suffix('.tmp');t.write_text(json.dumps(record,indent=2)+chr(10));os.replace(t,status)
save()
try:
 torch.set_num_threads(1)
 m=torch.load(str(r/'models/yolov5n.pt'),map_location='cpu',weights_only=False)['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 data={'val':str(r/'datasets/coco128/images/train2017'),'nc':80,'names':m.names}
 _,ds=create_dataloader(data['val'],640,1,int(m.stride.max()),pad=0.0,rect=False,workers=0)
 assert len(ds)==128
 indices=[i for i in range(128) if i%4!=0]
 prior=json.loads((r/'yolo/coco128_raw_head_fakequant_20261210/result.json').read_text())
 names=[Path(ds.im_files[i]).name for i in indices]
 assert names==prior['evaluation_images'],'evaluation image order differs from prior fake quant'
 assert record['weights_sha256']==prior['weights_sha256']
 ev=DataLoader(Subset(ds,indices),batch_size=1,shuffle=False,num_workers=0,collate_fn=ds.collate_fn)
 record.update(samples=len(indices),evaluation_images=names,settings={'imgsz':640,'batch_size':1,'conf_thres':0.001,'iou_thres':0.6,'max_det':300,'rect':False,'pad':0.0,'threads':1})
 save()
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
  assert count[0]==57,count
  return selected
 record['variants']={}
 for name,start_index in [('last16',41),('last32',25),('all57',0)]:
  model=copy.deepcopy(m);selected=replace(model,start_index)
  sub=out/name;sub.mkdir()
  record['current']=name;save()
  start=time.monotonic()
  metrics,maps,timing=val.run(data,batch_size=1,imgsz=640,conf_thres=.001,iou_thres=.6,max_det=300,workers=0,half=False,model=model,dataloader=ev,save_dir=sub,plots=False,verbose=False)
  record['variants'][name]={'replaced_count':len(selected),'elapsed_seconds':time.monotonic()-start,'precision':float(metrics[0]),'recall':float(metrics[1]),'map50':float(metrics[2]),'map50_95':float(metrics[3]),'per_class_ap50_95':[float(x) for x in maps],'reported_preprocess_inference_nms_ms':[float(x) for x in timing]}
  save()
 record.update(state='completed');record.pop('current',None)
except Exception as e:
 record.update(state='failed',error=repr(e),traceback=traceback.format_exc())
 save()
 raise
save()
print(json.dumps(record['variants'],indent=2))
