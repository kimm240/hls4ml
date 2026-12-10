from pathlib import Path
import json,subprocess,time
root=Path('/home/user/ai-toolchain-benchmark-20261208');out=root/'rf/zynq7_rf_axilite_20261210'
status=out/'hls_result.json';r={'status':'waiting_for_prior_jobs','scope':'xc7z020clg400-1, 25 MHz, RF full model, AXI-Lite arrays; no FPGA programming or board execution'}
def save():status.write_text(json.dumps(r,indent=2)+'\n')
def alive(pid):
 try:return Path(f'/proc/{pid}/stat').read_text().split(') ',1)[1][0]!='Z'
 except FileNotFoundError:return False
save()
try:
 while alive(311640):time.sleep(30)
 evidence=json.loads((out/'native_full_result.json').read_text())
 if evidence.get('status')!='completed':r.update(status='not_started',reason='native full reference check did not pass');save();raise SystemExit(0)
 r['status']='waiting_for_memory';save()
 while True:
  available=int(next(x.split()[1] for x in Path('/proc/meminfo').read_text().splitlines() if x.startswith('MemAvailable:')))
  if available>=38*1024*1024:break
  time.sleep(30)
 r['status']='hls_running';save();t=time.monotonic()
 with (out/'hls.log').open('w') as log:p=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && ulimit -s unlimited && vitis_hls -f run.tcl'],cwd=out,stdout=log,stderr=subprocess.STDOUT)
 report=out/'rf_zynq7_prj/solution1/syn/report/rf_integer8_csynth.rpt';cosim=out/'rf_zynq7_prj/solution1/sim/report/rf_integer8_cosim.rpt';log=(out/'hls.log').read_text(errors='replace')
 ips=list((out/'rf_zynq7_prj/solution1/impl/ip').glob('*.zip')) if (out/'rf_zynq7_prj/solution1/impl/ip').exists() else []
 checks={'csynth_report':report.exists(),'cosim_report':cosim.exists(),'five_sample_pass':'PASS: 5 samples, all 55 integer outputs matched QONNX' in log,'cosim_pass':'C/RTL co-simulation finished: PASS' in log,'packaged_ip':bool(ips)}
 r.update(status='finished_needs_report_review' if p.returncode==0 and all(checks.values()) else 'failed_or_incomplete',exit_code=p.returncode,wall_seconds=time.monotonic()-t,checks=checks,ip_packages=[str(x) for x in ips])
except Exception as e:r.update(status='failed',error=repr(e))
save()
