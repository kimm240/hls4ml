import json,os,time,numpy as np,torch
from torch import nn
from pytorch_nndct.apis import torch_quantizer
class FirstConv(nn.Module):
 def __init__(self):
  super().__init__();self.head=nn.Conv2d(2,8,(1,3),padding=(0,1),bias=True)
 def forward(self,x):return torch.relu(self.head(x))
torch.set_num_threads(4)
m=FirstConv().eval();d=torch.load('/work/rf/small_rf_resnet.pt',map_location='cpu')
with torch.no_grad():m.head.weight.copy_(d['head.weight'].unsqueeze(2));m.head.bias.copy_(d['head.bias'])
cal=np.load('/work/rf/calibration_samples.npz')['x'];test=np.load('/work/rf/heldout220.npz')['x'];out='/work/rf/vitis_ai/firstconv';os.makedirs(out,exist_ok=True)
inp=torch.from_numpy(cal[:1,:,None,:]);t=time.monotonic();q= torch_quantizer('calib',m,(inp,),output_dir=out,device=torch.device('cpu'))
with torch.no_grad():
 for row in cal:q.quant_model(torch.from_numpy(row[None,:,None,:]))
q.export_quant_config();print('CALIB_SECONDS',time.monotonic()-t,flush=True)
q=torch_quantizer('test',m,(inp,),output_dir=out,device=torch.device('cpu'));errors=[];norm=[]
with torch.no_grad():
 for row in test:
  x=torch.from_numpy(row[None,:,None,:]);a=m(x).numpy();b=q.quant_model(x).numpy();errors.append(float(np.max(np.abs(a-b))));norm.append(float(np.mean(np.abs(a-b))))
q.export_xmodel(output_dir=out,deploy_check=False)
r={'scope':'Vitis AI CPU fake-quant only, not DPU execution','model':'same float first convolution, Vitis 8-bit quantization, not same as 4-bit QONNX','samples':len(errors),'max_abs_error':max(errors),'mean_abs_error':float(np.mean(norm)),'quant_and_export_seconds':time.monotonic()-t}
open(out+'/accuracy.json','w').write(json.dumps(r,indent=2));print(json.dumps(r),flush=True)
