from types import SimpleNamespace

import pytest

from hls4ml.writer.vivado_writer import VivadoWriter
from hls4ml.writer.vitis_writer import VitisWriter


@pytest.mark.parametrize('writer_cls', [VivadoWriter, VitisWriter])
def test_unlowered_conv_is_rejected_before_writing(writer_cls):
    model = SimpleNamespace(get_layers=lambda: [SimpleNamespace(name='bad_conv', class_name='Conv')])
    with pytest.raises(ValueError, match=r'unlowered ONNX Conv layer\(s\): bad_conv'):
        writer_cls().write_hls(model)


def test_writer_detects_real_onnx_unlowered_conv(tmp_path, monkeypatch):
    import numpy as np
    import onnx
    from onnx import TensorProto, helper, numpy_helper
    from qonnx.core.modelwrapper import ModelWrapper
    import hls4ml
    from hls4ml.model.layers import Constant

    # Isolate name wiring from the separate inputless-Constant issue.
    monkeypatch.setattr(Constant, 'get_input_variable', lambda self, input_name=None: None)
    weight = numpy_helper.from_array(np.ones((1, 3, 3, 1), dtype=np.float32), '1.weight')
    bias = numpy_helper.from_array(np.array([0.5], dtype=np.float32), 'bias')
    node = helper.make_node(
        'Conv', ['images', '1.weight', 'bias'], ['output'], name='conv',
        domain='qonnx.custom_op.channels_last', kernel_shape=[3, 3],
        strides=[1, 1], pads=[0, 0, 0, 0], dilations=[1, 1], group=1,
    )
    graph = helper.make_graph(
        [node], 'unlowered_conv',
        [helper.make_tensor_value_info('images', TensorProto.FLOAT, [1, 4, 4, 1])],
        [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 2, 2, 1])],
        [weight, bias],
    )
    model = ModelWrapper(helper.make_model(graph))
    config = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
    converted = hls4ml.converters.convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'project'), project_name='test_conv',
        backend='Vitis', hls_config=config,
    )
    assert any(layer.class_name == 'Conv' for layer in converted.get_layers())
    with pytest.raises(ValueError, match='unlowered ONNX Conv'):
        converted.write()
    assert not (tmp_path / 'project' / 'firmware' / 'test_conv.cpp').exists()


def test_writer_allows_lowered_onnx_conv(tmp_path, monkeypatch):
    import numpy as np
    import onnx
    from onnx import TensorProto, helper, numpy_helper
    from qonnx.core.modelwrapper import ModelWrapper
    import hls4ml
    from hls4ml.model.layers import Constant

    # Isolate name wiring from the separate inputless-Constant issue.
    monkeypatch.setattr(Constant, 'get_input_variable', lambda self, input_name=None: None)
    weight = numpy_helper.from_array(np.ones((1, 3, 3, 1), dtype=np.float32), 'weight1')
    bias = numpy_helper.from_array(np.array([0.5], dtype=np.float32), 'bias')
    node = helper.make_node(
        'Conv', ['images', 'weight1', 'bias'], ['output'], name='conv',
        domain='qonnx.custom_op.channels_last', kernel_shape=[3, 3],
        strides=[1, 1], pads=[0, 0, 0, 0], dilations=[1, 1], group=1,
    )
    graph = helper.make_graph(
        [node], 'unlowered_conv',
        [helper.make_tensor_value_info('images', TensorProto.FLOAT, [1, 4, 4, 1])],
        [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 2, 2, 1])],
        [weight, bias],
    )
    model = ModelWrapper(helper.make_model(graph))
    config = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
    converted = hls4ml.converters.convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'project'), project_name='test_conv',
        backend='Vitis', hls_config=config,
    )
    assert any(layer.class_name == 'Conv2D' for layer in converted.get_layers())
    converted.write()
    assert (tmp_path / 'project' / 'firmware' / 'test_conv.cpp').exists()
