from pathlib import Path
import subprocess,time,json,hashlib,os
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
out=root/'scalehls_perfection_prefix_recheck_20261211';out.mkdir(exist_ok=True)
cases=[('baseline','scalehls_perfection_prefix_test'),('guarded','scalehls_perfection_prefix_fixed_test')]
d={'scope':'Rerun existing binaries for minimal pure-prefix loop-perfection plus tiling regression; native C++ only','limitations':['executables were not rebuilt during this recheck','not full-model or RTL performance','guarded full compiler includes additional changes']}
for label,name in cases:
 p=root/name;t=time.monotonic();r=subprocess.run([str(p)],capture_output=True,text=True)
 d[label]={'exit_code':r.returncode,'stdout':r.stdout,'stderr':r.stderr,'wall_seconds':time.monotonic()-t,'binary_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
d['state']='expected_behavior_observed' if d['baseline']['exit_code']==1 and 'mismatches=744/1024' in d['baseline']['stdout'] and d['guarded']['exit_code']==0 and 'mismatches=0/1024' in d['guarded']['stdout'] else 'unexpected'
(out/'result.json').write_text(json.dumps(d,indent=2)+'\n')
