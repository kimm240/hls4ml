import json,time,traceback
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.infer_shapes import InferShapes
start=time.monotonic()
d={'status':'started','scope':'three EuroSAT held-out examples; exported QONNX versus Brevitas fake quant outputs'}
try:
    m=ModelWrapper('finn_realdata/model_qonnx.onnx').transform(InferShapes())
    inputs=np.load('test_subset.npz')
    expected=np.load('finn_realdata/fakequant_outputs.npz')
    if not np.array_equal(inputs['row_ids'],expected['row_ids']):raise ValueError('row order mismatch')
    errors=[]
    for i in [0,79,159]:
        actual=execute_onnx(m,{m.graph.input[0].name:inputs['x'][i:i+1]})[m.graph.output[0].name].reshape(-1)
        ref=expected['logits'][i]
        errors.append({'subset_index':i,'max_abs_error':float(np.max(np.abs(actual-ref))),'top1_equal':bool(actual.argmax()==ref.argmax()),'ref_top1':int(ref.argmax()),'qonnx_top1':int(actual.argmax())})
    d.update(status='checked',samples=errors,max_abs_error=max(e['max_abs_error'] for e in errors),all_top1_equal=all(e['top1_equal'] for e in errors))
except Exception as e:
    d.update(status='failed',error=str(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-start
open('finn_realdata/export_check.json','w').write(json.dumps(d,indent=2))
print(json.dumps(d,indent=2),flush=True)
