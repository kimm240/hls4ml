from pathlib import Path
import numpy as np,onnx,hls4ml
from onnx import helper,TensorProto
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf/static_transpose_compiler_small_retry2_20261211');root.mkdir(exist_ok=False)
x=helper.make_tensor_value_info('x_input',TensorProto.FLOAT,[1,2,3,4]);y=helper.make_tensor_value_info('output',TensorProto.FLOAT,[1,4,2,3])
n=helper.make_node('Transpose',['x_input'],['output'],name='permute',perm=[0,3,1,2]);m=helper.make_model(helper.make_graph([n],'transpose_test',[x],[y]),opset_imports=[helper.make_opsetid('',13)]);m.ir_version=8
for use in [False,True]:
 out=root/('static' if use else 'default');cfg=hls4ml.utils.config_from_onnx_model(m,granularity='name',backend='Vitis',default_precision='fixed<16,8>')
 print('LAYER_NAMES',list(cfg['LayerName']),flush=True)
 if use: cfg['LayerName']['permute']['StaticTranspose']=True
 h=hls4ml.converters.convert_from_onnx_model(m,output_dir=str(out),project_name='transpose_test',backend='Vitis',hls_config=cfg,part='xc7z020clg400-1',clock_period=40,io_type='io_parallel')
 h.write();cpp=(out/'firmware/transpose_test.cpp').read_text();par=(out/'firmware/parameters.h').read_text()
 assert ('static_transpose_config' in cpp)==use
 assert ('void static_transpose_config' in par)==use
 h.compile();a=np.arange(24,dtype=np.float32).reshape(1,2,3,4)-12;actual=h.predict(a).reshape(1,4,2,3);expected=a.transpose(0,3,1,2)
 assert np.array_equal(actual,expected),(use,actual,expected)
 print('MODEL_PASS',use,'elements',actual.size,flush=True)
print('BOTH_MODEL_PASS',flush=True)
