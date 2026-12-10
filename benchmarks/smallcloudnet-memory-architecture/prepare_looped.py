from pathlib import Path
import shutil, subprocess

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_serial_broadcast_compact_20261210'
dst = root / 'hls4ml_serial_broadcast_looped_20261210'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
for name in ('build_prj.tcl', 'project.tcl', 'smallcloud_test.cpp', 'build_opt.tcl', 'broadcast_compression.json', 'run_csim.sh'):
    shutil.copy2(src / name, dst / name)
shutil.copytree(src / 'tb_data', dst / 'tb_data')
for artifact in (dst / 'tb_data').glob('*results*.log'):
    artifact.unlink()
p = dst / 'firmware/nnet_utils/nnet_transpose.h'
s = p.read_text()
old = 'for (int i = 0; i < CONFIG_T::N; i++) {\n        #pragma HLS UNROLL'
new = 'for (int i = 0; i < CONFIG_T::N; i++) {\n        #pragma HLS PIPELINE II=1'
assert s.count(old) == 1
p.write_text(s.replace(old, new))
p = dst / 'firmware/nnet_utils/nnet_activation.h'
s = p.read_text()
old = '''template <class data_T, class res_T, typename CONFIG_T> void relu(data_T data[CONFIG_T::n_in], res_T res[CONFIG_T::n_in]) {
    #pragma HLS PIPELINE

    data_T datareg;
    for (int ii = 0; ii < CONFIG_T::n_in; ii++) {'''
new = '''template <class data_T, class res_T, typename CONFIG_T> void relu(data_T data[CONFIG_T::n_in], res_T res[CONFIG_T::n_in]) {
    data_T datareg;
    for (int ii = 0; ii < CONFIG_T::n_in; ii++) {
        #pragma HLS PIPELINE II=1'''
assert s.count(old) == 1
p.write_text(s.replace(old, new))
p = dst / 'firmware/nnet_utils/nnet_pooling.h'
s = p.read_text()
start = s.index('void pooling2d_cl(')
end = s.index('void pooling2d_cf(', start)
part = s[start:end]
old = '    #pragma HLS PIPELINE II=CONFIG_T::reuse_factor\n'
assert part.count(old) == 1
part = part.replace(old, '', 1)
old = '            for (int jj = 0; jj < restricted_padded_width; jj += CONFIG_T::stride_width) {\n'
assert part.count(old) == 1
part = part.replace(old, old + '                #pragma HLS PIPELINE II=1\n')
p.write_text(s[:start] + part + s[end:])
launcher = dst / 'run_csim.sh'
with (dst / 'launcher.log').open('w') as log:
    proc = subprocess.Popen([str(launcher)], cwd=dst, stdin=subprocess.DEVNULL, stdout=log,
                            stderr=subprocess.STDOUT, start_new_session=True)
    (dst / 'launcher.pid').write_text(str(proc.pid) + '\n')
print('Serial broadcast looped C simulation PID', proc.pid)
