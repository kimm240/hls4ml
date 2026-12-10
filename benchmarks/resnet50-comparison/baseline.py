import os,json,time,hashlib,numpy as np,torch,torchvision
from torchvision.models import resnet50,ResNet50_Weights
os.chdir('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison');torch.set_num_threads(4)
t=time.monotonic();model=resnet50(weights=ResNet50_Weights.IMAGENET1K_V2).eval();x=torch.from_numpy(np.random.default_rng(2026).random((1,3,224,224),dtype=np.float32))
with torch.no_grad(): y=model(x)
np.savez('input_and_reference.npz',x=x.numpy(),logits=y.numpy());torch.onnx.export(model,x,'resnet50_imagenet_v2.onnx',input_names=['input'],output_names=['logits'],opset_version=13,dynamo=False)
h=hashlib.sha256(open('resnet50_imagenet_v2.onnx','rb').read()).hexdigest();print(json.dumps({'onnx_sha256':h,'elapsed':time.monotonic()-t,'torch':torch.__version__,'vision':torchvision.__version__,'input_shape':list(x.shape),'note':'deterministic synthetic test, not accuracy validation'},indent=2),flush=True)
