from pathlib import Path
import json,statistics,hashlib,datetime
r=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
out=r/'fresh4400_phase_audit_20261211';out.mkdir(exist_ok=True)
def stats(xs):
 y=sorted(xs);n=len(y)
 return {'n':n,'min_cycles':y[0],'median_cycles':statistics.median(y),'p95_cycles':y[(95*n+99)//100-1],'max_cycles':y[-1]}
res={}
for name,folder in [('FINN','zynq7_finn_fresh4400_20261211'),('direct_HLS','zynq7_hls_fresh4400_20261211'),('direct_RTL','zynq7_rtl_fresh4400_20261211')]:
 p=r/folder
 checks=sorted(p.glob('batch_*.check.json'))
 assert checks
 cases=[];position=0;sha=hashlib.sha256()
 for file in checks:
  raw=file.read_bytes();sha.update(raw);d=json.loads(raw)
  assert d['offset']==position and not d['mismatches'] and d['compared_outputs']==11*d['samples']
  assert len(d['cpu_phase_cycles_input_compute_output'])==len(d['wrapper_cycles'])==d['samples']
  cases.extend(zip(d['cpu_phase_cycles_input_compute_output'],d['wrapper_cycles']))
  position+=d['samples']
 assert position==4400
 inputcycles=[p[0] for p,w in cases];compute=[p[1] for p,w in cases];output=[p[2] for p,w in cases];total=[sum(p) for p,w in cases]
 wrapper=[w for p,w in cases]
 res[name]={'batches':len(checks),'samples':len(cases),'ordered_check_files_sha256':sha.hexdigest(),'input_cpu_cycles':stats(inputcycles),'poll_and_compute_cpu_cycles':stats(compute),'output_cpu_cycles':stats(output),'total_cpu_cycles':stats(total),'fpga_wrapper_cycles':stats(wrapper) if any(wrapper) else None,'total_median_nominal_ms_at_650mhz':statistics.median(total)/650000}
 if any(wrapper):
  residual=[c-26*w for c,w in zip(compute,wrapper)]
  res[name]['poll_phase_less_nominal_wrapper_cpu_cycles']=stats(residual)
  res[name]['wrapper_to_cpu_cycle_ratio_assumed']=26
d={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Audit all 4400 physical board timing records per path','assumptions':['PMU CPU 650 MHz and FPGA 25 MHz configured but not independently calibrated','CPU/FPGA phases may have counter-start/end offsets; subtracting cycles is a nominal residual, not precisely measured overhead','per-frame AXI input, polling and output; excludes preprocessing, postprocessing and JTAG','memory/cache/MMU disabled; design interfaces differ','direct HLS has no wrapper counter; zero is not zero hardware latency','matching individual check reports to integer reference is not a substitute for full numerical accuracy'],'results':res}
(out/'result.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
