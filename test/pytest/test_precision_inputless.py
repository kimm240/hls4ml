from types import SimpleNamespace
from unittest.mock import Mock

from hls4ml.model.optimizer.passes.infer_precision import InferPrecisionTypes
from hls4ml.model.types import FixedPrecisionType, UnspecifiedPrecisionType


def test_inputless_constant_auto_precision_can_be_inferred():
    node = SimpleNamespace(inputs=[], types={'result_t': SimpleNamespace(precision=UnspecifiedPrecisionType())})
    assert InferPrecisionTypes().match(node)


def test_inputless_constant_with_known_precision_needs_no_inference():
    node = SimpleNamespace(inputs=[], types={'result_t': SimpleNamespace(precision=FixedPrecisionType(16, 6))})
    assert not InferPrecisionTypes().match(node)


def test_unspecified_input_still_defers_inference():
    var = SimpleNamespace(type=UnspecifiedPrecisionType())
    node = SimpleNamespace(
        inputs=['input'],
        types={'result_t': SimpleNamespace(precision=UnspecifiedPrecisionType())},
        get_input_variable=Mock(return_value=var),
    )
    assert not InferPrecisionTypes().match(node)


def test_onnx_inputless_constant_converts_and_predicts(tmp_path):
    import numpy as np
    import pytest

    pytest.importorskip('onnx')
    pytest.importorskip('qonnx')
    from onnx import TensorProto, helper, numpy_helper
    from qonnx.core.modelwrapper import ModelWrapper

    import hls4ml

    x = helper.make_tensor_value_info('data', TensorProto.FLOAT, [1, 4])
    y = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 4])
    bias = numpy_helper.from_array(np.array([0.5, 0.25, 0.125, 0.0], dtype=np.float32), 'bias')
    add = helper.make_node('Add', ['data', 'bias'], ['output'], name='add')
    model = ModelWrapper(helper.make_model(helper.make_graph([add], 'inputless_constant', [x], [y], [bias])))
    config = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
    hls_model = hls4ml.converters.convert_from_onnx_model(
        model, output_dir=str(tmp_path / 'constant'), project_name='constant_test', backend='Vitis', hls_config=config
    )
    hls_model.compile()
    actual = hls_model.predict(np.ones((1, 4), dtype=np.float32))
    np.testing.assert_allclose(actual.reshape(-1), np.array([1.5, 1.25, 1.125, 1.0]), atol=0.01, rtol=0)
