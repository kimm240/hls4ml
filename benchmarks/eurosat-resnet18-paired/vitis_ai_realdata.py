"""Quantize exact EuroSAT ResNet18 checkpoint using separate real validation/test subsets."""
import os,struct,json,time,traceback
import numpy as np
import torch
from torchvision.models import resnet18
from pytorch_nndct.apis import torch_quantizer
root='/work/models/eurosat_resnet18'
out=root+'/vitis_ai_realdata'
os.makedirs(out,exist_ok=True)
start=time.monotonic()
result={'status':'started','model':'cm93/resnet18-eurosat','calibration':'100 class-balanced validation samples','evaluation':'200 class-balanced disjoint test samples','execution':'Vitis AI CPU fake quantization, not FPGA inference'}
try:
    torch.set_num_threads(2)
    with open(root+'/model.safetensors','rb') as f:
        n=struct.unpack('<Q',f.read(8))[0];meta=json.loads(f.read(n));raw=f.read()
    dtype={'F32':torch.float32,'I64':torch.int64}
    weights={}
    for k,v in meta.items():
        if k=='__metadata__': continue
        lo,hi=v['data_offsets']
        weights[k]=torch.frombuffer(bytearray(raw[lo:hi]),dtype=dtype[v['dtype']]).reshape(v['shape'])
    model=resnet18(num_classes=10).eval()
    model.load_state_dict(weights,strict=True)
    cal=np.load(root+'/validation_subset.npz')
    test=np.load(root+'/test_subset.npz')
    reference=np.load(root+'/test_cpu_outputs.npz')
    x=torch.from_numpy(cal['x'][:1].copy())
    quantizer=torch_quantizer('calib',model,(x,),output_dir=out,device=torch.device('cpu'))
    with torch.no_grad():
        for row in cal['x']: quantizer.quant_model(torch.from_numpy(row[None].copy()))
    quantizer.export_quant_config()
    quantizer=torch_quantizer('test',model,(x,),output_dir=out,device=torch.device('cpu'))
    logits=[]
    with torch.no_grad():
        for row in test['x']: logits.append(quantizer.quant_model(torch.from_numpy(row[None].copy())).numpy()[0])
    logits=np.stack(logits)
    y=test['labels']; fp=reference['logits']
    np.savez_compressed(out+'/fakequant_outputs.npz',logits=logits,labels=y,row_ids=test['row_ids'])
    result.update(fakequant_correct=int((logits.argmax(1)==y).sum()),fp32_correct=int((fp.argmax(1)==y).sum()),total=len(y),top1_agreement=float(np.mean(logits.argmax(1)==fp.argmax(1))),max_abs_logit_error=float(np.max(np.abs(logits-fp))),mean_abs_logit_error=float(np.mean(np.abs(logits-fp))))
    quantizer.export_xmodel(output_dir=out,deploy_check=False)
    result['status']='quantized_xmodel_exported'
except Exception as e:
    result.update(status='failed',error_type=type(e).__name__,error=str(e),traceback=traceback.format_exc())
    print(result['traceback'],flush=True)
result['elapsed_seconds']=time.monotonic()-start
open(out+'/attempt.json','w').write(json.dumps(result,indent=2))
print(json.dumps(result,indent=2),flush=True)
