from pathlib import Path
import shutil, subprocess

root = Path('/home/user/ai-toolchain-benchmark-20261208/rf')
src = root / 'direct_rtl_integer8_20261210'
native = root / 'direct_integer8_finn_matched_20261210'
dst = root / 'direct_rtl_integer8_220_20261210'
dst.mkdir(exist_ok=False)
shutil.copy2(src / 'rf_integer8_rtl.sv', dst / 'rf_integer8_rtl.sv')
for p in src.glob('*.mem'):
    shutil.copy2(p, dst / p.name)
shutil.copy2(native / 'native_220_inputs.txt', dst / 'inputs.txt')
shutil.copy2(native / 'native_220_outputs.txt', dst / 'expected.txt')
s = (src / 'tb.sv').read_text()
s = s.replace('integer fd, rc, v, sample, i, expected[0:10], cycles;', 'integer fd, expected_fd, rc, v, sample, i, expected[0:10], cycles;')
s = s.replace('fd=$fopen("fixtures.txt", "r");', 'fd=$fopen("inputs.txt", "r");\n        expected_fd=$fopen("expected.txt", "r");')
s = s.replace('if (!fd) $fatal', 'if (!fd || !expected_fd) $fatal')
s = s.replace('sample<5;', 'sample<220;')
s = s.replace('$fscanf(fd, "%d", expected[i])', '$fscanf(expected_fd, "%d", expected[i])')
s = s.replace('$fclose(fd);', '$fclose(fd); $fclose(expected_fd);')
s = s.replace('TEST_PASS 5 inputs, 55 integer outputs match QONNX',
              'TEST_PASS 220 inputs, 2420 integer outputs match validated native reference')
assert 'sample<220;' in s and 'expected_fd' in s
(dst / 'tb.sv').write_text(s)
runner = (src / 'run_xsim.sh').read_text().replace('direct_rtl_integer8_20261210', 'direct_rtl_integer8_220_20261210')
(dst / 'run_xsim.sh').write_text(runner)
(dst / 'run_xsim.sh').chmod(0o755)
with (dst / 'launcher.log').open('w') as log:
    p = subprocess.Popen([str(dst / 'run_xsim.sh')], cwd=dst, stdin=subprocess.DEVNULL,
                         stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    (dst / 'launcher.pid').write_text(str(p.pid) + '\n')
print('RTL 220-input XSim PID', p.pid)
