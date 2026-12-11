from pathlib import Path
import hashlib,json,os,time,traceback
p=Path(__file__).resolve().parent
record=p/'channels_last_qonnx_result.json'
d={'state':'running','scope':'one real image; channels-last QONNX graph vs saved ONNX Runtime raw-head outputs; CPU execution only'}
def save():
 t=record.with_suffix('.tmp');t.write_text(json.dumps(d,indent=2)+chr(10));os.replace(t,record)
save()
try:
 allowed=sorted(os.sched_getaffinity(0));os.sched_setaffinity(0,{allowed[-1]});d['pinned_cpu']=allowed[-1]
 import numpy as np
 from qonnx.core.modelwrapper import ModelWrapper
 from qonnx.core.onnx_exec import execute_onnx
 model=ModelWrapper(str(p/'raw_heads_channels_last.onnx'))
 ref=np.load(p/'ort_reference_one.npz')
 name=model.graph.input[0].name
 assert list(model.get_tensor_shape(name))==list(ref['input'].shape),(name,model.get_tensor_shape(name),ref['input'].shape)
 output_names=[x.name for x in model.graph.output]
 expected=['Conv_46_out0','Conv_53_out0','Conv_59_out0']
 assert output_names==expected,output_names
 t=time.monotonic();got=execute_onnx(model,{name:ref['input']});d['execution_wall_seconds']=time.monotonic()-t
 heads=[]
 for i,name in enumerate(expected):
  a=ref['head'+str(i)];b=got[name]
  assert a.shape==b.shape and np.isfinite(a).all() and np.isfinite(b).all(),(name,a.shape,b.shape)
  diff=np.abs(a-b)
  heads.append({'name':name,'shape':list(a.shape),'values':int(a.size),'max_abs':float(diff.max()),'mean_abs':float(diff.mean()),
                'allclose_1e-4':bool(np.allclose(a,b,rtol=1e-4,atol=1e-4))})
 d.update(state='completed' if all(x['allclose_1e-4'] for x in heads) else 'mismatch',heads=heads,
          graph_sha256=hashlib.sha256((p/'raw_heads_channels_last.onnx').read_bytes()).hexdigest())
except Exception as e:
 d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
 save()
 raise
save()
print(json.dumps(d,indent=2))
if d['state']!='completed':raise SystemExit(1)
