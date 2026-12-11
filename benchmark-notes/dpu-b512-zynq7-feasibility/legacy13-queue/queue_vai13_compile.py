from pathlib import Path
import datetime,json,os,resource,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');record=root/'timing/rf_dpu33_vai13_compile.json'; log=root/'timing/rf_dpu33_vai13_compile.log'; status=root/'timing/vitis_ai13_pull.status'
if record.exists() or log.exists():raise SystemExit('refusing overwrite')
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
r={'state':'waiting_image','enqueued_utc':utc(),'scope':'legacy Vitis AI 1.3 model compile; includes Docker startup; not FPGA inference'}
def save():
 t=record.with_suffix('.tmp');t.write_text(json.dumps(r,indent=2)+'\n');os.replace(t,record);os.chown(record,1000,1000)
save()
while True:
 s=status.read_text() if status.exists() else ''
 if 'state=finished' in s:
  if 'exit_code=0' not in s:r.update(state='failed',reason='image download failed');save();raise SystemExit(1)
  break
 time.sleep(10)
cmd=['docker','run','--rm','--user','1000:1000','-e','HOME=/tmp','-v',str(root)+':/work','-w','/work','xilinx/vitis-ai-cpu:1.3.411','bash','/work/rf/compile_rf_dpu33_legacy13.sh']
r.update(state='running',started_utc=utc(),argv=cmd);save();t=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
with log.open('x') as f:
 os.chown(log,1000,1000); proc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL)
after=resource.getrusage(resource.RUSAGE_CHILDREN)
r.update(state='completed' if proc.returncode==0 else 'failed',exit_code=proc.returncode,ended_utc=utc(),wall_seconds=time.monotonic()-t,child_user_cpu_seconds=after.ru_utime-before.ru_utime,child_system_cpu_seconds=after.ru_stime-before.ru_stime);save()
