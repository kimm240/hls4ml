import numpy as np
import pytest

onnx = pytest.importorskip('onnx')
pytest.importorskip('qonnx')
from onnx import TensorProto, helper, numpy_helper
from qonnx.core.modelwrapper import ModelWrapper
import hls4ml


def test_onnx_conv_initializer_names_are_connected(tmp_path):
    weights = np.ones((1, 3, 3, 1), dtype=np.float32)
    bias = np.array([0.5], dtype=np.float32)
    node = helper.make_node(
        'Conv', ['images', '1.weight', 'model.0.bias'], ['output'], name='conv',
        domain='qonnx.custom_op.channels_last', kernel_shape=[3, 3], strides=[1, 1],
        pads=[0, 0, 0, 0], dilations=[1, 1], group=1,
    )
    graph = helper.make_graph(
        [node], 'conv_with_named_initializers',
        [helper.make_tensor_value_info('images', TensorProto.FLOAT, [1, 4, 4, 1])],
        [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 2, 2, 1])],
        [numpy_helper.from_array(weights, '1.weight'), numpy_helper.from_array(bias, 'model.0.bias')],
    )
    model = ModelWrapper(helper.make_model(graph))
    config = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
    hls_model = hls4ml.converters.convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'hls'), project_name='conv_test', backend='Vitis', hls_config=config,
    )
    assert any(layer.class_name == 'Conv2D' for layer in hls_model.get_layers())
    hls_model.compile()
    x = np.ones((1, 4, 4, 1), dtype=np.float32)
    np.testing.assert_allclose(hls_model.predict(x).reshape(-1), np.full(4, 9.5), rtol=0, atol=0.01)


def test_colliding_sanitized_initializer_names_are_rejected():
    weights = np.ones((1, 3, 3, 1), dtype=np.float32)
    bias = np.array([0.5], dtype=np.float32)
    node = helper.make_node(
        'Conv', ['images', 'model.weight', 'model_weight'], ['output'], name='conv',
        domain='qonnx.custom_op.channels_last', kernel_shape=[3, 3], strides=[1, 1],
        pads=[0, 0, 0, 0], dilations=[1, 1], group=1,
    )
    graph = helper.make_graph(
        [node], 'conv_with_colliding_names',
        [helper.make_tensor_value_info('images', TensorProto.FLOAT, [1, 4, 4, 1])],
        [helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 2, 2, 1])],
        [numpy_helper.from_array(weights, 'model.weight'), numpy_helper.from_array(bias, 'model_weight')],
    )
    model = ModelWrapper(helper.make_model(graph))
    with pytest.raises(ValueError, match='both sanitize'):
        hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
