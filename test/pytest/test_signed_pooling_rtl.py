"""Optional Vitis C/RTL regression for signed fixed-point average pooling."""

import os
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(
    os.environ.get('HLS4ML_RUN_HLS_COSIM') != '1' or not shutil.which('vitis-run') or not shutil.which('v++'),
    reason='requires HLS4ML_RUN_HLS_COSIM=1 and Vitis HLS tools',
)


@pytest.mark.parametrize('backend', ['vivado', 'vitis'])
def test_signed_average_pooling_rtl(tmp_path, backend):
    root = Path(__file__).resolve().parents[2]
    includes = root / 'hls4ml' / 'templates' / backend / 'nnet_utils'
    (tmp_path / 'kernel.h').write_text("""#include <ap_fixed.h>
typedef ap_fixed<32,16> value_t;
void top(value_t x[45], value_t y[3]);
""")
    (tmp_path / 'kernel.cpp').write_text("""#include "kernel.h"
#include <cassert>
#include "nnet_pooling.h"
struct cfg : nnet::pooling2d_config {
    static const unsigned in_height=3, in_width=5, n_filt=3;
    static const nnet::Pool_Op pool_op=nnet::Average;
    typedef value_t accum_t;
};
void top(value_t x[45], value_t y[3]) {
    nnet::global_pooling2d_cl<value_t,value_t,cfg>(x,y);
}
""")
    (tmp_path / 'test.cpp').write_text("""#include "kernel.h"
#include <cmath>
int main() {
    value_t x[45], y[3];
    for (int t=0; t<2; t++) {
        for (int i=0; i<15; i++) for (int c=0; c<3; c++)
            x[i*3+c] = (c*15+i)/64.0 - (t == 0 ? 0.5 : 0.75);
        top(x,y);
        for (int c=0; c<3; c++) {
            double expected=(c*15+7)/64.0 - (t == 0 ? 0.5 : 0.75);
            if (std::fabs(y[c].to_double()-expected)>0.002) return 1;
        }
    }
    return 0;
}
""")
    (tmp_path / 'hls.cfg').write_text(f"""part=xczu7ev-ffvc1156-2-e
[hls]
clock=10ns
flow_target=vivado
syn.file=kernel.cpp
syn.cflags=-I{includes} -I{root}/hls4ml/templates/vivado/nnet_utils
syn.top=top
tb.file=test.cpp
""")
    synth = ['v++', '--compile', '--mode', 'hls', '--config', 'hls.cfg', '--work_dir', 'top']
    cosim = ['vitis-run', '--mode', 'hls', '--config', 'hls.cfg', '--work_dir', 'top', '--cosim']
    subprocess.run(synth, cwd=tmp_path, check=True, timeout=900)
    assert (tmp_path / 'top' / 'hls' / 'syn').is_dir()
    subprocess.run(cosim, cwd=tmp_path, check=True, timeout=900)
