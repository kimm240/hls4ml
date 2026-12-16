#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent; root=p.parent; orig=root/'heldout200_precision32_reboot_20261216'; dataset=root.parent/'test_subset.npz'; cpufile=root.parent/'test_cpu_outputs.npz'; rec=json.loads((orig/'result.json').read_text()); prefix=json.loads((orig/'partial_flushed_prefix_20261216.json').read_text())
def sha(f):
 h=hashlib.sha256()
 with f.open('rb') as s:
  for x in iter(lambda:s.read(1048576),b''): h.update(x)
 return h.hexdigest()
def check(cond,msg):
 if not cond: raise ValueError(msg)
try:
 check(sha(dataset)==rec['test_sha256'] and sha(cpufile)==rec['cpu_outputs_sha256'],'dataset identity mismatch')
 binary=root/'precision32_sample16_20261210/eurosat_resnet18_prj/solution1/csim/build/csim.exe'; check(sha(binary)==rec['csim_binary_sha256'],'binary identity mismatch')
 check(prefix['samples']==44 and prefix['run_metadata']['csim_binary_sha256']==rec['csim_binary_sha256'],'prefix identity mismatch')
 original=np.loadtxt(orig/'tb_data/csim_results.log',ndmin=2); first=np.array(prefix['hls_logits']); check(first.shape==(44,10) and np.array_equal(first,original[:44]),'prefix mismatch')
 blocks=[first]
 for a,b in [(44,96),(96,148),(148,200)]:
  q=p/f'rows_{a:03d}_{b:03d}'; m=json.loads((q/'manifest.json').read_text()); check((q/'status.txt').read_text().strip()=='completed' and (q/'exit_code.txt').read_text().strip()=='0',f'{q.name} not completed'); check((m['start_inclusive'],m['end_exclusive'])==(a,b) and m['binary_sha256']==rec['csim_binary_sha256'],'manifest mismatch'); check(sha(q/'tb_data/tb_input_features.dat')==m['input_sha256'] and sha(q/'tb_data/tb_output_predictions.dat')==m['cpu_predictions_sha256'],'input mismatch'); y=np.loadtxt(q/'tb_data/csim_results.log',ndmin=2); check(y.shape==(b-a,10) and np.isfinite(y).all(),'output shape/finite failure'); overlap=min(len(original),b)-a
  if overlap>0: check(np.array_equal(y[:overlap],original[a:a+overlap]),f'overlap mismatch {q.name}')
  blocks.append(y)
 got=np.concatenate(blocks); check(got.shape==(200,10),'coverage failure')
 with np.load(dataset) as d,np.load(cpufile) as c:
  check(np.array_equal(d['row_ids'],c['row_ids']) and np.array_equal(d['labels'],c['labels']),'row alignment failure'); labels=d['labels']; cpu=c['logits']; check(np.array_equal(d['row_ids'][:44],np.array(prefix['row_ids'])) and np.array_equal(labels[:44],np.array(prefix['labels'])),'prefix row identity mismatch'); diff=np.abs(got-cpu); result={'status':'completed','scope':'host C simulation; ordered 44-row prefix plus three parallel 52-row shards; no RTL or FPGA latency','samples':200,'hls_correct':int((got.argmax(1)==labels).sum()),'cpu_correct':int((cpu.argmax(1)==labels).sum()),'top1_agrees_with_cpu':int((got.argmax(1)==cpu.argmax(1)).sum()),'max_abs_logit_error':float(diff.max()),'mean_abs_logit_error':float(diff.mean()),'overlap_original_rows_compared':max(0,min(len(original),200)-44)}; np.savez_compressed(p/'combined_outputs.npz',row_ids=d['row_ids'],labels=labels,hls_logits=got,cpu_logits=cpu)
 result['outputs_sha256']=sha(p/'combined_outputs.npz'); (p/'combined_result.json').write_text(json.dumps(result,indent=2)+'\n'); print(json.dumps(result))
except (ValueError,FileNotFoundError) as e:
 print('NOT_READY_OR_INVALID:',e,file=sys.stderr); sys.exit(1)
