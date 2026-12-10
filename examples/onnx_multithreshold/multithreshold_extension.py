from pathlib import Path
import numpy as np
from onnx import numpy_helper
import hls4ml
from hls4ml.backends.template import FunctionCallTemplate, LayerConfigTemplate
from hls4ml.converters.onnx_to_hls import get_onnx_attribute
from hls4ml.model.attributes import Attribute, TypeAttribute, WeightAttribute
from hls4ml.model.types import IntegerPrecisionType


class MultiThreshold(hls4ml.model.layers.Layer):
    _expected_attributes = [Attribute('channels'), Attribute('spatial'), Attribute('threshold_channels'),
                            Attribute('steps'), Attribute('out_bias'), WeightAttribute('threshold'), TypeAttribute('threshold')]

    def initialize(self):
        self.add_output_variable(self.get_input_variable().shape)
        self.add_weights_variable(name='threshold', var_name='th{index}', data=self.get_attr('threshold_data'))


def parse_multithreshold(node, input_names, input_shapes, graph):
    if node.domain not in ('qonnx.custom_op.general', 'finn.custom_op.general'):
        raise NotImplementedError('MultiThreshold domain unsupported')
    shape = input_shapes[0]
    if len(shape) < 3 or shape[0] != 1 or any(int(x) <= 0 for x in shape):
        raise ValueError('MultiThreshold requires static batch-one channels-first input')
    initializers = {v.name: v for v in graph.initializer}
    if len(node.input) != 2 or node.input[1] not in initializers:
        raise NotImplementedError('MultiThreshold requires constant thresholds')
    thresholds = numpy_helper.to_array(initializers[node.input[1]])
    channels, spatial = int(shape[1]), int(np.prod(shape[2:]))
    bias = float(get_onnx_attribute(node, 'out_bias', 0.0))
    scale = float(get_onnx_attribute(node, 'out_scale', 1.0))
    out_dtype = get_onnx_attribute(node, 'out_dtype', '')
    if thresholds.ndim != 2 or thresholds.shape[0] not in (1, channels) or thresholds.shape[1] == 0:
        raise ValueError('MultiThreshold threshold shape unsupported')
    if not np.isfinite(thresholds).all() or not np.all(np.diff(thresholds, axis=1) >= 0):
        raise ValueError('MultiThreshold thresholds must be finite and sorted')
    if not np.equal(thresholds, np.rint(thresholds)).all() or np.any(thresholds < -(2**31)) or np.any(thresholds >= 2**31):
        raise NotImplementedError('MultiThreshold requires signed 32-bit integer thresholds')
    if scale != 1.0 or not np.isfinite(bias) or not bias.is_integer():
        raise NotImplementedError('MultiThreshold requires unit scale and integral bias')
    bounds = {'INT8': (-128, 127), 'UINT8': (0, 255)}
    if out_dtype not in bounds or bias < bounds[out_dtype][0] or bias + thresholds.shape[1] > bounds[out_dtype][1]:
        raise NotImplementedError('MultiThreshold output range or dtype unsupported')
    return dict(name=node.name, class_name='MultiThreshold', inputs=[input_names[0]], outputs=list(node.output),
                channels=channels, spatial=spatial, threshold_channels=int(thresholds.shape[0]),
                steps=int(thresholds.shape[1]), out_bias=int(bias), threshold_data=thresholds)


class Config(LayerConfigTemplate):
    def __init__(self):
        super().__init__(MultiThreshold)
        self.template = ('struct config{index} : nnet::multithreshold_config {{ '
                         'static const unsigned channels={channels}, spatial={spatial}, '
                         'threshold_channels={threshold_channels}, steps={steps}; '
                         'static const int out_bias={out_bias}; typedef {threshold_t.name} threshold_t; }};\n')
    def format(self, node):
        return self.template.format(**self._default_config_params(node))


class Function(FunctionCallTemplate):
    def __init__(self):
        super().__init__(MultiThreshold, include_header=['nnet_utils/nnet_multithreshold.h'])
        self.template = 'nnet::multithreshold<{input_t}, {output_t}, {config}>({input}, {output}, {threshold});'
    def format(self, node):
        if node.model.config.get_config_value('IOType') != 'io_parallel':
            raise NotImplementedError('MultiThreshold requires io_parallel')
        threshold_precision = node.get_weights('threshold').type.precision
        output_precision = node.get_output_variable().type.precision
        if not isinstance(threshold_precision, IntegerPrecisionType) or not threshold_precision.signed or threshold_precision.width < 32:
            raise NotImplementedError('MultiThreshold requires signed integer thresholds of at least 32 bits')
        if not isinstance(output_precision, IntegerPrecisionType) or not output_precision.signed or output_precision.width < 9:
            raise NotImplementedError('MultiThreshold requires signed integer outputs of at least 9 bits')
        p = self._default_function_params(node)
        p['threshold'] = node.get_weights('threshold').name
        return self.template.format(**p)


def register(backend_name='Vitis'):
    hls4ml.converters.register_onnx_layer_handler('MultiThreshold', parse_multithreshold)
    hls4ml.model.layers.register_layer('MultiThreshold', MultiThreshold)
    backend = hls4ml.backends.get_backend(backend_name)
    backend.register_template(Config)
    backend.register_template(Function)
    backend.register_source(str(Path(__file__).with_name('nnet_multithreshold.h')), 'nnet_utils')
