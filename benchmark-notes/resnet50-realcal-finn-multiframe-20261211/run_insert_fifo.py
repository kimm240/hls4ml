from pathlib import Path
import os,time,json,traceback,datetime,hashlib,collections
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
from qonnx.transformation.general import GiveUniqueNodeNames
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.infer_datatypes import InferDataTypes
from finn.transformation.fpgadataflow.insert_fifo import InsertFIFO
from finn.transformation.fpgadataflow.specialize_layers import SpecializeLayers
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_fifo_insertion_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Insert default-depth FINN FIFOs into ResNet50 graph with width converters, check generic Python output','target':'xczu7ev-ffvc1156-2-e','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['default shallow FIFO depths, not sized or validated for deadlock/throughput','no stitched top-level, generated FIFO RTL simulation or timing closure','generic Python mapping does not simulate buffering, handshake or finite-width overflow','three images do not prove correctness','CPU input Transpose is outside partition']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t0=time.monotonic();save()
try:
 src=root/'realcal_dwc_insertion_20261211/with_dwcs.onnx';d['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
 m=ModelWrapper(str(src));t=time.monotonic()
 m=m.transform(InsertFIFO(create_shallow_fifos=True)).transform(SpecializeLayers(d['target'])).transform(GiveUniqueNodeNames()).transform(InferShapes()).transform(InferDataTypes())
 d['insert_seconds']=time.monotonic()-t;d['node_count']=len(m.graph.node)
 fs=[getCustomOp(n) for n in m.graph.node if n.op_type.startswith('StreamingFIFO')]
 d['fifo_count']=len(fs);d['depth_histogram']=dict(collections.Counter(str(f.get_nodeattr('depth')) for f in fs));m.save(str(p/'with_fifos.onnx'))
 for n in m.graph.node:
  if n.domain not in ('finn.custom_op.fpgadataflow.hls','finn.custom_op.fpgadataflow.rtl'):raise ValueError('unexpected domain '+n.domain)
  if not n.op_type.endswith(('_hls','_rtl')):raise ValueError('unexpected op '+n.op_type)
  n.op_type=n.op_type[:-4];n.domain='finn.custom_op.fpgadataflow';getCustomOp(n)
 m.save(str(p/'genericized.onnx'));base=ModelWrapper(str(root/'realcal_global_pool_reorder_20261211/candidate.onnx'))
 inp=root/'fork_rewrite_multiframe_20261211';meta=json.loads((inp/'inputs.json').read_text());x=np.load(inp/'inputs.npz')['x'];d['cases']=[]
 for i,name in enumerate(meta['names']):
  d.update(state='validating',current_case=name);save();ys=[];ts=[]
  for v,xx in [(base,x[i:i+1]),(m,x[i:i+1].transpose(0,2,3,1))]:
   t=time.monotonic();y=np.asarray(execute_onnx(v,{v.graph.input[0].name:xx})[v.graph.output[0].name]).copy();ts.append(time.monotonic()-t);ys.append(y)
  a,b=ys;assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all();delta=np.abs(a-b)
  d['cases'].append({'name':name,'input_sha256':meta['input_sha256'][i],'scores':int(a.size),'exact_matches':int(np.count_nonzero(delta==0)),'max_abs_difference':float(delta.max()),'top1_reference':int(a.argmax()),'top1_with_fifos':int(b.argmax()),'seconds':ts});save()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
