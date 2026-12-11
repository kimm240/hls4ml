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
