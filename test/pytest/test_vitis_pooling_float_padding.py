import os
import shutil
import subprocess
from pathlib import Path

import pytest


def test_vitis_pool_padding_float_average_and_fixed_max(tmp_path):
    compiler = shutil.which("g++")
    ap_types = os.environ.get("HLS4ML_AP_TYPES")
    if not compiler or not ap_types or not (Path(ap_types) / "ap_fixed.h").is_file():
        pytest.skip("g++ and HLS4ML_AP_TYPES pointing to Vitis simulation headers required")
    root = Path(__file__).resolve().parents[2]
    header_dir = root / "hls4ml/templates/vitis/nnet_utils"
    source = tmp_path / "pool.cpp"
    source.write_text(r"""
#include "nnet_pooling.h"
int main() {
    if (nnet::pad_val<float, nnet::Average>() != 0.0f) return 1;
    if (nnet::pad_val<double, nnet::Average>() != 0.0) return 2;
    if (nnet::pad_val<ap_fixed<16,6>, nnet::Average>() != 0) return 3;
    if (nnet::pad_val<ap_fixed<16,6>, nnet::Max>() != -32) return 4;
    if (nnet::pad_val<ap_ufixed<16,6>, nnet::Max>() != 0) return 5;
    return 0;
}
""")
    exe = tmp_path / "pool"
    subprocess.run(
        [compiler, "-std=c++14", f"-I{header_dir}", f"-I{ap_types}", f"-I{Path(ap_types).parent / 'nnet_utils'}", str(source), "-o", str(exe)],
        check=True,
        text=True,
    )
    subprocess.run([str(exe)], check=True, capture_output=True, text=True)
