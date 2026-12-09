"""Brevitas 8-bit prototype with the same EuroSAT checkpoint and fixtures."""
import json,struct,time,traceback
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torchvision.models import resnet18
import brevitas.nn as qnn
from brevitas.export import export_qonnx
from brevitas.graph.calibrate import calibration_mode
root=Path(__file__).resolve().parent
out=root/'finn_perchannel'
out.mkdir(exist_ok=True)
start=time.monotonic()
result={'status':'started','calibration':'100 disjoint validation examples','evaluation':'200 test examples','quantization':'Brevitas 8-bit Conv/Linear weights and ReLU/input activations; per-output-channel weight PTQ','execution':'CPU fake quantization; not a FINN hardware run'}
try:
    torch.set_num_threads(2)
    with open(root/'model.safetensors','rb') as f:
        n=struct.unpack('<Q',f.read(8))[0]; meta=json.loads(f.read(n)); raw=f.read()
    types={'F32':torch.float32,'I64':torch.int64}
    weights={}
    for k,v in meta.items():
        if k=='__metadata__': continue
        lo,hi=v['data_offsets']; weights[k]=torch.frombuffer(bytearray(raw[lo:hi]),dtype=types[v['dtype']]).reshape(v['shape'])
    m=resnet18(num_classes=10).eval()
    m.load_state_dict(weights,strict=True)
    def rewrite(parent):
        for name,child in list(parent.named_children()):
            if isinstance(child,nn.Conv2d):
                q=qnn.QuantConv2d(child.in_channels,child.out_channels,child.kernel_size,stride=child.stride,padding=child.padding,dilation=child.dilation,groups=child.groups,bias=child.bias is not None,weight_bit_width=8,weight_scaling_per_output_channel=True)
                with torch.no_grad():
                    q.weight.copy_(child.weight)
                    if child.bias is not None: q.bias.copy_(child.bias)
                setattr(parent,name,q)
            elif isinstance(child,nn.Linear):
                q=qnn.QuantLinear(child.in_features,child.out_features,bias=child.bias is not None,weight_bit_width=8,weight_scaling_per_output_channel=True)
                with torch.no_grad():
                    q.weight.copy_(child.weight)
                    if child.bias is not None: q.bias.copy_(child.bias)
                setattr(parent,name,q)
            elif isinstance(child,nn.ReLU): setattr(parent,name,qnn.QuantReLU(bit_width=8))
            else: rewrite(child)
    rewrite(m)
    class InputQuant(nn.Module):
        def __init__(self,net): super().__init__();self.i=qnn.QuantIdentity(bit_width=8);self.net=net
        def forward(self,x): return self.net(self.i(x))
    m=InputQuant(m).eval()
    val=np.load(root/'validation_subset.npz');test=np.load(root/'test_subset.npz'); ref=np.load(root/'test_cpu_outputs.npz')
    with torch.no_grad(),calibration_mode(m):
        for row in val['x']: m(torch.from_numpy(row[None].copy()))
    logits=[]
    with torch.no_grad():
        for row in test['x']: logits.append(m(torch.from_numpy(row[None].copy())).numpy()[0])
    logits=np.stack(logits);y=test['labels'];fp=ref['logits']
    np.savez_compressed(out/'fakequant_outputs.npz',logits=logits,labels=y,row_ids=test['row_ids'])
    result.update(fp32_correct=int((fp.argmax(1)==y).sum()),fakequant_correct=int((logits.argmax(1)==y).sum()),total=len(y),top1_agreement=float(np.mean(logits.argmax(1)==fp.argmax(1))),max_abs_logit_error=float(np.max(np.abs(logits-fp))),mean_abs_logit_error=float(np.mean(np.abs(logits-fp))))
    x=torch.from_numpy(val['x'][:1].copy())
    export_qonnx(m,x,export_path=str(out/'model_qonnx.onnx'))
    result['status']='exported_qonnx'
except Exception as e:
    result.update(status='failed',error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc());print(result['traceback'],flush=True)
result['elapsed_seconds']=time.monotonic()-start
(out/'attempt.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2),flush=True)
