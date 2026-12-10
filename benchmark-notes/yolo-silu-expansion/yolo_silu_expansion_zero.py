import sys,os,json,time,copy,hashlib,traceback
from pathlib import Path
import torch
from PIL import Image
import numpy as np
sys.path.insert(0,'/work/upstream/yolov5')
root=Path('/work/yolo/vitis_ai_silu_expansion_zero_20261210');root.mkdir(exist_ok=False)
result={'status':'running','scope':'YOLOv5n whole graph, SiLU expressed as x*sigmoid(x), same weights; CPU equivalence and quantizer/compiler experiment, not FPGA runtime'}
def save(): (root/'result.json').write_text(json.dumps(result,indent=2)+'\n')
class ExpandedSiLU(torch.nn.Module):
 def forward(self,x): return x*torch.sigmoid(x)
def replace(m):
 n=0
 for name,child in list(m.named_children()):
  if isinstance(child,torch.nn.SiLU):setattr(m,name,ExpandedSiLU());n+=1
  else:n+=replace(child)
 return n
save();t=time.monotonic()
try:
 torch.set_num_threads(1)
 path=Path('/work/models/yolov5n.pt');result['weights_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
 m=torch.load(str(path),map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 m2=copy.deepcopy(m);result['silu_modules_replaced']=replace(m2)
 if not result['silu_modules_replaced']:raise RuntimeError('no SiLU modules replaced')
 im=Image.open('/work/yolo/bus.jpg').convert('RGB').resize((640,640))
 img=torch.from_numpy(np.asarray(im).copy()).permute(2,0,1).float().unsqueeze(0)/255.0
 g=torch.Generator().manual_seed(240)
 examples=[('zero',torch.zeros(1,3,640,640)),('random',torch.rand((1,3,640,640),generator=g)),('bus_resize',img)]
 comparisons=[]
 with torch.no_grad():
  for name,x in examples:
   a=m(x)[0].detach();b=m2(x)[0].detach()
   if a.shape!=b.shape:raise RuntimeError('output shape mismatch')
   d=(a-b).abs(); comparisons.append({'input':name,'shape':list(a.shape),'max_abs':float(d.max()),'mean_abs':float(d.mean())})
 result['cpu_fp32_comparisons']=comparisons
 if max(x['max_abs'] for x in comparisons)>0.01:raise RuntimeError('FP32 equivalence tolerance exceeded')
 result.update(status='quantizing',fp32_elapsed_seconds=time.monotonic()-t);save()
 from pytorch_nndct.apis import torch_quantizer
 # One image is deliberately only a smoke calibration; no accuracy claim.
 x=torch.zeros(1,3,640,640);t=time.monotonic();q=torch_quantizer('calib',m2,(x,),output_dir=str(root),device=torch.device('cpu'))
 with torch.no_grad():q.quant_model(x)
 q.export_quant_config();result['calibration_seconds']=time.monotonic()-t;save()
 t=time.monotonic();q=torch_quantizer('test',m2,(x,),output_dir=str(root),device=torch.device('cpu'))
 with torch.no_grad():q.quant_model(x)
 q.export_xmodel(output_dir=str(root),deploy_check=False)
 result.update(status='xmodel_exported',export_seconds=time.monotonic()-t,calibration_scope='all-zero input; smoke calibration matching baseline');save()
except Exception as e:
 result.update(status='failed',error=repr(e),elapsed_seconds=time.monotonic()-t)
 (root/'traceback.txt').write_text(traceback.format_exc());save()
