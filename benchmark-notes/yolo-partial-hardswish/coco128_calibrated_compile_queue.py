import sys,os,copy,json,time,subprocess,traceback
from pathlib import Path
import torch
sys.path.insert(0,'/work/upstream/yolov5')
from pytorch_nndct.apis import torch_quantizer
import xir,collections
root=Path('/work/yolo/coco128_fakequant_eval_20261210')
out=Path('/work/yolo/coco128_calibrated_compile_20261210');out.mkdir(exist_ok=False)
r={'status':'waiting_for_fakequant','scope':'Vitis AI compiled YOLO variants calibrated on 32 COCO128 train images; compiler partition counts only, no DPU runtime','variants':{}}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
class Approx(torch.nn.Module):
 def forward(self,x):return x*torch.nn.functional.hardsigmoid(x)
def replace(m,start):
 n=[0]
 def visit(node):
  for name,child in list(node.named_children()):
   if isinstance(child,torch.nn.SiLU):
    i=n[0];n[0]+=1
    if i>=start:setattr(node,name,Approx())
   else:visit(child)
 visit(m)
 if n[0]!=57:raise RuntimeError('unexpected SiLU count')
def original_alive():
 try:return b'yolo_coco128_fakequant_eval.py' in Path('/proc/306516/cmdline').read_bytes()
 except FileNotFoundError:return False
save()
try:
 while original_alive():time.sleep(15)
 evidence=json.loads((root/'result.json').read_text())
 if evidence.get('status')!='completed':r.update(status='not_started',reason='fake-quant evaluation did not complete',prior_status=evidence.get('status'));save();raise SystemExit(0)
 torch.set_num_threads(1);m=torch.load('/work/models/yolov5n.pt',map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 sample=torch.zeros((1,3,640,640))
 for name,start in [('original',57),('last16',41),('last32',25),('all57',0)]:
  r.update(status='running',current=name,stage='export');save();model=copy.deepcopy(m);replace(model,start);qdir=root/(name+'_quant')
  quant=torch_quantizer('test',model,(sample,),output_dir=str(qdir),device=torch.device('cpu'))
  with torch.no_grad():quant.quant_model(sample)
  dest=out/name;dest.mkdir();quant.export_xmodel(output_dir=str(dest),deploy_check=False)
  xmodel=dest/'DetectionModel_int.xmodel'
  if not xmodel.exists():raise RuntimeError('missing exported xmodel '+name)
  r.update(stage='compile');save();compile_dir=dest/'compiled';compile_dir.mkdir();starttime=time.monotonic()
  cmd=['vai_c_xir','-x',str(xmodel),'-a','/opt/vitis_ai/compiler/arch/DPUCZDX8G/ZCU104/arch.json','-o',str(compile_dir),'-n','yolo_'+name]
  with (dest/'compile.log').open('w') as log:p=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
  if p.returncode:raise RuntimeError('compiler failed for '+name+': '+str(p.returncode))
  graph=xir.Graph.deserialize(str(compile_dir/('yolo_'+name+'.xmodel')))
  sub=[]
  for sg in graph.get_root_subgraph().toposort_child_subgraph():
   dev=sg.get_attr('device') if sg.has_attr('device') else 'unknown';types=collections.Counter(x.get_type() for x in sg.get_ops());sub.append({'device':dev,'op_types':dict(types)})
  counts=collections.Counter(x['device'] for x in sub)
  ops={dev:dict(sum((collections.Counter(x['op_types']) for x in sub if x['device']==dev),collections.Counter())) for dev in counts}
  r['variants'][name]={'compile_seconds':time.monotonic()-starttime,'devices':dict(counts),'ops_by_device':ops};save()
 r.update(status='completed');r.pop('current',None);r.pop('stage',None)
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
