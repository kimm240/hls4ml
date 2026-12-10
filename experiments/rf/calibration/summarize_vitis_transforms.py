from pathlib import Path
import hashlib,json
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf');v=root/'vitis_ai';out=v/'transform_comparison_20261210';out.mkdir(exist_ok=False)
b=np.load(v/'tune_calib5_20261210/outputs.npz');base=b['logits'];labels=b['labels'];gold=b['fp32_logits'];result={'status':'running','scope':'exploratory DPU INT8 quantizer option study; NNDCT fake-quant CPU, not hardware inference','samples':220,'calibration_samples':1100,'baseline_correct':int((base.argmax(1)==labels).sum()),'variants':[]}
for name in ('no_cle','no_bias_corr','neither'):
 p=v/('tune_transform_'+name+'_20261210');z=np.load(p/'outputs.npz');got=z['logits'];info=json.loads((p/'result.json').read_text());parts=json.loads((p/'partition_analysis.json').read_text())
 if not np.array_equal(z['labels'],labels) or not np.array_equal(z['fp32_logits'],gold) or got.shape!=base.shape:raise ValueError('variant sample mismatch')
 if int((p/'compile_zcu104_exit.txt').read_text())!=0 or parts['status']!='completed':raise ValueError('variant DPU compile failed')
 model=p/'compiled_zcu104'/('rf_'+name+'.xmodel')
 result['variants'].append({'name':name,'correct':info['correct'],'agree_fp32':info['agree_fp32'],'include_cle':info['include_cle'],'include_bias_corr':info['include_bias_corr'],'outputs_exact_to_baseline':bool(np.array_equal(got,base)),'max_abs_difference_to_baseline':float(np.max(np.abs(got-base))),'mean_abs_logit_error_to_fp32':float(np.mean(np.abs(got-gold))),'devices':parts['devices'],'xmodel_sha256':hashlib.sha256(model.read_bytes()).hexdigest()})
result['status']='completed';result['caveat']='Configuration comparison uses an inspected test split that was also evaluated during model training; no independent final accuracy or DPU execution demonstrated.'
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n')
