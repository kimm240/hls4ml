import numpy as np
import onnx
import onnxruntime as ort
import pytest
from onnx import TensorProto, helper, numpy_helper

import hls4ml


def make_resize(mode="nearest", coordinate="asymmetric", nearest="floor", out_shape=(1, 3, 4, 6)):
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 3, 2, 3])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, list(out_shape))
    sizes = numpy_helper.from_array(np.array(out_shape, dtype=np.int64), name="sizes")
    node = helper.make_node("Resize", ["x", "", "", "sizes"], ["y"], name="resize",
                            mode=mode, coordinate_transformation_mode=coordinate, nearest_mode=nearest)
    model = helper.make_model(helper.make_graph([node], "resize_model", [x], [y], [sizes]),
                              opset_imports=[helper.make_opsetid("", 13)])
    model.ir_version = 9
    return model


@pytest.mark.parametrize("io_type", ["io_parallel", "io_stream"])
def test_static_sizes_nearest_nchw_csim(tmp_path, io_type):
    model = make_resize()
    values = (np.arange(18, dtype=np.float32).reshape(1, 3, 2, 3) - 9) / 4
    expected = ort.InferenceSession(model.SerializeToString(), providers=["CPUExecutionProvider"]).run(None, {"x": values})[0]
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity="name", backend="Vitis", default_precision="fixed<24,12>")
    hls_model = hls4ml.converters.convert_from_onnx_model(model, hls_config=cfg, backend="Vitis", io_type=io_type, output_dir=str(tmp_path / "project"))
    hls_model.compile()
    actual = hls_model.predict(np.ascontiguousarray(values))
    np.testing.assert_allclose(np.asarray(actual).reshape(expected.shape), expected, rtol=0, atol=1e-5)
    assert list(model.graph.node[0].input) == ["x", "", "", "sizes"]


@pytest.mark.parametrize("kwargs", [
    {"mode": "linear"},
    {"coordinate": "half_pixel"},
    {"nearest": "round_prefer_floor"},
    {"out_shape": (1, 3, 5, 6)},
    {"out_shape": (1, 4, 4, 6)},
])
def test_unsupported_resize_is_explicitly_rejected(kwargs):
    with pytest.raises(ValueError, match="Resize"):
        hls4ml.utils.config_from_onnx_model(make_resize(**kwargs), granularity="name", backend="Vitis")
