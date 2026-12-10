import sys,copy,json,traceback,shutil
from pathlib import Path
import torch
sys.path.insert(0,'/work/upstream/yolov5')
from utils.dataloaders import create_dataloader
from pytorch_nndct.apis import torch_quantizer
root=Path('/work/yolo/coco128_raw_head_all57_20261210');out=Path('/work/yolo/coco128_raw_head_interface_96_20261210');out.mkdir(exist_ok=False)
r={'status':'running','scope':'96 disjoint evaluation images, CPU fake-quantized all57 model, hypothetical int8 boundary packing from XIR metadata; no DPU execution'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(model):
 count=[0]
 def visit(node):
  for name,child in list(node.named_children()):
   if isinstance(child,torch.nn.SiLU):setattr(node,name,Approx());count[0]+=1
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
   y=self.m[i](x[i]);bs,_,ny,nx=y.shape;z.append(y.view(bs,self.na,self.no,ny,nx).permute(0,1,3,4,2).contiguous())
  return tuple(z)
save()
try:
 torch.set_num_threads(1);m=torch.load('/work/models/yolov5n.pt',map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 replace(m);m.model[-1]=RawDetect(m.model[-1]);m.eval()
 _,ds=create_dataloader('/work/datasets/coco128/images/train2017',640,1,int(m.stride.max()),pad=0.0,rect=False,workers=0)
 indices=[i for i in range(len(ds)) if i%4!=0]
 expected=json.loads((root/'result.json').read_text())['evaluation_images']
 if len(indices)!=96 or [Path(ds.im_files[i]).name for i in indices]!=expected:raise RuntimeError('evaluation split mismatch')
 im,_,_,_=ds[indices[0]];sample=im.unsqueeze(0).float()/255.
 qdir=out/'quant';qdir.mkdir()
 for name in ['quant_info.json','bias_corr.pth']:
  p=root/'quant'/name
  if p.exists():shutil.copy2(p,qdir/name)
 q=torch_quantizer('test',copy.deepcopy(m),(sample,),output_dir=str(qdir),device=torch.device('cpu'))
 captured={};handles=[]
 for idx,module in enumerate([197,204,211]):
  def hook(_,__,output,i=idx):captured[i]=output.detach().clone()
  handles.append(getattr(q.quant_model,'module_'+str(module)).register_forward_hook(hook))
 heads=[{'head':i,'fix_point':fix,'values':0,'mismatches':0,'max_abs_error':0.0} for i,fix in enumerate([2,3,3])]
 for j,index in enumerate(indices):
  im,_,_,_=ds[index];x=im.unsqueeze(0).float()/255.;captured.clear()
  with torch.no_grad():raw=q.quant_model(x)
  if len(raw)!=3 or len(captured)!=3:raise RuntimeError('missing raw heads')
  for i,fix in enumerate([2,3,3]):
   y=captured[i];bs,ch,h,w=y.shape
   if bs!=1 or ch!=255:raise RuntimeError('unexpected head shape')
   scaled=y*(2**fix);rounded=scaled.round()
   if float((scaled-rounded).abs().max())>1e-4 or float(rounded.min()) < -128 or float(rounded.max()) > 127:raise RuntimeError('head does not fit expected int8 scale')
   packed=rounded.to(torch.int8).permute(0,2,3,1).contiguous();rebuilt=(packed.float()/(2**fix)).reshape(bs,h,w,3,85).permute(0,3,1,2,4).contiguous()
   if rebuilt.shape!=raw[i].shape:raise RuntimeError('head shape mismatch')
   delta=(rebuilt-raw[i]).abs();heads[i]['values']+=delta.numel();heads[i]['mismatches']+=int(torch.count_nonzero(delta));heads[i]['max_abs_error']=max(heads[i]['max_abs_error'],float(delta.max()))
  r.update(processed=j+1,heads=heads);save()
 for h in handles:h.remove()
 r['status']='completed' if all(x['mismatches']==0 for x in heads) else 'mismatch'
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
