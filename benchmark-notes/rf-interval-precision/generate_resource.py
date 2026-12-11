#!/usr/bin/env python3
"""Generate same RF model with experimental MultiThreshold and Resource strategy."""
from pathlib import Path
import sys
import hls4ml
import onnx

root=Path('/home/user/ai-toolchain-benchmark-20261208')
existing=root/'rf/hls4ml_integer8_finn_matched_20261210'
sys.path.insert(0,str(existing))
from multithreshold_extension import register
out=root/'rf/hls4ml_rf_interval_precision_20261211/project'
if out.exists(): raise SystemExit('refusing to overwrite generated project')
register()
model=onnx.load(existing/'rf_integer8_channels_last_safe_input.onnx')
cfg=hls4ml.utils.config_from_onnx_model(model,granularity='name',backend='Vitis',
    default_precision='int<32>',default_reuse_factor=6)
cfg['Model']['Strategy']='Resource'
for name in cfg['LayerName']:
    if name.startswith('Transpose_'):
        cfg['LayerName'][name]['StaticTranspose']=True
# Model input is signed INT8; explicit per-layer precision avoids an 8192-bit packed port.
cfg['LayerName']['rf_input']['Precision']['result']='int<8>'
# Experimental range-derived precision; must be validated against the reference.
for i in range(5):
    key = 'Conv_' + str(i)
    cfg['LayerName'][key]['Precision']['accum'] = 'int<19>'
    cfg['LayerName'][key]['Precision']['result'] = 'int<19>'
cfg['LayerName']['MatMul_0']['Precision']['accum'] = 'int<25>'
cfg['LayerName']['MatMul_0']['Precision']['result'] = 'int<25>'
h=hls4ml.converters.convert_from_onnx_model(model,output_dir=str(out),project_name='rfint',
    backend='Vitis',hls_config=cfg,part='xc7z020clg400-1',clock_period=40,io_type='io_parallel')
h.write()
cpp=(out/'firmware/rfint.cpp').read_text()
assert cpp.count('static_transpose_config') == 9, cpp.count('static_transpose_config')
print('RESOURCE_GENERATE_PASS thresholds=',cpp.count('nnet::multithreshold'),
      'convolutions=',cpp.count('nnet::conv_2d'),flush=True)
