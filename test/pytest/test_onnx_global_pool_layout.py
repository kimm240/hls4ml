import numpy as np
import pytest
from onnx import TensorProto, helper

from hls4ml.converters import convert_from_onnx_model
from hls4ml.utils.config import config_from_onnx_model


@pytest.mark.parametrize('backend', ['Vivado', 'Vitis'])
@pytest.mark.parametrize('op', ['GlobalAveragePool', 'GlobalMaxPool'])
@pytest.mark.parametrize('spatial', [(7,), (3, 5)])
def test_standard_onnx_global_pool(tmp_path, backend, op, spatial):
    shape = [1, 3, *spatial]
    output_shape = [1, 3, *([1] * len(spatial))]
    inp = helper.make_tensor_value_info('data_in', TensorProto.FLOAT, shape)
    out = helper.make_tensor_value_info('output', TensorProto.FLOAT, output_shape)
    pool = helper.make_node(op, inputs=['data_in'], outputs=['output'], name='pool')
    model = helper.make_model(helper.make_graph([pool], 'pool_graph', [inp], [out]))
    config = config_from_onnx_model(model, granularity='name', default_precision='fixed<32,16>')
    hls = convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'hls'), hls_config=config, backend=backend, io_type='io_parallel'
    )
    assert list(hls.graph['pool'].get_output_variable().shape) == output_shape[1:]
    hls.compile()
    x = (np.arange(np.prod(shape), dtype=np.float32).reshape(shape) / 32) - 0.5
    pred = np.asarray(hls.predict(x)).reshape(-1)
    axes = tuple(range(2, len(shape)))
    expected = (x.mean(axis=axes) if op == 'GlobalAveragePool' else x.max(axis=axes)).reshape(-1)
    np.testing.assert_allclose(pred, expected, atol=0.002, rtol=0)


@pytest.mark.parametrize('backend', ['Vivado', 'Vitis'])
def test_standard_onnx_global_pool_stream_rejected(tmp_path, backend):
    inp = helper.make_tensor_value_info('data_in', TensorProto.FLOAT, [1, 3, 7])
    out = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3, 1])
    pool = helper.make_node('GlobalAveragePool', inputs=['data_in'], outputs=['output'], name='pool')
    model = helper.make_model(helper.make_graph([pool], 'pool_graph', [inp], [out]))
    config = config_from_onnx_model(model, granularity='name', default_precision='fixed<32,16>')
    with pytest.raises(NotImplementedError, match='requires io_parallel'):
        hls = convert_from_onnx_model(
            model, output_dir=str(tmp_path / 'hls'), hls_config=config, backend=backend, io_type='io_stream'
        )
        hls.write()


@pytest.mark.parametrize('backend', ['Vivado', 'Vitis'])
def test_standard_pool_followed_by_flatten(tmp_path, backend):
    from onnx import shape_inference

    inp = helper.make_tensor_value_info('data_in', TensorProto.FLOAT, [1, 3, 3, 5])
    out = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 3])
    pool = helper.make_node('GlobalAveragePool', ['data_in'], ['pool_out'], name='pool')
    flat = helper.make_node('Flatten', ['pool_out'], ['output'], axis=1, name='flatten')
    model = shape_inference.infer_shapes(
        helper.make_model(helper.make_graph([pool, flat], 'pool_flatten_graph', [inp], [out]))
    )
    config = config_from_onnx_model(model, granularity='name', default_precision='fixed<32,16>')
    hls = convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'hls'), hls_config=config, backend=backend, io_type='io_parallel'
    )
    hls.compile()
    x = (np.arange(45, dtype=np.float32).reshape(1, 3, 3, 5) / 32) - 0.5
    np.testing.assert_allclose(np.asarray(hls.predict(x)).reshape(-1), x.mean(axis=(2, 3)).reshape(-1), atol=0.002, rtol=0)
