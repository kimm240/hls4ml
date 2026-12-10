from pathlib import Path
import shutil, subprocess

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_deconv_compact'
dst = root / 'hls4ml_serial_memory_experiment_20261210'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'firmware', dst / 'firmware')
shutil.copy2('/tmp/codex_serial_conv2d.h', dst / 'firmware/nnet_utils/nnet_conv2d_latency.h')
for name in ('build_prj.tcl', 'project.tcl', 'smallcloud_test.cpp', 'build_opt.tcl'):
    shutil.copy2(src / name, dst / name)
shutil.copytree(src / 'tb_data', dst / 'tb_data')
for artifact in (dst / 'tb_data').glob('*results*.log'):
    artifact.unlink()
cpp = dst / 'firmware/smallcloud.cpp'
s = cpp.read_text()
lines = s.splitlines(keepends=True)
removed = [line for line in lines if '#pragma HLS ARRAY_PARTITION' in line or '#pragma HLS ARRAY_RESHAPE' in line
           or '#pragma HLS INTERFACE' in line or '#pragma HLS DATAFLOW' in line]
assert len(removed) == 98, len(removed)
s = ''.join(line for line in lines if line not in removed)
anchor = '    // hls-fpga-machine-learning insert IO\n'
interfaces = '''    #pragma HLS INTERFACE m_axi port=global_in offset=slave bundle=gmem_in depth=3072
    #pragma HLS INTERFACE m_axi port=layer200_out offset=slave bundle=gmem_out depth=4096
    #pragma HLS INTERFACE s_axilite port=global_in bundle=control
    #pragma HLS INTERFACE s_axilite port=layer200_out bundle=control
    #pragma HLS INTERFACE s_axilite port=return bundle=control
'''
assert s.count(anchor) == 1
cpp.write_text(s.replace(anchor, anchor + interfaces))
launcher = dst / 'run_csim.sh'
launcher.write_text('''#!/bin/bash
source /tools/Xilinx/Vitis/2024.2/settings64.sh
ulimit -s unlimited
cd "$(dirname "$0")" || exit 1
date -u +%FT%TZ > csim_start_utc.txt
/usr/bin/time -p vitis_hls -f build_prj.tcl > csim_serial.log 2>&1
rc=$?
echo "EXIT=$rc" >> csim_serial.log
date -u +%FT%TZ > csim_end_utc.txt
exit "$rc"
''')
launcher.chmod(0o755)
with (dst / 'launcher.log').open('w') as log:
    proc = subprocess.Popen([str(launcher)], cwd=dst, stdin=subprocess.DEVNULL,
                            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    (dst / 'launcher.pid').write_text(str(proc.pid) + '\n')
print('Experimental serial-memory C simulation PID', proc.pid, 'removed pragmas', len(removed))
