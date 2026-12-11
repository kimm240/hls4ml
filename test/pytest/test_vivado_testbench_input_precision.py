import shutil
import subprocess

import numpy as np
import pytest
from onnx import TensorProto, helper

from hls4ml.converters import convert_from_onnx_model
from hls4ml.utils.config import config_from_onnx_model


@pytest.mark.skipif(shutil.which('vitis_hls') is None, reason='Vitis HLS is required for C simulation')
def test_vitis_testbench_preserves_decimal_input_precision(tmp_path):
    x = helper.make_tensor_value_info('x', TensorProto.FLOAT, [1, 4])
    y = helper.make_tensor_value_info('y', TensorProto.FLOAT, [1, 4])
    graph = helper.make_graph([helper.make_node('Relu', ['x'], ['y'], name='relu')], 'precision', [x], [y])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 13)])
    model.ir_version = 8
    config = config_from_onnx_model(model, granularity='name', backend='Vitis', default_precision='fixed<64,32>')
    hls_model = convert_from_onnx_model(
        model, hls_config=config, backend='Vitis', io_type='io_stream',
        output_dir=str(tmp_path), part='xczu7ev-ffvc1156-2-e', clock_period=10,
    )
    hls_model.write()

    # Isolate input precision from the separate output formatting limitation.
    testbench = tmp_path / 'myproject_test.cpp'
    text = testbench.read_text()
    text = text.replace('#include <fstream>', '#include <fstream>\n#include <iomanip>')
    text = text.replace('std::ofstream fout(RESULTS_LOG);', 'std::ofstream fout(RESULTS_LOG);\n    fout << std::setprecision(17);')
    testbench.write_text(text)
    data = tmp_path / 'tb_data'
    data.mkdir(exist_ok=True)
    values = '1.0000000002328306 ' * 4 + '\n'
    (data / 'tb_input_features.dat').write_text(values)
    (data / 'tb_output_predictions.dat').write_text(values)
    (tmp_path / 'build_opt.tcl').write_text(
        'array set opt { reset 0 csim 1 synth 0 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n'
    )
    subprocess.run(['vitis_hls', '-f', 'build_prj.tcl'], cwd=tmp_path, check=True, capture_output=True, text=True)
    actual = np.loadtxt(data / 'csim_results.log')
    expected = np.full(4, 1.0 + 2.0**-32, dtype=np.float64)
    np.testing.assert_array_equal(actual, expected)
