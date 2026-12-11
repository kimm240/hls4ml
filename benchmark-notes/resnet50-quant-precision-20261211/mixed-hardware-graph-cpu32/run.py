
from pathlib import Path
import datetime,hashlib,json,os,sys,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
r=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
f=r/'finn';p=f/'mixedpc_32_hardware_cpu_validation_20261211'
bits=int(sys.argv[1]);source=f/('quant%dmixedpc_auto_spatial_conversion_20261211'%bits)
d={'state':'running','started_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'32-input generic FINN hardware graph vs prehardware QONNX and Brevitas on CPU','bits_internal':bits,'cases':[],'limits':['CPU graph execution only, no RTL or device','not labeled classification accuracy','one CPU transpose remains','shared host per-sample CPU wall time not device latency']}
def save():
 q=p/('w%d_result.tmp'%bits);q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/('w%d_result.json'%bits))
t=time.monotonic();save()
try:
 x=np.load(r/'vitis_ai_realcal32_20261211/inputs.npz')['x'][:32]
 meta=json.loads((r/'vitis_ai_realcal32_20261211/inputs.json').read_text())['cases'][:32]
 ref=np.load(f/('quant%dmixedpc_coco32cal_20261211'%bits)/'outputs.npz')['brevitas']
 assert len(x)==len(meta)==len(ref)==32
 pre=ModelWrapper(str(source/'global_pool_rewrite.onnx'))
 hw=ModelWrapper(str(source/'hardware_converted.onnx'))
 for i in range(32):
  while True:
   inf={line.split(':')[0]:int(line.split()[1]) for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith(('MemAvailable:','SwapFree:'))}
   if inf['MemAvailable']>=11534336 and inf['SwapFree']>=10485760:break
   d['state']='waiting_resources';save();time.sleep(20)
  d['state']='running';d['current_index']=i;save()
  t0=time.monotonic()
  a=np.asarray(execute_onnx(pre,{pre.graph.input[0].name:x[i:i+1]})[pre.graph.output[0].name]).reshape(-1)
  b=np.asarray(execute_onnx(hw,{hw.graph.input[0].name:x[i:i+1]})[hw.graph.output[0].name]).reshape(-1)
  c=ref[i].reshape(-1)
  assert a.size==b.size==c.size==1000 and np.isfinite(a).all() and np.isfinite(b).all()
  d['cases'].append({'name':meta[i]['name'],'input_sha256':meta[i]['input_sha256'],'pre_top1':int(a.argmax()),'hw_top1':int(b.argmax()),'brevitas_top1':int(c.argmax()),'hw_matches_pre_all_scores_exact':bool(np.array_equal(a,b)),'hw_matches_pre_top1':bool(a.argmax()==b.argmax()),'hw_matches_brevitas_top1':bool(b.argmax()==c.argmax()),'max_abs_hw_vs_pre':float(np.max(np.abs(b-a))),'max_abs_hw_vs_brevitas':float(np.max(np.abs(b-c))),'elapsed_seconds':time.monotonic()-t0});save()
 d['summary']={'count':len(d['cases']),'exact_full_scores':sum(z['hw_matches_pre_all_scores_exact'] for z in d['cases']),'matching_top1_pre':sum(z['hw_matches_pre_top1'] for z in d['cases']),'matching_top1_brevitas':sum(z['hw_matches_brevitas_top1'] for z in d['cases']),'max_abs_hw_vs_pre':max(z['max_abs_hw_vs_pre'] for z in d['cases']),'max_abs_hw_vs_brevitas':max(z['max_abs_hw_vs_brevitas'] for z in d['cases'])}
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
