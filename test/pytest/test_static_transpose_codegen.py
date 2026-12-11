import itertools
import numpy as np
import pytest
from hls4ml.backends.vivado.passes.reshaping_templates import _static_transpose_indices, _static_transpose_enabled

@pytest.mark.parametrize('shape',[(2,3),(2,3,4),(2,1,3,2)])
def test_static_indices_match_numpy_for_every_permutation(shape):
    x=np.arange(np.prod(shape)).reshape(shape)
    for perm in itertools.permutations(range(len(shape))):
        idx=_static_transpose_indices(shape,perm)
        assert np.array_equal(x.ravel()[idx],x.transpose(perm).ravel())

@pytest.mark.parametrize('shape,perm',[((),()),((2,0),(0,1)),((2,3),(0,0)),((2,3),(0,2)),((257,256),(0,1))])
def test_reject_invalid_or_too_large(shape,perm):
    with pytest.raises(ValueError): _static_transpose_indices(shape,perm)

class FakeConfig:
    def __init__(self,settings,io):self.settings=settings;self.io=io
    def get_layer_config(self,node):return self.settings
    def get_config_value(self,key):return self.io if key=='IOType' else None
class FakeNode:
    def __init__(self,settings,io):self.model=type('M',(),{'config':FakeConfig(settings,io)})()

def test_opt_in_and_io_contract():
    assert not _static_transpose_enabled(FakeNode({},'io_parallel'))
    assert _static_transpose_enabled(FakeNode({'StaticTranspose':True},'io_parallel'))
    with pytest.raises(ValueError):_static_transpose_enabled(FakeNode({'StaticTranspose':True},'io_stream'))
    with pytest.raises(ValueError):_static_transpose_enabled(FakeNode({'StaticTranspose':'false'},'io_parallel'))


@pytest.mark.parametrize('backend', ['Vivado', 'Vitis'])
@pytest.mark.parametrize('use_static', [False, True])
def test_onnx_transpose_codegen_and_prediction(tmp_path, backend, use_static):
    import os
    onnx = pytest.importorskip('onnx')
    from onnx import TensorProto, helper
    import hls4ml

    x = helper.make_tensor_value_info('x_input', TensorProto.FLOAT, [1, 2, 3, 4])
    y = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 4, 2, 3])
    node = helper.make_node('Transpose', ['x_input'], ['output'], name='permute', perm=[0, 3, 1, 2])
    model = helper.make_model(
        helper.make_graph([node], 'transpose_test', [x], [y]),
        opset_imports=[helper.make_opsetid('', 13)],
    )
    model.ir_version = 8
    cfg = hls4ml.utils.config_from_onnx_model(
        model, granularity='name', backend=backend, default_precision='fixed<16,8>'
    )
    if use_static:
        cfg['LayerName']['permute']['StaticTranspose'] = True
    hls_model = hls4ml.converters.convert_from_onnx_model(
        model, output_dir=str(tmp_path), project_name='transpose_test', backend=backend,
        hls_config=cfg, part='xc7z020clg400-1', clock_period=40, io_type='io_parallel',
    )
    hls_model.write()
    cpp = (tmp_path / 'firmware/transpose_test.cpp').read_text()
    params = (tmp_path / 'firmware/parameters.h').read_text()
    assert ('static_transpose_config' in cpp) == use_static
    assert ('void static_transpose_config' in params) == use_static
    if not os.environ.get('XILINX_HLS'):
        pytest.skip('Xilinx HLS headers are needed for host compilation')
    hls_model.compile()
    a = np.arange(24, dtype=np.float32).reshape(1, 2, 3, 4) - 12
    actual = hls_model.predict(a).reshape(1, 4, 2, 3)
    np.testing.assert_array_equal(actual, a.transpose(0, 3, 1, 2))


@pytest.mark.parametrize(
    'io_type,setting,error',
    [('io_stream', True, 'requires io_parallel'), ('io_parallel', 'false', 'must be a boolean')],
)
def test_onnx_rejects_unsupported_static_transpose_configuration(tmp_path, io_type, setting, error):
    onnx = pytest.importorskip('onnx')
    from onnx import TensorProto, helper
    import hls4ml

    x = helper.make_tensor_value_info('x_input', TensorProto.FLOAT, [1, 2, 3, 4])
    y = helper.make_tensor_value_info('output', TensorProto.FLOAT, [1, 4, 2, 3])
    node = helper.make_node('Transpose', ['x_input'], ['output'], name='permute', perm=[0, 3, 1, 2])
    model = helper.make_model(
        helper.make_graph([node], 'transpose_test', [x], [y]),
        opset_imports=[helper.make_opsetid('', 13)],
    )
    model.ir_version = 8
    cfg = hls4ml.utils.config_from_onnx_model(model, granularity='name', backend='Vitis')
    cfg['LayerName']['permute']['StaticTranspose'] = setting
    with pytest.raises(ValueError, match=error):
        hls_model = hls4ml.converters.convert_from_onnx_model(
            model, output_dir=str(tmp_path), project_name='transpose_test', backend='Vitis',
            hls_config=cfg, part='xc7z020clg400-1', clock_period=40, io_type=io_type,
        )
        hls_model.write()
