from hls4ml.model.layers import Constant

# Same inputless-constant compatibility workaround used by the original
# EuroSAT conversion. This isolates name handling from that separate error.
Constant.get_input_variable = lambda self, input_name=None: None
