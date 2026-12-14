from types import SimpleNamespace

from hls4ml.backends.fpga.passes.repack_stream import ReshapeStream
from hls4ml.model.layers import Reshape


def test_stream_repack_uses_output_variable_when_names_differ(monkeypatch):
    node = object.__new__(Reshape)
    node.name = "reshape_layer"
    node.inputs = ["source_tensor"]
    node.outputs = ["different_output_tensor"]
    original_type = object()
    original_variable = SimpleNamespace(type=original_type)
    replacement_variable = SimpleNamespace(type=object())
    replacement = SimpleNamespace(
        name="repack_reshape_layer",
        attributes={"repack_reshape_layer": replacement_variable},
        get_output_variable=lambda: replacement_variable,
    )
    seen = {}
    model = SimpleNamespace(
        config=SimpleNamespace(get_config_value=lambda key: "io_stream"),
        make_node=lambda layer_type, name, attrs, inputs: replacement,
        replace_node=lambda old, new: seen.update(old=old, new=new),
    )
    monkeypatch.setattr(Reshape, "get_attr", lambda self, key: [2, 3])
    monkeypatch.setattr(Reshape, "get_output_variable", lambda self: original_variable)
    assert ReshapeStream().transform(model, node) is True
    assert replacement_variable.type is original_type
    assert seen == {"old": node, "new": replacement}
