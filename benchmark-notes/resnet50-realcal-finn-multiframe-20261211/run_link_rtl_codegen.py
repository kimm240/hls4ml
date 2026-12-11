from pathlib import Path
import os,time,json,traceback,datetime,hashlib
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.transformation.fpgadataflow.prepare_ip import _codegen_single_node
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_link_rtl_codegen_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Generate RTL templates for inserted FINN data-width converters and default-depth FIFOs in ResNet50 partition','target':'xczu7ev-ffvc1156-2-e','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'nodes':[],'limits':['per-node generated RTL only, no elaboration, stitched design, cycle simulation or synthesis','all FIFOs have placeholder depth 2, no deadlock or throughput validation','no CPU interface, AXI infrastructure, timing or resource fit validation']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 src=root/'realcal_fifo_insertion_20261211/with_fifos.onnx';d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest();m=ModelWrapper(str(src))
 nodes=[n for n in m.graph.node if n.op_type.startswith(('StreamingFIFO','StreamingDataWidthConverter'))];d['expected_nodes']=len(nodes);assert len(nodes)==305
 for i,n in enumerate(nodes):
  d.update(state='running',current_index=i,current_node=n.name);save();t=time.monotonic()
  try:
   _codegen_single_node(n,m,d['target'],10);inst=getCustomOp(n);directory=Path(inst.get_nodeattr('code_gen_dir_ipgen'))
   files=[str(f.relative_to(directory)) for f in directory.rglob('*') if f.is_file() and f.suffix in ('.v','.sv')]
   if not files:raise FileNotFoundError('No generated RTL files in '+str(directory))
   d['nodes'].append({'index':i,'name':n.name,'op_type':n.op_type,'status':'completed','seconds':time.monotonic()-t,'rtl_files':len(files)})
  except Exception as e:
   d['nodes'].append({'index':i,'name':n.name,'op_type':n.op_type,'status':'failed','seconds':time.monotonic()-t,'error':repr(e),'traceback':traceback.format_exc()});d['state']='failed';break
  if (i+1)%25==0:m.save(str(p/'checkpoint.onnx'));save()
 else:d['state']='completed'
 m.save(str(p/'result_model.onnx'))
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
