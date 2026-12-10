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
out=root/'rf/hls4ml_rf_resource6b_zynq_20261210/project'
if out.exists(): raise SystemExit('refusing to overwrite generated project')
register()
model=onnx.load(existing/'rf_integer8_channels_last_safe_input.onnx')
cfg=hls4ml.utils.config_from_onnx_model(model,granularity='name',backend='Vitis',
    default_precision='int<32>',default_reuse_factor=6)
cfg['Model']['Strategy']='Resource'
h=hls4ml.converters.convert_from_onnx_model(model,output_dir=str(out),project_name='rfint',
    backend='Vitis',hls_config=cfg,part='xc7z020clg400-1',clock_period=40,io_type='io_parallel')
h.write()
cpp=(out/'firmware/rfint.cpp').read_text()
print('RESOURCE_GENERATE_PASS thresholds=',cpp.count('nnet::multithreshold'),
      'convolutions=',cpp.count('nnet::conv_2d'),flush=True)
