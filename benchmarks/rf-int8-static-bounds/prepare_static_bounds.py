from pathlib import Path
import shutil, subprocess, time

root = Path('/home/user/ai-toolchain-benchmark-20261208/rf')
src = root / 'direct_integer8_finn_matched_20261210'
dst = root / 'direct_integer8_static_bounds_20261210'
dst.mkdir(exist_ok=False)
for name in ('rf_integer8.cpp', 'rf_integer8.hpp', 'weights.h', 'tb.cpp', 'fixtures.txt',
             'native_batch.cpp', 'compare_220.py', 'rf_integer8.cfg', 'run_flow.sh', 'manifest.json'):
    shutil.copy2(src / name, dst / name)
p = dst / 'rf_integer8.cpp'
s = p.read_text()
old = '''    while (low < high) {
        unsigned mid = (low + high) / 2;
        if (x >= t[mid]) low = mid + 1; else high = mid;
    }'''
new = '''    for (unsigned iteration = 0; iteration < 8; ++iteration) {
        if (low < high) {
            unsigned mid = (low + high) / 2;
            if (x >= t[mid]) low = mid + 1; else high = mid;
        }
    }'''
assert s.count(old) == 1
s = s.replace(old, new)
old = 'static void conv(const int16_t in[][128], int16_t out[8][128], int channels,\n'
new = 'template <int CHANNELS>\nstatic void conv(const int16_t in[][128], int16_t out[8][128],\n'
assert s.count(old) == 1
s = s.replace(old,new).replace('ic < channels', 'ic < CHANNELS').replace('(oc*channels+ic)*3+k', '(oc*CHANNELS+ic)*3+k')
for old,new in [('conv(inp, head, 2,', 'conv<2>(inp, head,'), ('conv(head, a, 8,', 'conv<8>(head, a,'),
                ('conv(a, b, 8,', 'conv<8>(a, b,'), ('conv(r1, a, 8,', 'conv<8>(r1, a,')]:
    assert old in s
    s = s.replace(old,new)
assert 'channels' not in s
p.write_text(s)
for name in ('run_flow.sh', 'compare_220.py'):
    p = dst / name
    p.write_text(p.read_text().replace('direct_integer8_finn_matched_20261210', 'direct_integer8_static_bounds_20261210'))
(dst / 'start_utc.txt').write_text(time.strftime('%Y-%m-%dT%H:%M:%SZ\n', time.gmtime()))
with (dst / 'native_build.log').open('w') as log:
    p = subprocess.run(['g++', '-std=c++14', '-O2', '-I', '/tools/Xilinx/Vitis/2024.2/include',
                        'rf_integer8.cpp', 'tb.cpp', '-o', 'native_test'], cwd=dst, stdout=log, stderr=subprocess.STDOUT)
if p.returncode: raise SystemExit(f'compile failed: {p.returncode}')
with (dst / 'native_test.log').open('w') as log:
    p = subprocess.run(['./native_test'], cwd=dst, stdout=log, stderr=subprocess.STDOUT)
if p.returncode: raise SystemExit(f'native test failed: {p.returncode}')
with (dst / 'native_batch_build.log').open('w') as log:
    p = subprocess.run(['g++', '-std=c++14', '-O2', '-I', '/tools/Xilinx/Vitis/2024.2/include',
                        'rf_integer8.cpp', 'native_batch.cpp', '-o', 'native_batch'], cwd=dst, stdout=log, stderr=subprocess.STDOUT)
if p.returncode: raise SystemExit(f'batch compile failed: {p.returncode}')
for args,name in [(['/home/user/ai-toolchain-benchmark-20261208/finn/.venv/bin/python','compare_220.py'], 'native_220_launcher.log'),
                  (['bash','run_flow.sh'], 'launcher.log')]:
    with (dst / name).open('w') as log:
        p = subprocess.Popen(args, cwd=dst, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
        print(name, 'PID', p.pid)
print('Static-bound native five-sample test passed; 220-sample and HLS flows launched')
