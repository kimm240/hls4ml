from pathlib import Path
import os,time,json,traceback,hashlib,datetime,shutil,gc
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_mvau1_three_patches_rtlsim_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Three 4x4 patches of real ResNet50 intermediate feature maps through MVAU_hls_1 RTL XSim','cases':[],'limits':['one operator and selected patches only, not entire model or FPGA execution','direct weight stream, excludes weight streamer and AXI','one-image-calibrated FINN graph, not matched-calibration build','three input images do not establish model accuracy','shared host; 6 GiB per-process virtual memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def available():
 for l in Path('/proc/meminfo').read_text().splitlines():
  if l.startswith('MemAvailable:'):return int(l.split()[1])*1024
 return 0
t=time.monotonic();save()
try:
 while available()<12*1024**3 or shutil.disk_usage(p).free<20*1024**3:
  d['state']='waiting_resources';save();time.sleep(20)
 m=ModelWrapper(str(root/'realcal_full_hls_ipgen_serial_20261211/checkpoint.onnx'))
 generic=ModelWrapper(str(root/'realcal_optimized_generic_validation_20261211/genericized.onnx'))
 node=next(n for n in m.graph.node if n.name=='MVAU_hls_1')
 refnode=next(n for n in generic.graph.node if n.name==node.name)
 assert list(node.input)==list(refnode.input) and list(node.output)==list(refnode.output)
 i=getCustomOp(node);assert i.get_nodeattr('ip_path')
 i.set_nodeattr('numInputVectors',[1,4,4]);d['expected_cycles_per_patch']=int(i.get_exp_cycles())
 d['state']='preparing_rtlsim';save();ts=time.monotonic();i.prepare_rtlsim();d['prepare_seconds']=time.monotonic()-ts;i.set_nodeattr('exec_mode','rtlsim')
 source=root/'fork_rewrite_multiframe_20261211';meta=json.loads((source/'inputs.json').read_text());x=np.load(source/'inputs.npz')['x']
 positions=[(0,0),(13,21),(45,52)]
 assert len(meta['names'])>=3 and x.shape[0]>=3
 for k,(row,col) in enumerate(positions):
  d.update(state='reference',current=k);save();ts=time.monotonic()
  ctx=execute_onnx(generic,{generic.graph.input[0].name:x[k:k+1].transpose(0,2,3,1)},return_full_exec_context=True)
  refsec=time.monotonic()-ts
  inp=np.asarray(ctx[node.input[0]])[:,row:row+4,col:col+4,:].copy()
  expected=np.asarray(ctx[node.output[0]])[:,row:row+4,col:col+4,:].copy()
  assert inp.shape==expected.shape==(1,4,4,64)
  ctx[node.input[0]]=inp
  d.update(state='executing',current=k,current_name=meta['names'][k]);save();ts=time.monotonic();i.execute_node(ctx,m.graph);rt=time.monotonic()-ts
  got=np.asarray(ctx[node.output[0]]);assert got.shape==expected.shape and np.isfinite(got).all()
  diff=np.abs(got-expected);case={'name':meta['names'][k],'input_sha256':meta['input_sha256'][k],'patch_origin':[row,col],'patch_sha256':hashlib.sha256(inp.tobytes()).hexdigest(),'elements':int(got.size),'exact_matches':int(np.count_nonzero(diff==0)),'max_abs_error':float(diff.max()),'cycles_rtlsim':int(i.get_nodeattr('cycles_rtlsim')),'rtl_seconds':rt,'generic_graph_seconds':refsec}
  np.savez_compressed(p/('case_%d.npz'%k),input=inp,expected=expected,got=got)
  d['cases'].append(case);save();del ctx,inp,expected,got;gc.collect()
 d['state']='completed';d['summary']={'elements':sum(c['elements'] for c in d['cases']),'exact_matches':sum(c['exact_matches'] for c in d['cases'])}
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
