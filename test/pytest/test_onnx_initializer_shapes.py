import numpy as np
import pytest
from onnx import TensorProto, helper, numpy_helper

from hls4ml.converters.onnx_to_hls import get_input_shape


def test_initializer_shapes_without_value_info():
    node = helper.make_node("Conv", ["images", "weights", "bias"], ["output"])
    graph = helper.make_graph(
        [node], "initializer_shape",
        [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 2, 8, 8])],
        [helper.make_tensor_value_info("output", TensorProto.FLOAT, [1, 3, 6, 6])],
        [numpy_helper.from_array(np.ones((3, 2, 3, 3), dtype=np.float32), "weights"),
         numpy_helper.from_array(np.ones((3,), dtype=np.float32), "bias")],
    )
    assert get_input_shape(graph, node) == [[1, 2, 8, 8], [3, 2, 3, 3], [3]]


def test_initializer_scalar_preserves_existing_empty_shape_behavior():
    node = helper.make_node("Add", ["images", "scalar"], ["output"])
    graph = helper.make_graph(
        [node], "scalar_initializer",
        [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 2])],
        [helper.make_tensor_value_info("output", TensorProto.FLOAT, [1, 2])],
        [numpy_helper.from_array(np.array(2.0, dtype=np.float32), "scalar")],
    )
    assert get_input_shape(graph, node) == [[1, 2]]


def test_missing_input_still_reports_error():
    node = helper.make_node("Add", ["images", "missing"], ["output"])
    graph = helper.make_graph(
        [node], "missing_input",
        [helper.make_tensor_value_info("images", TensorProto.FLOAT, [1, 2])],
        [helper.make_tensor_value_info("output", TensorProto.FLOAT, [1, 2])],
    )
    with pytest.raises(RuntimeError, match="Could not find the shape for input missing"):
        get_input_shape(graph, node)
