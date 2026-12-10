from pathlib import Path

import numpy as np
from onnx import numpy_helper

import hls4ml
from hls4ml.backends.template import FunctionCallTemplate, LayerConfigTemplate
from hls4ml.converters.onnx_to_hls import get_onnx_attribute
from hls4ml.model.attributes import Attribute, TypeAttribute, WeightAttribute


class InstanceNormalization(hls4ml.model.layers.Layer):
    _expected_attributes = [
        Attribute('channels'),
        Attribute('spatial'),
        Attribute('epsilon', value_type=float),
        WeightAttribute('scale'),
        WeightAttribute('bias'),
        TypeAttribute('scale'),
        TypeAttribute('bias'),
    ]

    def initialize(self):
        self.add_output_variable(self.get_input_variable().shape)
        self.add_weights_variable(name='scale', var_name='s{index}', data=self.get_attr('gamma_data'))
        self.add_weights_variable(name='bias', var_name='b{index}', data=self.get_attr('beta_data'))


def parse_instance(node, input_names, input_shapes, graph):
    if node.domain not in ('', 'ai.onnx'):
        raise NotImplementedError('InstanceNormalization supports standard ONNX domain only')
    shape = input_shapes[0]
    if len(shape) < 3 or shape[0] != 1 or any(int(x) <= 0 for x in shape):
        raise ValueError('InstanceNormalization requires static batch-one NCHW input')
    initializers = {v.name: v for v in graph.initializer}
    if len(node.input) != 3 or node.input[1] not in initializers or node.input[2] not in initializers:
        raise NotImplementedError('InstanceNormalization requires constant scale and bias')
    gamma = numpy_helper.to_array(initializers[node.input[1]])
    beta = numpy_helper.to_array(initializers[node.input[2]])
    c = int(shape[1])
    spatial = int(np.prod(shape[2:]))
    eps = float(get_onnx_attribute(node, 'epsilon', 1e-5))
    if gamma.shape != (c,) or beta.shape != (c,) or not np.isfinite(eps) or eps <= 0:
        raise ValueError('Invalid normalization parameters')
    return {
        'name': node.name,
        'class_name': 'InstanceNormalization',
        'inputs': [input_names[0]],
        'outputs': list(node.output),
        'channels': c,
        'spatial': spatial,
        'epsilon': eps,
        'gamma_data': gamma,
        'beta_data': beta,
    }


class Config(LayerConfigTemplate):
    def __init__(self):
        super().__init__(InstanceNormalization)
        self.template = (
            'struct config{index} : nnet::instance_norm_config {{ '
            'static const unsigned channels={channels}; static const unsigned spatial={spatial}; '
            'static constexpr float epsilon={epsilon}f; typedef {scale_t.name} scale_t; '
            'typedef {bias_t.name} bias_t; }};\n'
        )

    def format(self, node):
        return self.template.format(**self._default_config_params(node))


class Function(FunctionCallTemplate):
    def __init__(self):
        super().__init__(InstanceNormalization, include_header=['nnet_utils/nnet_instance_norm.h'])
        self.template = 'nnet::instance_norm<{input_t}, {output_t}, {config}>({input}, {output}, {scale}, {bias});'

    def format(self, node):
        if node.model.config.get_config_value('IOType') != 'io_parallel':
            raise NotImplementedError('InstanceNormalization requires io_parallel')
        p = self._default_function_params(node)
        p['scale'] = node.get_weights('scale').name
        p['bias'] = node.get_weights('bias').name
        return self.template.format(**p)


_registered_backends = set()
_registered_frontend = False


def register(backend_name):
    global _registered_frontend
    if not _registered_frontend:
        hls4ml.converters.register_onnx_layer_handler('InstanceNormalization', parse_instance)
        hls4ml.model.layers.register_layer('InstanceNormalization', InstanceNormalization)
        _registered_frontend = True
    if backend_name in _registered_backends:
        return
    b = hls4ml.backends.get_backend(backend_name)
    b.register_template(Config)
    b.register_template(Function)
    b.register_source(str(Path(__file__).with_name('nnet_instance_norm.h')), 'nnet_utils')
    _registered_backends.add(backend_name)
