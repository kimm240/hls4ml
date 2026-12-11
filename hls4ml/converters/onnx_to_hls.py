from hls4ml.model import ModelGraph
from hls4ml.utils.dependency import requires


# ----------------------Helpers---------------------
def sanitize_layer_name(layer):
    new_name = layer['name']
    if new_name[0].isdigit():
        new_name = layer['class_name'].lower() + new_name

    layer['name'] = new_name


def replace_char_inconsitency(name):
    """
    Replace some inconsistent characters that cause issues when writing into HLS.
    """
    return name.replace('.', '_')


def get_onnx_attribute(operation, name, default=None):
    from onnx import helper

    attr = next((x for x in operation.attribute if x.name == name), None)
    if attr is None:
        value = default
    else:
        value = helper.get_attribute_value(attr)
        if isinstance(value, bytes):
            value = value.decode()
    return value


def get_global_input_shape(graph, inp):
    """Return the global input shape of the graph with name inp

    Arguments:
        graph:  the onnx graph
        inp (str):  the global input name

    Returns:
        list: The shape

    Raises:
        StopIteration:  If the global input name is not found
    """
    inp_shape = next(x.type.tensor_type.shape.dim for x in graph.input if x.name == inp)
    return list(x.dim_value for x in inp_shape)


def get_input_shape(graph, node):
    """Return the input shapes of the node in the model

    Arguments:
        graph:  the onnx graph
        node:  the onnx node for which the input is desired

    Returns:
        list of lists: The shapes of all the inputs

    Raises:
        StopIteration:  If the an input name is not found in the graph
    """
    rv = []
    for inp in node.input:
        # first try regular variables
        vals = [x for x in graph.value_info if x.name == inp]
        if not vals:
            # then try outputs (possible if an output is intermediate)
            vals = [x for x in graph.output if x.name == inp]
        if not vals:
            # then try global input.
            vals = [x for x in graph.input if x.name == inp]
        if not vals:
            raise RuntimeError(f'Could not find the shape for input {inp}')
        dim = list(d.dim_value for d in vals[0].type.tensor_type.shape.dim)
        if dim:
            rv.append(dim)
    return rv


def get_constant_value(graph, constant_name):
    tensor = next((x for x in graph.initializer if x.name == constant_name), None)
    from onnx import numpy_helper

    return numpy_helper.to_array(tensor)


def compute_pads_1d(operation, layer):
    auto_pad = get_onnx_attribute(operation, 'auto_pad', 'NOTSET')
    if auto_pad != 'NOTSET':
        if layer['in_width'] % layer['stride_width'] == 0:
            pad_along_width = max(layer['filt_width'] - layer['stride_width'], 0)
        else:
            pad_along_width = max(layer['filt_width'] - (layer['in_width'] % layer['stride_width']), 0)

        pads = [pad_along_width // 2, pad_along_width - (pad_along_width // 2)]

        if auto_pad == 'SAME_UPPER':
            pads = sorted(pads)
        elif auto_pad == 'SAME_LOWER':
            pads = sorted(pads, reverse=True)
        else:  # 'VALID' padding
            pads = [0, 0]
    else:
        pads = get_onnx_attribute(operation, 'pads', [0, 0])

    return pads


def compute_pads_2d(operation, layer):
    auto_pad = get_onnx_attribute(operation, 'auto_pad', 'NOTSET')
    if auto_pad != 'NOTSET':
        # Height
        if layer['in_height'] % layer['stride_height'] == 0:
            pad_along_height = max(layer['filt_height'] - layer['stride_height'], 0)
        else:
            pad_along_height = max(layer['filt_height'] - (layer['in_height'] % layer['stride_height']), 0)
        pad_height = [pad_along_height // 2, pad_along_height - pad_along_height // 2]

        # Width
        if layer['in_width'] % layer['stride_width'] == 0:
            pad_along_width = max(layer['filt_width'] - layer['stride_width'], 0)
        else:
            pad_along_width = max(layer['filt_width'] - (layer['in_width'] % layer['stride_width']), 0)
        pad_width = [pad_along_width // 2, pad_along_width - pad_along_width // 2]

        if auto_pad == 'SAME_UPPER':
            pads = [min(pad_height), min(pad_width), max(pad_height), max(pad_width)]
        elif auto_pad == 'SAME_LOWER':
            pads = [max(pad_height), max(pad_width), min(pad_height), min(pad_width)]
        else:  # 'VALID' padding
            pads = [0, 0, 0, 0]
    else:
        pads = get_onnx_attribute(operation, 'pads', [0, 0, 0, 0])

    return pads


# ----------------------Layer handling---------------------
layer_handlers = {}


def register_onnx_layer_handler(layer_name, handler_func):
    if layer_name in layer_handlers:
        raise Exception(f'Layer {layer_name} already registered')
    else:
        layer_handlers[layer_name] = handler_func


def get_supported_onnx_layers():
    return list(layer_handlers.keys())


def onnx_handler(*args):
    def decorator(function):
        function.handles = [arg for arg in args]
        return function

    return decorator


def get_out_layer_name(graph):
    """
    Get the output layer's name for the model.
    graph.output only returns the output's node index
    """
    output_index_list = [x.name for x in graph.output]
    return [node.name for node in graph.node if node.output[0] in output_index_list]


def parse_onnx_model(onnx_model):
    """Parses the onnx model, both for configuration building and general processing.

    Args:
        onnx_model: an ONNX model object.

    Raises:
        Exception: Raised if an unsupported operation is found in the ONNX model.

    Returns:
        layer_list (list):  The onnx layers
        input_layers (list):  The input layers
        output_layers (list):  The output layers
    """
    # ONNX node names are optional. Keep tensor names untouched and assign
    # deterministic, collision-free layer names on a copy of the input model.
    if any(not node.name for node in onnx_model.graph.node):
        from copy import deepcopy

        onnx_model = deepcopy(onnx_model)
        graph = onnx_model.graph
        occupied = {
            replace_char_inconsitency(name)
            for name in (
                [node.name for node in graph.node if node.name]
                + [value.name for value in graph.input]
                + [value.name for value in graph.initializer]
                + [name for node in graph.node for name in list(node.input) + list(node.output)]
            )
            if name
        }
        for index, node in enumerate(graph.node):
            if node.name:
                continue
            base = f'onnx_unnamed_{index}'
            name = base
            suffix = 0
            while name in occupied:
                suffix += 1
                name = f'{base}_{suffix}'
            node.name = name
            occupied.add(name)

    # This is a list of dictionaries to hold all the layer info we need to generate HLS
    layer_list = []

    # We don't infer the shapes because the qonnx package preprocessing does it.

    # Obtain list of input/output layers
    all_inputs = [x.name for x in onnx_model.graph.input]
    all_initializers = [x.name for x in onnx_model.graph.initializer]
    input_layers = [x for x in all_inputs if x not in all_initializers]
    constant_layers = all_initializers  # no need to copy it even though we change it
    output_layers = get_out_layer_name(onnx_model.graph)

    print('Output layers: ', output_layers)

    for i, inp in enumerate(input_layers):
        input_layer = {}
        input_layer['name'] = replace_char_inconsitency(inp)
        input_layer['class_name'] = 'InputLayer'
        inp_shape = get_global_input_shape(onnx_model.graph, inp)
        # We only support ONNX where the first dimension is the batch dimension.
        # Remove the batch dimension in all subsequent use
        input_layer['input_shape'] = inp_shape[1:]

        print('Input shape:', input_layer['input_shape'])
        # Clean the layer name for specific models
        sanitize_layer_name(input_layer)
        input_layers[i] = input_layer['name']

        layer_list.append(input_layer)

    for i, constant in enumerate(constant_layers):
        constant_layer = {}
        constant_layer['name'] = replace_char_inconsitency(constant)
        constant_layer['class_name'] = 'Constant'
        constant_layer['value'] = get_constant_value(onnx_model.graph, constant)

        # Clean the layer name for specific models
        sanitize_layer_name(constant_layer)
        constant_layers[i] = constant_layer['name']

        layer_list.append(constant_layer)

    # Defined supported layers and check for unsupported layer type
    skip_layers = ['Dropout', 'Identity']

    # Map inputs of skipped layers
    inputs_map = {}

    supported_layers = get_supported_onnx_layers() + skip_layers

    # Reserve both tensor and layer identifiers for intermediate concat stages.
    occupied_names = {
        replace_char_inconsitency(name)
        for name in (
            [node.name for node in onnx_model.graph.node if node.name]
            + [name for node in onnx_model.graph.node for name in list(node.input) + list(node.output)]
            + [value.name for value in onnx_model.graph.input]
            + [value.name for value in onnx_model.graph.initializer]
        )
        if name
    }

    print('Topology:')
    for node_index, node in enumerate(onnx_model.graph.node):
        if node.op_type not in supported_layers:
            raise Exception(f'ERROR: Unsupported operation type: {node.op_type}')

        # ONNX Resize with static sizes and omitted ROI/scales. The Vitis
        # nearest kernel consumes channels-last, while ONNX Resize operates
        # over the tensor as presented, so preserve the original NCHW ordering
        # with explicit transposes around a narrowly supported 2x resize.
        if node.op_type == 'Resize' and len(node.input) == 4 and not node.input[1] and not node.input[2]:
            from copy import deepcopy

            mode = get_onnx_attribute(node, 'mode', 'nearest')
            coordinate = get_onnx_attribute(node, 'coordinate_transformation_mode', 'half_pixel')
            nearest = get_onnx_attribute(node, 'nearest_mode', 'round_prefer_floor')
            if (
                (mode, coordinate, nearest) != ('nearest', 'asymmetric', 'floor')
                or get_onnx_attribute(node, 'axes') is not None
                or get_onnx_attribute(node, 'antialias', 0) != 0
                or get_onnx_attribute(node, 'keep_aspect_ratio_policy', 'stretch') != 'stretch'
            ):
                raise ValueError('Resize static sizes supports nearest/asymmetric/floor only with default axes and aspect policy')
            if not node.input[3] or not any(x.name == node.input[3] for x in onnx_model.graph.initializer):
                raise ValueError('Resize sizes must be a static initializer')
            shape_node = deepcopy(node)
            del shape_node.input[1:]
            shapes = get_input_shape(onnx_model.graph, shape_node)
            if len(shapes) != 1 or len(shapes[0]) != 4:
                raise ValueError('Resize static sizes requires one known rank-four input')
            shape = shapes[0]
            sizes = get_constant_value(onnx_model.graph, node.input[3]).tolist()
            if (
                len(sizes) != 4
                or any(dim <= 0 for dim in shape)
                or sizes != [shape[0], shape[1], 2 * shape[2], 2 * shape[3]]
                or max(shape[2:]) >= 32768
            ):
                raise ValueError('Resize static sizes supports only 2x spatial upsampling with fixed batch and channels')

            def reserve_resize_name(suffix):
                base = f'onnx_resize_{node_index}_{suffix}'
                name = base
                number = 0
                while name in occupied_names:
                    number += 1
                    name = f'{base}_{number}'
                occupied_names.add(name)
                return name

            pre = reserve_resize_name('to_channels_last')
            resize = reserve_resize_name('nearest')
            source = inputs_map.get(node.input[0], node.input[0])
            layer_list.append({'name': pre, 'class_name': 'Transpose', 'inputs': [source], 'outputs': [pre], 'perm': [1, 2, 0]})
            layer_list.append({
                'name': resize, 'class_name': 'Resize', 'inputs': [pre], 'outputs': [resize],
                'in_height': shape[2], 'in_width': shape[3], 'n_chan': shape[1],
                'out_height': sizes[2], 'out_width': sizes[3], 'data_format': 'channels_last', 'algorithm': 'nearest',
            })
            last = {'name': node.name, 'class_name': 'Transpose', 'inputs': [resize], 'outputs': list(node.output), 'perm': [2, 0, 1]}
            sanitize_layer_name(last)
            layer_list.append(last)
            continue

        # Note that at this point, input shape still contains batch dimension
        # in cases where it appears. That is not filtered out till later.
        input_shapes = get_input_shape(onnx_model.graph, node)

        if node.op_type in skip_layers:
            # Currently supported skipped layers have only one input and output
            # Skipped layers can follow each other

            # Mapping inputs
            input_name = inputs_map.get(node.input[0], node.input[0])
            output_name = node.output[0]
            inputs_map[output_name] = input_name
            continue

        input_names = [inputs_map.get(x, x) for x in node.input]

        # Concatenate is associative and the backend accepts exactly two
        # inputs. Lower a variadic ONNX Concat to an ordered binary chain.
        if node.op_type == 'Concat' and len(input_names) > 2:
            axis = get_onnx_attribute(node, 'axis')
            rank = len(input_shapes[0])
            if axis is None or not -rank <= axis < rank:
                raise ValueError(f'Invalid Concat axis {axis} for rank {rank}')
            if axis % rank == 0:
                raise ValueError('Concatenation along the ONNX batch axis is not supported')
            previous = input_names[0]
            for index in range(1, len(input_names)):
                layer = layer_handlers[node.op_type](
                    node, [previous, input_names[index]], [input_shapes[0], input_shapes[index]], onnx_model.graph
                )
                if index < len(input_names) - 1:
                    base = f'onnx_concat_{node_index}_{index}'
                    name = base
                    suffix = 0
                    while name in occupied_names:
                        suffix += 1
                        name = f'{base}_{suffix}'
                    occupied_names.add(name)
                    layer['name'] = name
                    layer['outputs'] = [name]
                    previous = name
                sanitize_layer_name(layer)
                print(f'Layer name: {layer["name"]}, layer type: {layer["class_name"]}')
                layer_list.append(layer)
            continue

        # Process the layer
        layer = layer_handlers[node.op_type](node, input_names, input_shapes, onnx_model.graph)

        sanitize_layer_name(layer)
        print(f'Layer name: {layer["name"]}, layer type: {layer["class_name"]}, current shape: {input_shapes}')
        layer_list.append(layer)

    return layer_list, input_layers, output_layers


@requires('onnx')
def onnx_to_hls(config):
    """Convert onnx model to hls model from configuration.

    Args:
        config (dict): ONNX configuration from yaml file or passed through API.

    Raises:
        Exception: Raised if an unsupported operation is found in the ONNX model.

    Returns:
        ModelGraph: hls4ml model object
    """

    # Extract model architecture
    print('Interpreting Model ...')

    import onnx

    onnx_model = onnx.load(config['OnnxModel']) if isinstance(config['OnnxModel'], str) else config['OnnxModel']

    layer_list, input_layers, output_layers = parse_onnx_model(onnx_model)

    #################
    # Generate HLS
    #################

    print('Creating HLS model')
    hls_model = ModelGraph.from_layer_list(config, layer_list, input_layers, output_layers)
    return hls_model
