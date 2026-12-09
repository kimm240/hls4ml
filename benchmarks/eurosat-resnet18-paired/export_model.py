import struct,json,torch
from torchvision.models import resnet18
p='/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/model.safetensors'
with open(p,'rb') as f:
 n=struct.unpack('<Q',f.read(8))[0];meta=json.loads(f.read(n));raw=f.read()
dt={'F32':torch.float32,'I64':torch.int64};s={}
for k,v in meta.items():
 if k=='__metadata__':continue
 b,e=v['data_offsets'];s[k]=torch.frombuffer(bytearray(raw[b:e]),dtype=dt[v['dtype']]).reshape(v['shape'])
m=resnet18(num_classes=10).eval();print(m.load_state_dict(s,strict=False));print('tensors',len(s));print('shape',m(torch.zeros(1,3,224,224)).shape)

import numpy as np,hashlib
torch.set_num_threads(4)
x=torch.from_numpy(np.random.default_rng(101).random((1,3,224,224),dtype=np.float32))
with torch.no_grad(): y=m(x).numpy()
np.savez("models/eurosat_resnet18/reference.npz",x=x.numpy(),logits=y)
torch.onnx.export(m,x,"models/eurosat_resnet18/model.onnx",input_names=["input"],output_names=["logits"],opset_version=13,dynamo=False)
print("exported")
