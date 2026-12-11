import onnx
from onnx import TensorProto, helper

from hls4ml.converters.onnx_to_hls import parse_onnx_model


def make_model(nodes, inputs, outputs, value_info=()):
    graph = helper.make_graph(nodes, "unnamed", inputs, outputs, value_info=value_info)
    return helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)])


def test_unnamed_node_output_and_no_input_mutation():
    x = helper.make_tensor_value_info("x", TensorProto.FLOAT, [1, 4])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 4])
    model = make_model([helper.make_node("Relu", ["x"], ["y"])], [x], [y])
    layers, inputs, outputs = parse_onnx_model(model)
    assert model.graph.node[0].name == ""
    assert len(outputs) == 1
    assert outputs[0] == layers[-1]["name"]
    assert layers[-1]["inputs"] == inputs
    assert layers[-1]["outputs"] == ["y"]


def test_generated_name_avoids_existing_node_and_input_names():
    x = helper.make_tensor_value_info("onnx_unnamed_0", TensorProto.FLOAT, [1, 4])
    v = helper.make_tensor_value_info("intermediate", TensorProto.FLOAT, [1, 4])
    y = helper.make_tensor_value_info("y", TensorProto.FLOAT, [1, 4])
    nodes = [
        helper.make_node("Relu", ["onnx_unnamed_0"], ["intermediate"]),
        helper.make_node("Relu", ["intermediate"], ["y"], name="onnx_unnamed_0_1"),
    ]
    layers, _, outputs = parse_onnx_model(make_model(nodes, [x], [y], [v]))
    names = [layer["name"] for layer in layers]
    assert len(names) == len(set(names))
    assert outputs == ["onnx_unnamed_0_1"]
