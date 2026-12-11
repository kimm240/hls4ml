import os
import subprocess
import sys

import numpy as np
import pytest
from onnx import TensorProto, helper

import hls4ml


def simulate(output_dir, kernel, stride, pad):
    shape = [1, 4, 5, 3]
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, shape)
    out_shape = [1, (shape[1] + 2 * pad - kernel) // stride + 1, (shape[2] + 2 * pad - kernel) // stride + 1, shape[3]]
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, out_shape)
    node = helper.make_node(
        "MaxPool", ["x"], ["y"], name="pool", domain="qonnx.custom_op.channels_last",
        kernel_shape=[kernel, kernel], strides=[stride, stride], pads=[pad, pad, pad, pad],
    )
    model = helper.make_model(helper.make_graph([node], "pool", [x], [y]),
                              opset_imports=[helper.make_opsetid("", 13),
                                             helper.make_opsetid("qonnx.custom_op.channels_last", 1)])
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity="name", backend="Vitis", default_precision="fixed<24,12>")
    hls = hls4ml.converters.convert_from_onnx_model(model, hls_config=cfg, backend="Vitis",
                                                    io_type="io_stream", output_dir=output_dir)
    hls.compile()
    rng = np.random.default_rng(8)
    for k in range(2):
        values = (rng.integers(-32, 0 if k == 0 else 16, size=shape).astype(np.float32) / 4)
        padded = np.pad(values, ((0, 0), (pad, pad), (pad, pad), (0, 0)), constant_values=-np.inf)
        expected = np.empty(out_shape, dtype=np.float32)
        for row in range(out_shape[1]):
            for col in range(out_shape[2]):
                r, c = row * stride, col * stride
                expected[:, row, col, :] = padded[:, r:r + kernel, c:c + kernel, :].max(axis=(1, 2))
        actual = np.asarray(hls.predict(np.ascontiguousarray(values))).reshape(out_shape)
        np.testing.assert_array_equal(actual, expected)


@pytest.mark.parametrize("kernel,stride,pad", [(3, 1, 1), (5, 1, 2), (3, 2, 1), (2, 2, 0)])
def test_stream_maxpool_overlapping_negative_edges_twice(tmp_path, kernel, stride, pad):
    proc = subprocess.run([sys.executable, __file__, "--child", str(tmp_path / "project"), str(kernel), str(stride), str(pad)],
                          env=os.environ.copy(), capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stdout[-4000:] + proc.stderr[-4000:]


def test_nonunit_onnx_pool_dilation_rejected():
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 5, 5, 3])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 1, 1, 3])
    node = helper.make_node("MaxPool", ["x"], ["y"], name="pool",
                            domain="qonnx.custom_op.channels_last", kernel_shape=[3, 3],
                            strides=[1, 1], pads=[0, 0, 0, 0], dilations=[2, 2])
    model = helper.make_model(helper.make_graph([node], "pool", [x], [y]))
    with pytest.raises(ValueError, match="non-unit dilation"):
        hls4ml.utils.config_from_onnx_model(model, granularity="name", backend="Vitis")


if __name__ == "__main__" and len(sys.argv) == 6 and sys.argv[1] == "--child":
    simulate(sys.argv[2], *map(int, sys.argv[3:]))
