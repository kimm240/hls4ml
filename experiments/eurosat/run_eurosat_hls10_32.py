from pathlib import Path
import json,subprocess,time
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18')
base=root/'hls4ml_pool_compiler24/precision32_sample16_20261210'
out=root/'hls4ml_pool_compiler24/ten_class_precision32_20261210'
out.mkdir(exist_ok=False)
record={'status':'preparing','scope':'10 class-balanced held-out real EuroSAT images; full-model hls4ml C simulation; not RTL or dataset accuracy','precision':'25 selected typedefs fixed<32,12>, others unchanged','model':'EuroSAT ResNet-18'}
status=out/'result.json';status.write_text(json.dumps(record,indent=2)+'\n')
t=time.monotonic()
try:
 data=np.load(root/'test_subset.npz');cpu=np.load(root/'test_cpu_outputs.npz')
 if not np.array_equal(data['labels'],cpu['labels']) or not np.array_equal(data['row_ids'],cpu['row_ids']):raise ValueError('CPU and input alignment mismatch')
 labels=data['labels'];classes=np.unique(labels)
 if len(classes)!=10:raise ValueError('expected 10 classes')
 indices=np.array([np.flatnonzero(labels==c)[0] for c in classes],dtype=int)
 inputs=data['x'][indices];expected=cpu['logits'][indices]
 if inputs.shape!=(10,3,224,224) or expected.shape!=(10,10):raise ValueError('unexpected fixture shape')
 (out/'tb_data').mkdir()
 np.savetxt(out/'tb_data/tb_input_features.dat',inputs.reshape(10,-1),fmt='%.9g')
 np.savetxt(out/'tb_data/tb_output_predictions.dat',expected,fmt='%.9g')
 (out/'weights').symlink_to(base/'firmware/weights',target_is_directory=True)
 record.update(status='running',sample_indices=indices.tolist(),row_ids=data['row_ids'][indices].tolist(),labels=labels[indices].tolist(),cpu_class=np.argmax(expected,axis=1).tolist(),setup_seconds=time.monotonic()-t)
 status.write_text(json.dumps(record,indent=2)+'\n')
 t=time.monotonic()
 binary=base/'eurosat_resnet18_prj/solution1/csim/build/csim.exe'
 with (out/'csim.log').open('w') as log:
  proc=subprocess.run(['bash','-c','ulimit -s unlimited; exec "$1"','run-csim',str(binary)],cwd=out,stdout=log,stderr=subprocess.STDOUT)
 record.update(exit_code=proc.returncode,simulation_wall_seconds=time.monotonic()-t)
 if proc.returncode:raise RuntimeError('C simulation executable failed')
 got=np.loadtxt(out/'tb_data/csim_results.log').reshape(10,10)
 delta=np.abs(got-expected);pred=got.argmax(axis=1);refpred=expected.argmax(axis=1)
 record.update(status='completed',hls_class=pred.tolist(),top1_agrees_with_cpu=int(np.count_nonzero(pred==refpred)),hls_correct=int(np.count_nonzero(pred==labels[indices])),cpu_correct=int(np.count_nonzero(refpred==labels[indices])),max_abs_logit_error=float(delta.max()),mean_abs_logit_error=float(delta.mean()),per_sample_max_abs_error=delta.max(axis=1).tolist())
except Exception as e:record.update(status='failed',error=repr(e))
status.write_text(json.dumps(record,indent=2)+'\n')
