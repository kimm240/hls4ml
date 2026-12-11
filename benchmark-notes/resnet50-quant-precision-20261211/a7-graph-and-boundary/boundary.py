
from pathlib import Path
import datetime,hashlib,json,time,traceback,textwrap
import numpy as np
import torch
from torch import nn
from torchvision.models import resnet50
import brevitas.nn as qnn
from brevitas.quant import Int8WeightPerChannelFloat
from brevitas.graph.calibrate import calibration_mode
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
root=Path('/home/user/ai-toolchain-benchmark-20261208');r=root/'resnet50_comparison';p=r/'finn/quant4_first_relu_boundary_20261212'
d={'state':'running','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'diagnose one first-ReLU discrepancy on one image at individual quantization boundaries','limits':['one sample and first activation only','numerical boundary proximity is not proof of all downstream discrepancy causes','CPU implementations, not hardware','original model is reconstructed and recalibrated']}
t=time.monotonic()
def save(): (p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
save()
try:
 torch.set_num_threads(1)
 x=np.load(r/'vitis_ai_realcal32_20261211/inputs.npz')['x']
 baseline=np.load(r/'finn/quant4mixedpc_coco32cal_20261211/outputs.npz')['brevitas'][11]
 weights=torch.load(str(root.parent/'.cache/torch/hub/checkpoints/resnet50-11ad3fa6.pth'),map_location='cpu',weights_only=True)
 source=(r/'finn/quant4mixedpc_coco32cal_20261211/run.py').read_text()
 begin=source.index(' model=resnet50(weights=None).eval();model.load_state_dict(weights)')
 end=source.index(" d['state']='calibrating'",begin)
 exec(textwrap.dedent(source[begin:end]),globals())
 with torch.no_grad():
  with calibration_mode(model):
   for i in range(32,64):model(torch.from_numpy(x[i:i+1]))
 captured={}
 def hook(module,args,out):
  if 'post' not in captured:
   captured['pre']=args[0].detach().cpu().numpy().copy()
   captured['post']=(out.value if hasattr(out,'value') and not torch.is_tensor(out) else out).detach().cpu().numpy().copy()
 h=model.net.relu.register_forward_hook(hook)
 with torch.no_grad(): output=model(torch.from_numpy(x[11:12])).detach().cpu().numpy().reshape(-1)
 h.remove()
 d['reconstruction_max_abs_vs_archived']=float(np.max(np.abs(output-baseline)))
 assert np.allclose(output,baseline,atol=1e-6,rtol=1e-6)
 m=ModelWrapper(str(r/'finn/quant4mixedpc_coco32cal_20261211/resnet50_qonnx.onnx'))
 node=next(n for n in m.graph.node if n.name=='node__symbolic_2')
 prev=next(n for n in m.graph.node if node.input[0] in n.output)
 ctx=execute_onnx(m,{m.graph.input[0].name:x[11:12]},return_full_exec_context=True,end_node=node)
 qpost=np.asarray(ctx[node.output[0]]);qpre=np.asarray(ctx[node.input[0]])
 tpre=np.maximum(captured['pre'],0);tpost=captured['post']
 assert qpost.shape==qpre.shape==tpre.shape==tpost.shape
 scale=np.asarray(m.get_initializer(node.input[1])).reshape(-1);assert scale.size==1
 sf=float(scale[0]);delta=np.abs(tpost-qpost);inds=np.argwhere(delta>1e-5)
 d['input_sha256']=hashlib.sha256(x[11:12].tobytes()).hexdigest()
 d['node']={'onnx_quant':node.name,'onnx_relu':prev.name,'scale':sf,'tensor_shape':list(qpost.shape),'elements':int(qpost.size),'num_quant_output_different_gt_1e-5':int(len(inds)),'max_quant_output_abs_difference':float(delta.max()),'max_pre_activation_abs_difference':float(np.max(np.abs(tpre-qpre)))}
 d['examples']=[]
 for coord in inds[:12]:
  c=tuple(int(v) for v in coord)
  a=float(tpre[c]);b=float(qpre[c])
  d['examples'].append({'index':list(c),'torch_pre_relu_quant':a,'onnx_pre_quant':b,'torch_pre_div_scale':a/sf,'onnx_pre_div_scale':b/sf,'torch_quant_output':float(tpost[c]),'onnx_quant_output':float(qpost[c])})
 d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
