from pathlib import Path
import json, os, signal, subprocess, time

root = Path('/home/user/ai-toolchain-benchmark-20261208/rf')
dst = root / 'direct_rtl_integer8_20261210'
status = dst / 'ooc_status.json'
def save(state, **kwargs):
    status.write_text(json.dumps(dict(status=state, **kwargs), indent=2) + '\n')
def avail():
    for line in Path('/proc/meminfo').read_text().splitlines():
        if line.startswith('MemAvailable:'):
            return int(line.split()[1])
    raise RuntimeError('MemAvailable missing')
assert (dst / 'xsim_pass_utc.txt').exists()
assert not (dst / 'ooc.log').exists()
save('waiting_for_other_implementation_and_memory')
while not (root / 'direct_integer8_static_bounds_20261210/impl_end_utc.txt').exists() or avail() < 28 * 1024 * 1024:
    time.sleep(20)
started = time.monotonic()
with (dst / 'ooc.log').open('w') as log:
    p = subprocess.Popen(['bash', '-c', 'source /tools/Xilinx/Vivado/2024.2/settings64.sh; exec vivado -mode batch -source direct_rtl_ooc.tcl'],
                         cwd=dst, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    save('running', pid=p.pid, start_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
    paused = False
    while p.poll() is None:
        available = avail()
        if available < 3 * 1024 * 1024 and not paused:
            os.killpg(p.pid, signal.SIGSTOP)
            paused = True
            print(f'paused process group {p.pid}, available_kib={available}', flush=True)
        elif available > 10 * 1024 * 1024 and paused:
            os.killpg(p.pid, signal.SIGCONT)
            paused = False
            print(f'resumed process group {p.pid}, available_kib={available}', flush=True)
        time.sleep(5)
    rc = p.returncode
save('completed' if rc == 0 else 'failed', exit_code=rc, wall_seconds=time.monotonic()-started,
     end_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
