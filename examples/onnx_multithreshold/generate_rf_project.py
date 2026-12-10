#!/usr/bin/env python3
"""Experimental RF QONNX to hls4ml/Vitis source generation; no synthesis."""
import argparse
import json
import time
import traceback
from pathlib import Path
import numpy as np
import onnx
from onnx import helper
import hls4ml
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.transformation.channels_last import ConvertToChannelsLastAndClean
from qonnx.transformation.infer_shapes import InferShapes
from qonnx.transformation.general import GiveUniqueNodeNames
from multithreshold_extension import register

parser=argparse.ArgumentParser()
parser.add_argument('--model',type=Path,required=True,help='RF integer QONNX model with NCHW input')
parser.add_argument('--inputs',type=Path,required=True,help='integer NCHW input rows for rewrite equivalence check')
parser.add_argument('--output',type=Path,required=True,help='new output directory')
parser.add_argument('--samples',type=int,default=5)
parser.add_argument('--part',default='xczu7ev-ffvc1156-2-e')
parser.add_argument('--clock-ns',type=float,default=10)
args=parser.parse_args()
if args.samples<=0:parser.error('--samples must be positive')
out=args.output.resolve();out.mkdir(parents=True,exist_ok=False)
record={'status':'running','scope':'RF QONNX rewrite and HLS source generation, not synthesis or RTL'}
(out/'generation_result.json').write_text(json.dumps(record,indent=2)+'\n')
t=time.monotonic()
try:
 original=ModelWrapper(str(args.model)); working=ModelWrapper(str(args.model))
 if len(original.graph.input)!=1 or original.get_tensor_shape(original.graph.input[0].name)!=[1,2,1,128]:
  raise ValueError('this prototype expects one NCHW RF input of shape [1,2,1,128]')
 added=0
 for node in working.graph.node:
  if node.op_type=='Conv' and not any(a.name=='dilations' for a in node.attribute):
   node.attribute.append(helper.make_attribute('dilations',[1,1]));added+=1
 transformed=working.transform(ConvertToChannelsLastAndClean(make_input_channels_last=True)).transform(InferShapes()).transform(GiveUniqueNodeNames())
 inputs=np.loadtxt(args.inputs,dtype=np.float32).reshape(-1,2,1,128)
 if args.samples>len(inputs):raise ValueError('not enough comparison inputs')
 diffs=[]
 for x in inputs[:args.samples]:
  before=execute_onnx(original,{original.graph.input[0].name:x[None]})[original.graph.output[0].name]
  after=execute_onnx(transformed,{transformed.graph.input[0].name:x[None].transpose(0,2,3,1)})[transformed.graph.output[0].name]
  diffs.append(float(np.max(np.abs(before-after))))
 if any(d!=0 for d in diffs):raise ValueError('channels-last model changes reference outputs')
 graph=transformed.model.graph
 old=graph.input[0].name;graph.input[0].name='rf_input'
 for node in graph.node:
  for i,name in enumerate(node.input):
   if name==old:node.input[i]='rf_input'
 for info in graph.value_info:
  if info.name==old:info.name='rf_input'
 onnx.save(transformed.model,out/'rf_integer8_channels_last_safe_input.onnx')
 register()
 cfg=hls4ml.utils.config_from_onnx_model(transformed.model,granularity='name',backend='Vitis',default_precision='int<32>',default_reuse_factor=64)
 project=out/'project'
 h=hls4ml.converters.convert_from_onnx_model(transformed.model,output_dir=str(project),project_name='rfint',backend='Vitis',hls_config=cfg,part=args.part,clock_period=args.clock_ns,io_type='io_parallel')
 h.write()
 cpp=(project/'firmware/rfint.cpp').read_text()
 record.update(status='generated',part=args.part,clock_ns=args.clock_ns,reference_samples=args.samples,
               rewrite_max_abs_errors=diffs,default_dilations_added=added,
               conv_calls=cpp.count('nnet::conv_2d'),threshold_calls=cpp.count('nnet::multithreshold'))
except Exception as e:record.update(status='failed',error=repr(e),traceback=traceback.format_exc())
record['wall_seconds']=time.monotonic()-t
(out/'generation_result.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record,indent=2))
if record['status']!='generated':raise SystemExit(1)
