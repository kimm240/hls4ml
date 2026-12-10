#!/usr/bin/env python3
"""Compare validated same-board RF CPU and CPU/FPGA batch records."""
import argparse
import json
from pathlib import Path
import re
import statistics

p=argparse.ArgumentParser()
p.add_argument('--cpu',required=True,type=Path)
p.add_argument('--fpga',required=True,type=Path)
p.add_argument('--output',required=True,type=Path)
args=p.parse_args()
if args.output.exists(): raise SystemExit('refusing to overwrite output')
if json.loads((args.fpga/'board_validation.json').read_text()).get('state') != 'complete':
    raise SystemExit('FPGA validation is not complete')
def read_batches(directory,names):
    items=[json.loads((directory/n).read_text()) for n in names]
    if [(x['offset'],x['samples']) for x in items] != [(0,128),(128,92)]:
        raise SystemExit('batch offsets or counts differ')
    if any(x['mismatches'] or not x['all_cpu_phase_counts_nonzero'] for x in items):
        raise SystemExit('output mismatches or zero CPU phase counter')
    return items
cpu=read_batches(args.cpu,['check128_flags.json','check92_flags.json'])
fpga=read_batches(args.fpga,['batch_0_128.check.json','batch_128_92.check.json'])
for filename in ['batch_0_128.log','batch_128_92.log']:
    match=re.search(r'RUNNER_CONTROL_REGISTERS (\d+) (\d+)',(args.fpga/filename).read_text())
    if not match or tuple(map(int,match.groups())) != (0x08c50078,0x41093001):
        raise SystemExit('FPGA ARM control flags differ from baseline or are missing')
def values(batches,key): return [v for b in batches for v in b[key]]
def summary(seq):
    s=sorted(seq)
    return {'min':s[0],'median':statistics.median(s),'p95_nearest_rank':s[(95*len(s)+99)//100-1],'max':s[-1]}
cpu_phase=values(cpu,'cpu_phase_cycles_input_compute_output')
fpga_phase=values(fpga,'cpu_phase_cycles_input_compute_output')
kernel=values(fpga,'wrapper_cycles')
if any(x!=0 for x in kernel): raise SystemExit('unexpected HLS runtime cycle field')
cpu_total=[sum(x) for x in cpu_phase]
fpga_total=[sum(x) for x in fpga_phase]
data={'scope':'same 220 RF inputs and integer outputs, CPU-only versus ARM/AXI/FPGA; excludes JTAG, preprocessing and postprocessing',
      'samples':220,'matched_outputs_each':2420,'cpu_clock_mhz_configured':650,'fpga_clock_mhz_configured':25,
      'clock_caveat':'nominal design configuration, not independently measured',
      'cpu_cache_caveat':'both runs report I-cache, D-cache and MMU disabled; not a typical optimized Linux baseline',
      'pmu_caveat':'32-bit per-phase CPU cycle counter, not independently calibrated',
      'cpu_total_cpu_cycles':summary(cpu_total),'fpga_total_cpu_cycles':summary(fpga_total),
      'cpu_kernel_cpu_cycles':summary([x[1] for x in cpu_phase]),
      'fpga_compute_wrapper_cycles':None,
      'fpga_compute_caveat':'HLS IP has no hardware cycle counter; use cosimulation estimate separately',
      'cpu_total_nominal_ms':summary([x/650000 for x in cpu_total]),
      'fpga_total_nominal_ms':summary([x/650000 for x in fpga_total])}
args.output.write_text(json.dumps(data,indent=2)+'\n')
print(json.dumps(data,indent=2))
