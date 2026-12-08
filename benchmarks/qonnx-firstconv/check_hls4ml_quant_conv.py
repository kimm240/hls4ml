import sys,time
sys.path.append('/home/user/onnx-hls4ml-study/.venv/lib/python3.10/site-packages')
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.channels_last import ConvertToChannelsLastAndClean
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.fold_constants import FoldConstants
from qonnx.transformation.general import GiveUniqueNodeNames
import hls4ml
root='/home/user/ai-toolchain-benchmark-20261208/rf/'
original=ModelWrapper(root+'finn/first_conv_qonnx.onnx').transform(InferShapes())
m=ModelWrapper(root+'finn/first_conv_qonnx.onnx').transform(InferShapes()).transform(ConvertToChannelsLastAndClean(make_input_channels_last=True)).transform(InferShapes()).transform(FoldConstants()).transform(GiveUniqueNodeNames())
cfg=hls4ml.utils.config_from_onnx_model(m,granularity='name',backend='Vitis',default_precision='fixed<16,6>',default_reuse_factor=64)
h=hls4ml.converters.convert_from_onnx_model(m,output_dir=root+'hls4ml/qonnx_firstconv_check',project_name='firstconv',backend='Vitis',hls_config=cfg,part='xc7z020clg400-1',clock_period=10)
t=time.monotonic();h.compile();print('COMPILE_SECONDS',time.monotonic()-t,flush=True)
x=np.load(root+'heldout220.npz')['x'];errors=[]
for idx in range(10):
 a=x[idx:idx+1,:,None,:].astype(np.float32);z=np.ascontiguousarray(a.transpose(0,2,3,1));gold=execute_onnx(original,{original.graph.input[0].name:a})[original.graph.output[0].name]
 actual=h.predict(z);actual=np.asarray(actual).reshape(gold.shape)
 err=np.max(np.abs(actual-gold));errors.append(float(err));print('SAMPLE',idx,'ERR',err,'SHAPES',gold.shape,actual.shape,flush=True)
print('RESULT_MAX_ABS',max(errors),flush=True)
