import sys,json,copy,shutil,traceback
from pathlib import Path
import torch
sys.path.insert(0,'/work/upstream/yolov5')
from utils.dataloaders import create_dataloader
from utils.general import non_max_suppression
from pytorch_nndct.apis import torch_quantizer
root=Path('/work/yolo/coco128_fakequant_eval_20261210');out=Path('/work/yolo/coco128_fakequant_concat16_debug_20261210');out.mkdir(exist_ok=False)
r={'status':'running','scope':'one input with manually widened decoded-output concat quantization to 16 bits; diagnostic only, not DPU'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
save()
try:
 torch.set_num_threads(1);m=torch.load('/work/models/yolov5n.pt',map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 _,ds=create_dataloader('/work/datasets/coco128/images/train2017',640,1,int(m.stride.max()),pad=0.0,rect=False,workers=0)
 im,_,path,_=ds[1];x=im.unsqueeze(0).float()/255.0;r['image']=Path(path).name
 with torch.no_grad():a=m(x)[0].detach()
 qdir=out/'quant';qdir.mkdir()
 for name in ['quant_info.json','bias_corr.pth']:
  p=root/'original_quant'/name
  if p.exists():shutil.copy2(p,qdir/name)
 cfg=json.loads((qdir/'quant_info.json').read_text()); keys=['DetectionModel::nndct_concat_'+str(i) for i in (175,196,217,221)]
 for k in keys:
  if k not in cfg['output']:raise RuntimeError('missing '+k)
  cfg['output'][k]=[[16,5]]
 (qdir/'quant_info.json').write_text(json.dumps(cfg,indent=2)+'\n');r['manual_widened_concat']=keys
 q=torch_quantizer('test',copy.deepcopy(m),(x,),output_dir=str(qdir),device=torch.device('cpu'))
 with torch.no_grad():
  res=q.quant_model(x);b=(res[0] if isinstance(res,(tuple,list)) else res).detach()
 if a.shape!=b.shape:raise RuntimeError('shape mismatch '+str((a.shape,b.shape)))
 def stats(t):
  finite=torch.isfinite(t);v=t[finite];obj=t[...,4]
  return {'finite_fraction':float(finite.float().mean()),'min':float(v.min()),'max':float(v.max()),'objectness_min':float(obj.min()),'objectness_max':float(obj.max()),'objectness_gt_001':int((obj>.001).sum()),'nms_count_001':len(non_max_suppression(t.clone(),conf_thres=.001,iou_thres=.6,max_det=300)[0])}
 diff=(a-b).abs();r.update(status='completed',shape=list(a.shape),fp32=stats(a),fake_quant=stats(b),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()))
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
