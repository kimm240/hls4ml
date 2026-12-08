import pytest

onnx = pytest.importorskip('onnx')
from onnx import helper
from hls4ml.converters.onnx.pooling import parse_reduce_mean_layer


def test_spatial_mean_maps_to_global_pooling():
    node = helper.make_node('ReduceMean', ['x'], ['y'], name='mean', axes=[1], keepdims=0)
    layer = parse_reduce_mean_layer(node, ['x'], [[1, 128, 8]], None)
    assert layer['class_name'] == 'GlobalAveragePooling1D'
    assert layer['n_in'] == 128
    assert layer['n_filt'] == 8
    assert not layer['keepdims']


def test_reduce_mean_non_spatial_axis_is_rejected():
    node = helper.make_node('ReduceMean', ['x'], ['y'], name='mean', axes=[2], keepdims=0)
    with pytest.raises(NotImplementedError):
        parse_reduce_mean_layer(node, ['x'], [[1, 128, 8]], None)


def test_reduce_mean_out_of_range_axis_is_rejected():
    node = helper.make_node('ReduceMean', ['x'], ['y'], name='mean', axes=[4])
    with pytest.raises(ValueError):
        parse_reduce_mean_layer(node, ['x'], [[1, 128, 8]], None)


def test_negative_spatial_axis_and_keepdims():
    node = helper.make_node('ReduceMean', ['x'], ['y'], name='mean', axes=[-2], keepdims=1)
    layer = parse_reduce_mean_layer(node, ['x'], [[1, 128, 8]], None)
    assert layer['keepdims']
    assert layer['n_in'] == 128 and layer['n_filt'] == 8


def test_runtime_axes_are_rejected():
    node = helper.make_node('ReduceMean', ['x', 'axes'], ['y'], name='mean')
    with pytest.raises(NotImplementedError):
        parse_reduce_mean_layer(node, ['x', 'axes'], [[1, 128, 8], [1]], None)
