"""Paired accuracy comparison for the same recorded held-out EuroSAT examples."""
import json,math
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
meta=json.loads((root/'dataset_evaluation.json').read_text())
cfg=json.loads((root/'config.json').read_text())
r=np.load(root/'test_cpu_outputs.npz')
samples=np.load(root/'test_subset.npz')
if not np.array_equal(r['row_ids'],samples['row_ids']):raise ValueError('FP32 sample mismatch')
ref=r['logits']; labels=r['labels']; n=len(labels)
def wilson(k,n,z=1.959963984540054):
 p=k/n;den=1+z*z/n;center=(p+z*z/(2*n))/den;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return [float(center-half),float(center+half)]
rows=[]
for name,path in [('FP32 ONNX CPU','test_cpu_outputs.npz'),('Brevitas 8-bit fake quant','finn_realdata/fakequant_outputs.npz'),('Vitis AI fake quant','vitis_ai_realdata/fakequant_outputs.npz'),('Brevitas 8-bit per-channel fake quant','finn_perchannel/fakequant_outputs.npz')]:
 a=np.load(root/path)
 if not np.array_equal(a['row_ids'],r['row_ids']) or not np.array_equal(a['labels'],labels):raise ValueError(f'sample mismatch {name}')
 pred=a['logits'].argmax(axis=1); correct=int((pred==labels).sum());ci=wilson(correct,n)
 perclass=[]
 for i,category in enumerate(cfg['label_names']):
  mask=labels==i; perclass.append({'name':category,'correct':int((pred[mask]==labels[mask]).sum()),'total':int(mask.sum())})
 rows.append({'method':name,'correct':correct,'total':n,'accuracy':correct/n,'approx_binomial_wilson_reference':ci,'agree_with_fp32':float(np.mean(pred==ref.argmax(axis=1))),'per_class':perclass})
data={'scope':'class-balanced 200 example held-out subset; CPU fake quant; no FPGA execution','samples':n,'calibration':'100 disjoint validation images','results':rows,'cpu_measurement':meta['onnx_cpu']}
(root/'accuracy_comparison.json').write_text(json.dumps(data,indent=2)+'\n')
lines=['# EuroSAT ResNet-18 paired CPU accuracy smoke comparison','','Same weights, preprocessed images, and selected held-out rows; different quantization schemes. Dataset is class-balanced by construction. Wilson intervals are a rough binomial reference only: this stratified sample is not iid, so they are not a calibrated confidence interval for the dataset. Fake quant is not FPGA execution.','','| Path | Correct / 200 | Accuracy | Approx. binomial interval | Prediction agreement with FP32 |','| --- | ---: | ---: | ---: | ---: |']
for row in rows:
 lo,hi=row['approx_binomial_wilson_reference'];lines.append('| {} | {} | {:.1%} | {:.1%}-{:.1%} | {:.1%} |'.format(row['method'],row['correct'],row['accuracy'],lo,hi,row['agree_with_fp32']))
lines += ['','Per-class values, row identifiers, input hashes and raw outputs are in accuracy_comparison.json, dataset_evaluation.json and the NPZ files. 100 validation samples are distinct from the 200 test samples. CPU timing was measured on the remote x86 host during concurrent builds; it is not a Zynq CPU or FPGA timing.','', 'DPU compilation and FINN build results are tracked separately; no latency or resource comparison is implied by this table.']
(root/'ACCURACY_COMPARISON.md').write_text('\n'.join(lines)+'\n')
print((root/'ACCURACY_COMPARISON.md').read_text())
