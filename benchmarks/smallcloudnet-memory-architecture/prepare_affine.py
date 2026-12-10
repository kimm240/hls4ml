from pathlib import Path
import shutil, subprocess

root = Path('/home/user/ai-toolchain-benchmark-20261208/models/smallcloudnet_beavercube')
src = root / 'hls4ml_serial_broadcast_compact_20261210/firmware'
dst = root / 'channel_affine_modelshape_hls_20261210'
dst.mkdir(exist_ok=False)
shutil.copytree(src / 'nnet_utils', dst / 'nnet_utils')
scale = (src / 'weights/s202.txt').read_text()
bias = (src / 'weights/b202.txt').read_text()
assert len(scale.split(',')) == len(bias.split(',')) == 64
(dst / 'affine.hpp').write_text('''#pragma once
#include <ap_fixed.h>
#include "nnet_utils/nnet_batchnorm.h"
using value_t = ap_fixed<16, 6>;
using result_t = ap_fixed<33, 13>;
struct config : nnet::batchnorm_config {
    static const unsigned n_in = 65536;
    static const unsigned n_scale_bias = 64;
    static const unsigned spatial_size = 1024;
    typedef value_t scale_t;
    typedef value_t bias_t;
    template<class X, class Y> using product = nnet::product::mult<X, Y>;
};
static const value_t scales[64] = {''' + scale + '''};
static const value_t biases[64] = {''' + bias + '''};
void channel_affine(value_t input[65536], result_t output[65536]);
''')
(dst / 'affine.cpp').write_text('''#include "affine.hpp"
void channel_affine(value_t input[65536], result_t output[65536]) {
    #pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem_in depth=65536
    #pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem_out depth=65536
    #pragma HLS INTERFACE s_axilite port=input bundle=control
    #pragma HLS INTERFACE s_axilite port=output bundle=control
    #pragma HLS INTERFACE s_axilite port=return bundle=control
    nnet::normalize_channel_first<value_t, result_t, config>(input, output, scales, biases);
}
'''.replace('static const value_t scales','static const value_t scales'))
# Kernel function parameters are read-only; local mutable copies are needed because
# hls4ml's experimental function signature accepts non-const pointers.
cpp = (dst / 'affine.cpp').read_text().replace(
    '    nnet::normalize_channel_first<value_t, result_t, config>(input, output, scales, biases);',
    '    static value_t scale_local[64] = {' + scale + '};\n'
    '    static value_t bias_local[64] = {' + bias + '};\n'
    '    nnet::normalize_channel_first<value_t, result_t, config>(input, output, scale_local, bias_local);')
(dst / 'affine.cpp').write_text(cpp)
(dst / 'affine_tb.cpp').write_text('''#include "affine.hpp"
#include <cstdint>
#include <iostream>
static value_t input[65536];
static result_t output[65536];
int main() {
    uint32_t state = 240;
    for (unsigned i = 0; i < 65536; ++i) {
        state = state * 1664525u + 1013904223u;
        input[i] = (int((state >> 16) & 65535) - 32768) / 1024.0;
    }
    channel_affine(input, output);
    unsigned mismatches = 0;
    for (unsigned i = 0; i < 65536; ++i) {
        result_t expected = nnet::product::mult<value_t, value_t>::product(input[i], scales[i / 1024]) + biases[i / 1024];
        mismatches += output[i] != expected;
    }
    std::cout << "Compared 65536 outputs; mismatches=" << mismatches << std::endl;
    return mismatches ? 1 : 0;
}
''')
(dst / 'affine.cfg').write_text('''part=xczu7ev-ffvc1156-2-e
[hls]
clock=10ns
flow_target=vivado
syn.file=affine.cpp
syn.top=channel_affine
tb.file=affine_tb.cpp
''')
launcher = dst / 'run.sh'
launcher.write_text('''#!/bin/bash
source /tools/Xilinx/Vitis/2024.2/settings64.sh
cd "$(dirname "$0")" || exit 1
date -u +%FT%TZ > start_utc.txt
for stage in csim synth cosim; do
  date -u +%FT%TZ > "${stage}_start_utc.txt"
  case "$stage" in
    csim) vitis-run --mode hls --config affine.cfg --work_dir channel_affine --csim ;;
    synth) v++ --compile --mode hls --config affine.cfg --work_dir channel_affine ;;
    cosim) test -d channel_affine/hls/syn || exit 99
           vitis-run --mode hls --config affine.cfg --work_dir channel_affine --cosim ;;
  esac > "${stage}.log" 2>&1
  rc=$?
  echo "EXIT=$rc" >> "${stage}.log"
  date -u +%FT%TZ > "${stage}_end_utc.txt"
  if [ "$rc" -ne 0 ]; then exit "$rc"; fi
done
''')
launcher.chmod(0o755)
with (dst / 'launcher.log').open('w') as log:
    proc = subprocess.Popen([str(launcher)], cwd=dst, stdin=subprocess.DEVNULL, stdout=log,
                            stderr=subprocess.STDOUT, start_new_session=True)
    (dst / 'launcher.pid').write_text(str(proc.pid) + '\n')
print('Model-shape affine C sim, synth, cosim PID', proc.pid)
