import sys,os,json,time,subprocess,collections,traceback
from pathlib import Path
import torch,xir
sys.path.insert(0,'/work/upstream/yolov5')
from pytorch_nndct.apis import torch_quantizer
variant=os.environ['YOLO_APPROX_VARIANT']; starts={'last16':41,'last32':25,'all57':0}; assert variant in starts
root=Path('/work/yolo/coco128_raw_head_'+variant+'_20261210')
out=Path('/work/yolo/coco128_raw_head_compiled_'+variant+'_20261210');out.mkdir(exist_ok=False)
r={'status':'running','scope':'approximate YOLOv5n raw-head quantized graph, CPU decode; DPU compiler partitions only, not DPU runtime or end-to-end timing'}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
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
save()
try:
 prior=json.loads((root/'result.json').read_text())
 if prior['status']!='completed':raise RuntimeError('raw-head fake quant has not completed')
 torch.set_num_threads(1);m=torch.load('/work/models/yolov5n.pt',map_location='cpu')['model'].float().eval()
 for op in m.modules():
  if isinstance(op,torch.nn.Upsample) and not hasattr(op,'recompute_scale_factor'):op.recompute_scale_factor=None
 r['variant']=variant;replace_activations(m,starts[variant])
 m.model[-1]=RawDetect(m.model[-1]);m.eval();x=torch.zeros((1,3,640,640));q=torch_quantizer('test',m,(x,),output_dir=str(root/'quant'),device=torch.device('cpu'))
 with torch.no_grad():raw=q.quant_model(x)
 r['raw_shapes']=[list(x.shape) for x in raw];q.export_xmodel(output_dir=str(out),deploy_check=False);r['status']='compiling';save()
 model=out/'DetectionModel_int.xmodel'
 if not model.exists():raise RuntimeError('exported xmodel missing')
 dest=out/'compiled';dest.mkdir();t=time.monotonic()
 cmd=['vai_c_xir','-x',str(model),'-a','/opt/vitis_ai/compiler/arch/DPUCZDX8G/ZCU104/arch.json','-o',str(dest),'-n','yolo_raw_head']
 with (out/'compile.log').open('w') as log:p=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
 r.update(compile_exit=p.returncode,compile_seconds=time.monotonic()-t)
 if p.returncode:raise RuntimeError('compiler exit '+str(p.returncode))
 g=xir.Graph.deserialize(str(dest/'yolo_raw_head.xmodel'));parts=[]
 for sg in g.get_root_subgraph().toposort_child_subgraph():
  dev=sg.get_attr('device') if sg.has_attr('device') else 'unknown';ops=collections.Counter(x.get_type() for x in sg.get_ops());parts.append({'device':dev,'op_types':dict(ops)})
 counts=collections.Counter(p['device'] for p in parts)
 aggregates={dev:dict(sum((collections.Counter(p['op_types']) for p in parts if p['device']==dev),collections.Counter())) for dev in counts}
 r.update(status='completed',devices=dict(counts),ops_by_device=aggregates,subgraph_count=len(parts))
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
