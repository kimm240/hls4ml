from pathlib import Path
import json, os, shutil, subprocess, time

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_serial_broadcast_looped_20261210'
dst = root / 'hls4ml_serial_broadcast_zynq25_20261211'
record_path = root / 'serial_looped_synth_zynq25_20261211.json'
original_launcher_pid = 4474
def write(status, **kw):
    record_path.write_text(json.dumps(dict(status=status, **kw), indent=2) + '\n')
def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
def available_kib():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1])
    raise RuntimeError('No MemAvailable')
write('waiting_for_csim')
while not (src / 'comparison.json').exists():
    time.sleep(20)
result = json.loads((src / 'comparison.json').read_text())
if result.get('status') != 'completed' or not result.get('previous_csim_exact'):
    write('gated_csim_failure', comparison=result)
    raise SystemExit(1)
write('waiting_for_original_synthesis_and_memory', comparison=result)
while alive(original_launcher_pid) or available_kib() < 38 * 1024 * 1024:
    time.sleep(30)
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
for name in ('build_prj.tcl', 'project.tcl', 'smallcloud_test.cpp'):
    shutil.copy2(src / name, dst / name)
project=dst/'project.tcl'
txt=project.read_text().replace('xczu7ev-ffvc1156-2-e','xc7z020clg400-1').replace('set clock_period 10','set clock_period 40')
project.write_text(txt)
(dst / 'build_opt.tcl').write_text('array set opt { reset 0 csim 0 synth 1 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n')
write('running', comparison=result, start_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
start = time.monotonic()
with (dst / 'synth.log').open('w') as log:
    p = subprocess.run(['bash', '-c', 'source /tools/Xilinx/Vitis/2024.2/settings64.sh; ulimit -s unlimited; vitis_hls -f build_prj.tcl'],
                       cwd=dst, stdout=log, stderr=subprocess.STDOUT)
report=dst/'smallcloud_prj/solution1/syn/report/smallcloud_csynth.rpt'
text=(dst/'synth.log').read_text(errors='replace')
ok=p.returncode == 0 and report.is_file() and 'Finished Command csynth_design' in text
write('completed' if ok else 'failed', comparison=result, report_present=report.is_file(), exit_code=p.returncode,
      wall_seconds=time.monotonic() - start, end_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
