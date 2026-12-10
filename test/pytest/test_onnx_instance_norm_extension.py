import importlib.util
from pathlib import Path

import numpy as np
import pytest

onnx = pytest.importorskip('onnx')
from onnx import TensorProto, helper, numpy_helper  # noqa: E402

import hls4ml  # noqa: E402
from hls4ml.model.layers import Constant  # noqa: E402

EXT = Path(__file__).resolve().parents[2] / 'examples/onnx_instance_norm/instance_norm_extension.py'
spec = importlib.util.spec_from_file_location('experimental_instance_norm', EXT)
ext = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ext)
ext.register('Vivado')
ext.register('Vitis')


def make_model():
    x = helper.make_tensor_value_info('data_in', TensorProto.FLOAT, [1, 2, 8])
    y = helper.make_tensor_value_info('data_out', TensorProto.FLOAT, [1, 2, 8])
    scale = numpy_helper.from_array(np.array([0.5, 1.3], dtype=np.float32), 'scale')
    bias = numpy_helper.from_array(np.array([-0.2, 0.4], dtype=np.float32), 'bias')
    node = helper.make_node('InstanceNormalization', ['data_in', 'scale', 'bias'], ['data_out'], name='norm', epsilon=1e-5)
    shapes = [
        helper.make_tensor_value_info('scale', TensorProto.FLOAT, [2]),
        helper.make_tensor_value_info('bias', TensorProto.FLOAT, [2]),
    ]
    return helper.make_model(helper.make_graph([node], 'norm_graph', [x], [y], [scale, bias], value_info=shapes))


@pytest.mark.parametrize('backend', ['Vivado', 'Vitis'])
def test_instance_norm_native(tmp_path, monkeypatch, backend):
    monkeypatch.setattr(Constant, 'get_input_variable', lambda self, input_name=None: None)
    model = make_model()
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend=backend, default_precision='fixed<32,16>')
    hls = hls4ml.converters.convert_from_onnx_model(
        model,
        output_dir=str(tmp_path / 'project'),
        project_name='instance_norm',
        backend=backend,
        hls_config=cfg,
        io_type='io_parallel',
    )
    hls.compile()
    x = np.array(
        [[[-0.3, -0.2, -0.1, 0, 0.1, 0.2, 0.3, 0.4], [0.201, 0.202, 0.203, 0.201, 0.202, 0.203, 0.201, 0.202]]],
        dtype=np.float32,
    )
    ref = (x - x.mean(axis=2, keepdims=True)) / np.sqrt(x.var(axis=2, keepdims=True) + 1e-5)
    ref = (
        ref * np.array([0.5, 1.3], dtype=np.float32)[None, :, None] + np.array([-0.2, 0.4], dtype=np.float32)[None, :, None]
    )
    np.testing.assert_allclose(np.asarray(hls.predict(x)).reshape(ref.shape), ref, rtol=0, atol=0.01)


def test_instance_norm_rejects_stream(tmp_path, monkeypatch):
    monkeypatch.setattr(Constant, 'get_input_variable', lambda self, input_name=None: None)
    model = make_model()
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis', default_precision='fixed<32,16>')
    with pytest.raises(NotImplementedError, match='requires io_parallel'):
        hls = hls4ml.converters.convert_from_onnx_model(
            model,
            output_dir=str(tmp_path / 'project'),
            project_name='instance_norm',
            backend='Vitis',
            hls_config=cfg,
            io_type='io_stream',
        )
        hls.write()
