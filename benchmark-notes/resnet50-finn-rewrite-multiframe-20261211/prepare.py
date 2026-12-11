from pathlib import Path
import json,hashlib,numpy as np
from PIL import Image
root=Path('/home/user/ai-toolchain-benchmark-20261208')
out=root/'resnet50_comparison/finn/fork_rewrite_multiframe_20261211';out.mkdir(exist_ok=True)
mean=np.array([.485,.456,.406],dtype=np.float32)[None,:,None,None]
std=np.array([.229,.224,.225],dtype=np.float32)[None,:,None,None]
xs=[];names=[];sources=[]
for name in ['bus.jpg','zidane.jpg']:
 f=root/'upstream/yolov5/data/images'/name
 img=Image.open(f).convert('RGB').resize((224,224),Image.Resampling.BILINEAR)
 a=np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0
 xs.append((a-mean)/std);names.append(name);sources.append(hashlib.sha256(f.read_bytes()).hexdigest())
d=np.load(root/'models/smallcloudnet_beavercube/cloudsen_real_batch_32.npz')
a=d['input'][2].transpose(1,2,0)
a=np.clip(np.rint(a*255),0,255).astype(np.uint8)
img=Image.fromarray(a).resize((224,224),Image.Resampling.BILINEAR)
a=np.asarray(img,dtype=np.float32).transpose(2,0,1)[None]/255.0
xs.append((a-mean)/std);names.append('cloudsen_patch_2_u8_resized');sources.append(hashlib.sha256(d['input'][2].tobytes()).hexdigest())
x=np.concatenate(xs).astype(np.float32)
np.savez_compressed(out/'inputs.npz',x=x)
(out/'inputs.json').write_text(json.dumps({'names':names,'source_sha256':sources,'input_sha256':[hashlib.sha256(v.tobytes()).hexdigest() for v in x],'preprocessing':'RGB resize directly to 224x224, ImageNet mean/std; satellite uses uint8 rounded 32x32 ROI; no accuracy claim','shape':list(x.shape)},indent=2)+'\n')
