from pathlib import Path
import json,datetime,time,hashlib,traceback
import numpy as np
import torch
from torch import nn
base=Path('/home/user/ai-toolchain-benchmark-20261208')
p=base/'engines/allo-rf-eval-20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'PyTorch equivalence check on Conv1d-to-Conv2d and mean-to-AvgPool rewrite for same SmallRFResNet, before Allo','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'limits':['CPU FP32 arithmetic, not Allo conversion or HLS','220 same-corpus held-out samples only','equivalent floating-point outputs are not bit-identical quantized FINN/RTL hardware']}
def save():(p/'rewrite_equivalence.json').write_text(json.dumps(d,indent=2)+'\n')
class Residual1(nn.Module):
 def __init__(self):
  super().__init__();self.conv1=nn.Conv1d(8,8,3,padding=1);self.conv2=nn.Conv1d(8,8,3,padding=1)
 def forward(self,x):return torch.relu(self.conv2(torch.relu(self.conv1(x)))+x)
class Net1(nn.Module):
 def __init__(self):
  super().__init__();self.head=nn.Conv1d(2,8,3,padding=1);self.res1=Residual1();self.res2=Residual1();self.fc=nn.Linear(8,11)
 def forward(self,x):
  x=torch.relu(self.head(x));x=self.res1(x);x=self.res2(x);return self.fc(x.mean(dim=2))
class Residual2(nn.Module):
 def __init__(self):
  super().__init__();self.conv1=nn.Conv2d(8,8,(1,3),padding=(0,1));self.conv2=nn.Conv2d(8,8,(1,3),padding=(0,1));self.relu=nn.ReLU()
 def forward(self,x):return self.relu(self.conv2(self.relu(self.conv1(x)))+x)
class Net2(nn.Module):
 def __init__(self):
  super().__init__();self.head=nn.Conv2d(2,8,(1,3),padding=(0,1));self.res1=Residual2();self.res2=Residual2();self.pool=nn.AvgPool2d((1,128));self.fc=nn.Linear(8,11);self.relu=nn.ReLU()
 def forward(self,x):
  x=self.relu(self.head(x));x=self.res1(x);x=self.res2(x);x=self.pool(x);x=x.reshape(1,8);return self.fc(x)
t=time.monotonic();save()
try:
 torch.set_num_threads(1);w=base/'rf/small_rf_resnet.pt';state=torch.load(w,map_location='cpu',weights_only=True)
 a=Net1().eval();a.load_state_dict(state);b=Net2().eval()
 state2={k:(v.unsqueeze(2) if v.ndim==3 else v) for k,v in state.items()}
 b.load_state_dict(state2,strict=True)
 data=np.load(base/'rf/heldout220.npz');x=np.asarray(data['x'],dtype=np.float32);labels=np.asarray(data['y']);assert x.shape==(220,2,128)
 with torch.no_grad():
  y=np.concatenate([a(torch.from_numpy(x[j:j+1])).numpy() for j in range(len(x))])
  z=np.concatenate([b(torch.from_numpy(x[j:j+1,:,None,:])).numpy() for j in range(len(x))])
 diff=np.abs(y-z);d.update(state='completed',samples=len(x),outputs=int(y.size),exact_matches=int(np.count_nonzero(diff==0)),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()),top1_agreement=int(np.sum(y.argmax(1)==z.argmax(1))),original_correct=int(np.sum(y.argmax(1)==labels)),rewrite_correct=int(np.sum(z.argmax(1)==labels)),input_sha256=hashlib.sha256(x.tobytes()).hexdigest(),weights_sha256=hashlib.sha256(w.read_bytes()).hexdigest(),torch_version=torch.__version__)
 assert np.allclose(y,z,rtol=1e-5,atol=1e-5)
 torch.save(b.state_dict(),p/'rf_conv2d_equivalent.pt')
 np.savez_compressed(p/'rewrite_equivalence_outputs.npz',original=y,rewrite=z)
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save();print(json.dumps(d,indent=2))
