from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');p=root/'rf/scalehls_integer8_fc_interchange_lower_20261210';status=p/'native_queue.json'
def alive(pid):
 try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
status.write_text(json.dumps({'status':'waiting_for_lower','pid':265756},indent=2)+'\n')
while alive(265756):time.sleep(15)
r=json.loads((p/'result.json').read_text())
if r.get('status')!='generated':status.write_text(json.dumps({'status':'not_started','lower_result':r},indent=2)+'\n');raise SystemExit(1)
s=(root/'engines/scalehls-qor-nonaffine/verify_scalehls_rf_patched.py').read_text().replace("root/'engines/scalehls-qor-nonaffine'","root/'rf/scalehls_integer8_fc_interchange_lower_20261210'").replace('rf_patched_dce_generated.cpp','generated.cpp')
(p/'verify.py').write_text(s);status.write_text(json.dumps({'status':'running_verifier'},indent=2)+'\n')
with (p/'verify.log').open('w') as log:proc=subprocess.run([str(root/'hls4ml-isolated-py312/bin/python'),str(p/'verify.py')],cwd=p,stdout=log,stderr=subprocess.STDOUT)
result_path=p/'rf_patched_native_result.json'
result=json.loads(result_path.read_text()) if result_path.exists() else {'status':'missing_result'}
ok=proc.returncode==0 and result.get('status')=='completed'
status.write_text(json.dumps({'status':'passed' if ok else 'failed','verifier_exit':proc.returncode,'verification_status':result.get('status')},indent=2)+'\n')
if not ok:raise SystemExit(1)
