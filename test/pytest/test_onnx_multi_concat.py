import numpy as np
import onnx
import onnxruntime as ort
import pytest
from onnx import TensorProto, helper

import hls4ml


@pytest.mark.parametrize("axis", [1, -1])
def test_multi_concat_csim_matches_onnx(tmp_path, axis):
    shapes = [[1, 2, n] if axis == -1 else [1, n, 2] for n in (1, 2, 3, 4)]
    input_names = [f"input_{i}" for i in range(4)]
    inputs = [helper.make_tensor_value_info(name, TensorProto.FLOAT, shape) for name, shape in zip(input_names, shapes)]
    output_shape = [1, 2, 10] if axis == -1 else [1, 10, 2]
    output = helper.make_tensor_value_info("output", TensorProto.FLOAT, output_shape)
    node = helper.make_node("Concat", input_names, ["output"], name="concat", axis=axis)
    model = helper.make_model(helper.make_graph([node], "multi_concat", inputs, [output]), opset_imports=[helper.make_opsetid("", 13)])
    # Limit IR version for installed onnxruntime.
    model.ir_version = 9
    rng = np.random.default_rng(42)
    values = [rng.integers(-8, 9, size=shape).astype(np.float32) / 4 for shape in shapes]
    expected = ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"]).run(None, dict(zip(input_names, values)))[0]
    config = hls4ml.utils.config_from_onnx_model(model, granularity="name", backend="Vitis", default_precision="fixed<24,12>")
    hls_model = hls4ml.converters.convert_from_onnx_model(model, hls_config=config, backend="Vitis", output_dir=str(tmp_path / f"p{axis}"))
    hls_model.compile()
    actual = hls_model.predict([np.ascontiguousarray(x) for x in values])
    np.testing.assert_allclose(np.asarray(actual).reshape(expected.shape), expected, rtol=0, atol=1e-5)
    assert len(model.graph.node) == 1 and len(model.graph.node[0].input) == 4



def test_multi_concat_generated_names_avoid_graph_names():
    from hls4ml.converters.onnx_to_hls import parse_onnx_model

    names = ["onnx_concat_0_1", "b", "c"]
    inputs = [helper.make_tensor_value_info(name, TensorProto.FLOAT, [1, 2]) for name in names]
    output = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 6])
    node = helper.make_node("Concat", names, ["y"], name="merge", axis=1)
    model = helper.make_model(helper.make_graph([node], "collision", inputs, [output]))
    layers, _, outputs = parse_onnx_model(model)
    assert len({layer["name"] for layer in layers}) == len(layers)
    assert outputs == ["merge"]
    assert layers[-1]["outputs"] == ["y"]
    assert list(model.graph.node[0].input) == names


def test_multi_concat_batch_axis_is_rejected():
    from hls4ml.converters.onnx_to_hls import parse_onnx_model

    names = ["a", "b", "c"]
    inputs = [helper.make_tensor_value_info(name, TensorProto.FLOAT, [1, 2]) for name in names]
    output = helper.make_tensor_value_info("y", TensorProto.FLOAT, [3, 2])
    node = helper.make_node("Concat", names, ["y"], name="merge", axis=0)
    model = helper.make_model(helper.make_graph([node], "batch", inputs, [output]))
    with pytest.raises(ValueError, match="batch axis"):
        parse_onnx_model(model)
