from pathlib import Path
import hashlib, json, time
import numpy as np
import onnx
from onnx import numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx

root = Path('/home/user/ai-toolchain-benchmark-20261208')
out = root / 'rf/direct_integer8_finn_matched_20261210'
model_path = root / 'rf/finn/rf_integer8_full.onnx'
model = onnx.load(model_path)
expected_ops = ['Conv', 'MultiThreshold', 'Conv', 'MultiThreshold', 'MultiThreshold', 'Conv',
                'MultiThreshold', 'Add', 'MultiThreshold', 'Conv', 'MultiThreshold', 'MultiThreshold',
                'Conv', 'MultiThreshold', 'Add', 'MultiThreshold', 'Flatten', 'MatMul', 'Add']
assert [n.op_type for n in model.graph.node] == expected_ops
initializers = {x.name: numpy_helper.to_array(x) for x in model.graph.initializer}
for name, a in initializers.items():
    assert np.isfinite(a).all() and np.equal(a, np.rint(a)).all(), name
    if name.endswith('_th'):
        assert (np.diff(a, axis=-1) >= 0).all(), name
    assert a.min() >= -(2**31) and a.max() < 2**31, name

weights = ['head_w', 'res1_c1_w', 'res1_c2_w', 'res2_c1_w', 'res2_c2_w', 'fc_weight']
thresholds = ['head_th', 'res1_c1_th', 'res1_c2_th', 'res1_skip_th', 'res1_th',
              'res2_c1_th', 'res2_c2_th', 'res2_skip_th', 'res2_th', 'fc_bias']
assert set(weights + thresholds) == set(initializers)
arrays = ['#pragma once', '#include <cstdint>']
for name in weights + thresholds:
    a = initializers[name].astype(np.int32).reshape(-1)
    ty = 'int8_t' if name in weights else 'int32_t'
    if name in weights:
        assert a.min() >= -128 and a.max() <= 127
    vals = ','.join(str(int(x)) for x in a)
    arrays.append(f'static const {ty} {name}[{len(a)}] = {{{vals}}};')
(out / 'weights.h').write_text('\n'.join(arrays) + '\n')
(out / 'rf_integer8.hpp').write_text('''#pragma once
#include <ap_int.h>
void rf_integer8(const ap_int<8> input[256], ap_int<32> output[11]);
''')
(out / 'rf_integer8.cpp').write_text('''#include "rf_integer8.hpp"
#include "weights.h"
#include <cstdint>

static int16_t threshold(int32_t x, const int32_t* t, int offset) {
    unsigned low = 0, high = 255;
    while (low < high) {
        unsigned mid = (low + high) / 2;
        if (x >= t[mid]) low = mid + 1; else high = mid;
    }
    return int16_t(int(low) + offset);
}
static void conv(const int16_t in[][128], int16_t out[8][128], int channels,
                 const int8_t* weights, const int32_t* ts, int offset) {
    for (int oc = 0; oc < 8; ++oc) {
        for (int pos = 0; pos < 128; ++pos) {
            int32_t sum = 0;
            for (int ic = 0; ic < channels; ++ic) {
                for (int k = 0; k < 3; ++k) {
                    int p = pos + k - 1;
                    if (p >= 0 && p < 128) sum += int32_t(in[ic][p]) * weights[(oc*channels+ic)*3+k];
                }
            }
            out[oc][pos] = threshold(sum, ts + oc*255, offset);
        }
    }
}
static void residual(int16_t branch[8][128], const int16_t skip[8][128],
                     const int32_t* skip_th, const int32_t* sum_th, int16_t out[8][128]) {
    for (int c = 0; c < 8; ++c) {
        for (int pos = 0; pos < 128; ++pos) {
            int16_t s = threshold(skip[c][pos], skip_th, 0);
            out[c][pos] = threshold(int32_t(branch[c][pos]) + s, sum_th, 0);
        }
    }
}
void rf_integer8(const ap_int<8> input[256], ap_int<32> output[11]) {
    #pragma HLS INTERFACE m_axi port=input offset=slave bundle=gmem_in depth=256
    #pragma HLS INTERFACE m_axi port=output offset=slave bundle=gmem_out depth=11
    #pragma HLS INTERFACE s_axilite port=input bundle=control
    #pragma HLS INTERFACE s_axilite port=output bundle=control
    #pragma HLS INTERFACE s_axilite port=return bundle=control
    int16_t inp[2][128], head[8][128], a[8][128], b[8][128], r1[8][128], r2[8][128];
    for (int c = 0; c < 2; ++c) for (int p = 0; p < 128; ++p) inp[c][p] = input[c*128+p].to_int();
    conv(inp, head, 2, head_w, head_th, 0);
    conv(head, a, 8, res1_c1_w, res1_c1_th, 0);
    conv(a, b, 8, res1_c2_w, res1_c2_th, -128);
    residual(b, head, res1_skip_th, res1_th, r1);
    conv(r1, a, 8, res2_c1_w, res2_c1_th, 0);
    conv(a, b, 8, res2_c2_w, res2_c2_th, -128);
    residual(b, r1, res2_skip_th, res2_th, r2);
    for (int o = 0; o < 11; ++o) {
        int32_t sum = fc_bias[o];
        for (int c = 0; c < 8; ++c) for (int p = 0; p < 128; ++p)
            sum += int32_t(r2[c][p]) * fc_weight[(c*128+p)*11+o];
        output[o] = sum;
    }
}
''')
(out / 'tb.cpp').write_text('''#include "rf_integer8.hpp"
#include <fstream>
#include <iostream>
int main() {
    std::ifstream f("fixtures.txt");
    if (!f) return 2;
    for (int sample = 0; sample < 5; ++sample) {
        ap_int<8> input[256]; ap_int<32> output[11];
        for (int i = 0; i < 256; ++i) { int v; if (!(f >> v)) return 3; input[i] = v; }
        int expected[11]; for (int i = 0; i < 11; ++i) if (!(f >> expected[i])) return 4;
        rf_integer8(input, output);
        for (int i = 0; i < 11; ++i) if (output[i].to_int() != expected[i]) {
            std::cerr << "Mismatch sample=" << sample << " output=" << i << " got=" << output[i] << " expected=" << expected[i] << "\\n";
            return 1;
        }
    }
    std::cout << "PASS: 5 samples, all 55 integer outputs matched QONNX" << std::endl;
    return 0;
}
''')
data = np.load(root / 'rf/heldout220.npz')
scale = json.loads((root / 'rf/finn/rf_integer8_accuracy.json').read_text())['input_scale']
m = ModelWrapper(str(model_path))
fixture = []
for i in range(5):
    x = np.clip(np.rint(data['x'][i][:, None, :] / scale), -128, 127).astype(np.float32)[None]
    y = execute_onnx(m, {'input': x})['output'].reshape(-1)
    assert np.equal(y, np.rint(y)).all() and len(y) == 11
    fixture.append(' '.join(str(int(v)) for v in x.reshape(-1)) + '\n' + ' '.join(str(int(v)) for v in y) + '\n')
(out / 'fixtures.txt').write_text(''.join(fixture))
(out / 'manifest.json').write_text(json.dumps(dict(model_sha256=hashlib.sha256(model_path.read_bytes()).hexdigest(),
    source='model-specific FINN integer QONNX graph; same quantized weights and thresholds', samples=5,
    test_scope='QONNX vs C++ exact 11 integer outputs for first five held-out samples',
    caveat='direct agent-written implementation; 16-bit storage of 8-bit activations; AXI interface differs from FINN'), indent=2)+'\n')
print('Generated full-model HLS source, 5 QONNX fixtures at', time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()))
