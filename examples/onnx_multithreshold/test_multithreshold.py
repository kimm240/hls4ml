"""Experimental MultiThreshold regression tests; requires hls4ml and ONNX."""
import numpy as np
import pytest
from onnx import TensorProto, helper, numpy_helper
import hls4ml
from multithreshold_extension import parse_multithreshold, register

register()


def model_and_node(th=None, **attrs):
    if th is None:
        th = np.array([[-3, -1, -1, 3], [-4, 0, 2, 2]], dtype=np.float32)
    defaults = dict(out_scale=1.0, out_bias=-2.0, out_dtype='INT8')
    defaults.update(attrs)
    x = helper.make_tensor_value_info('data', TensorProto.FLOAT, [1, 2, 4])
    y = helper.make_tensor_value_info('result', TensorProto.FLOAT, [1, 2, 4])
    node = helper.make_node('MultiThreshold', ['data', 'thresholds'], ['result'], name='mt',
                            domain='qonnx.custom_op.general', **defaults)
    tinfo = helper.make_tensor_value_info('thresholds', TensorProto.FLOAT, list(th.shape))
    graph = helper.make_graph([node], 'test', [x], [y], [numpy_helper.from_array(th, 'thresholds')], value_info=[tinfo])
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid('', 13),
        helper.make_opsetid('qonnx.custom_op.general', 1)])
    return model, node


@pytest.mark.parametrize('kwargs', [
    {'out_scale': 0.5}, {'out_dtype': 'INT4'}, {'out_bias': 126.0},
    {'th': np.array([[0., -1.]], dtype=np.float32)},
    {'th': np.array([[0.5, 1.]], dtype=np.float32)},
])
def test_rejects_unsupported_inputs(kwargs):
    model, node = model_and_node(**kwargs)
    with pytest.raises((ValueError, NotImplementedError)):
        parse_multithreshold(node, ['data'], [[1, 2, 4]], model.graph)


def test_boundary_and_duplicate_thresholds(tmp_path):
    model, _ = model_and_node()
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis', default_precision='int<32>')
    h = hls4ml.converters.convert_from_onnx_model(model, output_dir=str(tmp_path/'hls'),
        project_name='mt', backend='Vitis', hls_config=cfg, io_type='io_parallel')
    h.compile()
    x = np.array([[[-4, -1, 0, 5], [-4, -1, 2, 4]]], dtype=np.float32)
    th = np.array([[-3, -1, -1, 3], [-4, 0, 2, 2]])
    expected = (x[:, :, :, None] >= th[None, :, None, :]).sum(axis=-1) - 2
    np.testing.assert_array_equal(np.asarray(h.predict(x)).reshape(expected.shape), expected)


def test_rejects_insufficient_precision(tmp_path):
    model, _ = model_and_node()
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis', default_precision='int<8>')
    with pytest.raises(NotImplementedError, match='at least 32 bits'):
        h = hls4ml.converters.convert_from_onnx_model(model, output_dir=str(tmp_path/'narrow'),
            project_name='mt', backend='Vitis', hls_config=cfg, io_type='io_parallel')
        h.write()
