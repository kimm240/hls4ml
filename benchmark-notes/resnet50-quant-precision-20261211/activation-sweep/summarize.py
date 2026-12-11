from pathlib import Path
import datetime, hashlib, json
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'quant_mixed_activation_sweep_20261211'
variants={'W6A8':'quant6mixedpc_coco32cal_20261211','W6A7':'quant6mixedpc_a7_coco32cal_20261211','W6A6':'quant6mixedpc_a6_coco32cal_20261211','W4A6':'quant4mixedpc_a6_coco32cal_20261211'}
out={'state':'running','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'same 32 unlabeled evaluation inputs, FP32 vs exploratory Brevitas CPU fake quantization','limits':['not ground truth task accuracy','selected on this same small sample','not HLS RTL FPGA results','each quantizer is separately calibrated on same other 32 images','internal weights per-channel with first/final W8'],'variants':{}}
data={};fp=None;meta=None
for name,subdir in variants.items():
 path=root/subdir/'outputs.npz';z=np.load(path)
 outputs=z['brevitas'];cur=z['fp32']
 if fp is None: fp=cur
 assert np.array_equal(fp,cur)
 d=json.loads((root/subdir/'result.json').read_text())
 assert d['state']=='completed' and len(d['evaluation'])==32
 if meta is None:meta=[(x['name'],x['input_sha256']) for x in d['evaluation']]
 assert meta==[(x['name'],x['input_sha256']) for x in d['evaluation']]
 data[name]=outputs
 out['variants'][name]={'predictions':np.argmax(outputs,axis=1).tolist(),'top1_equal_fp32':int(np.sum(np.argmax(outputs,axis=1)==np.argmax(fp,axis=1))),'output_file_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'wrapper_seconds':d['wall_seconds'],'qonnx_sha256':d['qonnx_sha256']}
ref=np.argmax(data['W6A8'],axis=1);fpred=np.argmax(fp,axis=1)
for name,outputs in data.items():
 pred=np.argmax(outputs,axis=1)
 out['variants'][name]['top1_equal_w6a8']=int(np.sum(pred==ref))
 out['variants'][name]['both_match_fp32_with_w6a8']=int(np.sum((pred==fpred)&(ref==fpred)))
out['cases']=[{'name':name,'input_sha256':sha,'fp32_top1':int(fpred[i])} for i,(name,sha) in enumerate(meta)]
out['state']='completed'
(p/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:{kk:vv for kk,vv in v.items() if kk!='predictions'} for k,v in out['variants'].items()},indent=2))
