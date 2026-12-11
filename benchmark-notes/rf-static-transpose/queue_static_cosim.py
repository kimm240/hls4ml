#!/usr/bin/env python3
from pathlib import Path
import json,os,subprocess,time,datetime,sys
r=Path('/home/user/ai-toolchain-benchmark-20261208');p=r/'rf/hls4ml_rf_static_transpose_20261211';project=p/'project';out=p/'rtl_cosim3';out.mkdir(exist_ok=False);record=out/'status.json'
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
d={'state':'waiting_synthesis','enqueued_utc':now(),'scope':'static transpose full RF RTL cosimulation, first three inputs; excludes synthesis'}
def save():
 tmp=record.with_suffix('.tmp');tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,record)
def memory():return int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
save();s=p/'guarded_build_status.json'
while True:
 if s.exists():
  v=json.loads(s.read_text());state=v.get('state')
  if state=='completed':break
  if state=='failed':d.update(state='not_started',reason='synthesis failed');save();raise SystemExit(1)
 time.sleep(10)
d['state']='waiting_memory';save()
while memory()<38*1024*1024:time.sleep(10)
tb=project/'tb_data'
for name in ('tb_input_features.dat','tb_output_predictions.dat'):
 file=tb/name; orig=file.read_text().splitlines();(out/(name+'.all220')).write_text('\n'.join(orig)+'\n');file.write_text('\n'.join(orig[:3])+'\n')
(project/'build_opt.tcl').write_text('array set opt { reset 0 csim 0 synth 0 cosim 1 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
d.update(state='running',started_utc=now());save();t=time.monotonic()
try:
 with (out/'cosim.log').open('x') as log:
  proc=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && ulimit -s unlimited && vitis_hls -f build_prj.tcl'],cwd=project,stdout=log,stderr=subprocess.STDOUT)
 text=(out/'cosim.log').read_text(errors='replace');report=project/'rfint_prj/solution1/sim/report/rfint_cosim.rpt';rtl=tb/'rtl_cosim_results.log'
 # Check both tool verdict and exact integer result, not merely exit code.
 ok=proc.returncode==0 and 'C/RTL co-simulation finished: PASS' in text and report.exists() and 'Pass' in report.read_text(errors='replace') and rtl.exists()
 if ok:
  vals=[float(x) for x in rtl.read_text().split()];ref=[int(x) for x in (out/'tb_output_predictions.dat.all220').read_text().split()[:33]]
  ok=len(vals)==33 and all(a==b for a,b in zip(vals,ref))
 d.update(state='completed' if ok else 'failed',exit_code=proc.returncode,ended_utc=now(),wall_seconds=time.monotonic()-t,rtl_report_present=report.exists(),rtl_output_present=rtl.exists(),samples=3,expected_outputs=33)
finally:
 for name in ('tb_input_features.dat','tb_output_predictions.dat'):(tb/name).write_text((out/(name+'.all220')).read_text())
 save()
