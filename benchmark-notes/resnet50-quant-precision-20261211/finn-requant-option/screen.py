from pathlib import Path
import datetime, hashlib, json, time, traceback
from qonnx.core.modelwrapper import ModelWrapper
from finn.transformation.fpgadataflow.convert_to_hw_layers import _check_uniform_thresholds
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'requant_uniformity_screen_20261211'
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Check FINN InferRequantLayer uniform-threshold eligibility in W4/W6 pre-hardware graphs','limits':['static shape and tolerance eligibility only, not numerical equivalence at boundaries','no hardware generation, synthesis, FPGA resource or latency result'],'variants':{}}
t=time.monotonic()
try:
 for label,sub in [('w4a8','quant4mixedpc_auto_spatial_conversion_20261211'),('w6a8','quant6mixedpc_auto_spatial_conversion_20261211')]:
  path=root/sub/'global_pool_rewrite.onnx';m=ModelWrapper(str(path));rows=[]
  for n in m.graph.node:
   if n.op_type!='MultiThreshold': continue
   a=m.get_initializer(n.input[1]);z={'name':n.name,'shape':list(a.shape) if a is not None else None}
   if a is not None:
    t1=time.monotonic();ok,steps,first=_check_uniform_thresholds(a)
    z.update(uniform=bool(ok),seconds=time.monotonic()-t1,channels=len(steps),steps_min=float(steps.min()),steps_max=float(steps.max()))
   rows.append(z)
  d['variants'][label]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'total':len(rows),'uniform':sum(x.get('uniform',False) for x in rows),'nodes':rows}
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
print({k:(v['uniform'],v['total']) for k,v in d['variants'].items()},d['state'],d.get('error'))
