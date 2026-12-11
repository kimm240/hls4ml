from pathlib import Path
import os,time,json,traceback,hashlib,datetime,shutil
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.registry import getCustomOp
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_mvau1_single_pixel_rtlsim_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'One actual ResNet50 intermediate pixel through synthesized MVAU_hls_1 IP in XSim, compared with generic graph','limits':['one pixel and one input only, not full layer or model validation','IP input weights supplied directly as stream, not connected weight streamer or AXI','one-image-calibrated graph, not matched-calibration build','analytical cycles and simulated node cycles exclude surrounding operations, transfers and FPGA timing closure','shared host and 6 GiB virtual-memory cap']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def available():
 for line in Path('/proc/meminfo').read_text().splitlines():
  if line.startswith('MemAvailable:'):return int(line.split()[1])*1024
 return 0
t=time.monotonic();save()
try:
 while available()<12*1024**3 or shutil.disk_usage(p).free<20*1024**3:
  d['state']='waiting_resources';save();time.sleep(20)
 hardware=ModelWrapper(str(root/'realcal_full_hls_ipgen_serial_20261211/checkpoint.onnx'))
 generic=ModelWrapper(str(root/'realcal_optimized_generic_validation_20261211/genericized.onnx'))
 node=next(n for n in hardware.graph.node if n.name=='MVAU_hls_1')
 refnode=next(n for n in generic.graph.node if n.name==node.name)
 assert list(node.input)==list(refnode.input) and list(node.output)==list(refnode.output)
 inst=getCustomOp(node);assert inst.get_nodeattr('ip_path')
 src=root/'fork_rewrite_multiframe_20261211';meta=json.loads((src/'inputs.json').read_text());x=np.load(src/'inputs.npz')['x'][0:1]
 d['input_name']=meta['names'][0];d['input_sha256']=meta['input_sha256'][0]
 d['ip_path']=inst.get_nodeattr('ip_path')
 d['state']='reference';save();tref=time.monotonic()
 ctx=execute_onnx(generic,{generic.graph.input[0].name:x.transpose(0,2,3,1)},return_full_exec_context=True)
 d['reference_graph_seconds']=time.monotonic()-tref
 vals=np.asarray(ctx[node.input[0]]);want=np.asarray(ctx[node.output[0]])
 assert vals.ndim==4 and want.ndim==4 and vals.shape[:3]==want.shape[:3]
 pixel=vals[0:1,0:1,0:1,:].copy();expected=want[0:1,0:1,0:1,:].copy()
 d['full_input_shape']=list(vals.shape);d['full_output_shape']=list(want.shape)
 d['input_pixel_sha256']=hashlib.sha256(pixel.tobytes()).hexdigest()
 inst.set_nodeattr('numInputVectors',[1,1,1]);d['analytical_cycles_single_pixel']=int(inst.get_exp_cycles())
 ctx[node.input[0]]=pixel
 d['state']='preparing_rtlsim';save();tp=time.monotonic();inst.prepare_rtlsim();d['prepare_seconds']=time.monotonic()-tp
 simdir=Path(inst.get_nodeattr('rtlsim_so')).parents[2]
 datadir=Path(inst.get_nodeattr('ip_path')).parent/'verilog'
 copied=[]
 for f in datadir.glob('*.dat'):
  shutil.copy2(f,simdir/f.name);copied.append(f.name)
 d['simdir']=str(simdir);d['copied_dat_files']=copied
 os.chdir(simdir)
 inst.set_nodeattr('exec_mode','rtlsim');d['state']='executing';save();ts=time.monotonic()
 inst.execute_node(ctx,hardware.graph);d['rtl_wall_seconds']=time.monotonic()-ts
 got=np.asarray(ctx[node.output[0]]);assert got.shape==expected.shape and np.isfinite(got).all()
 diff=np.abs(got-expected)
 d.update(state='completed',output_shape=list(got.shape),elements=int(got.size),exact_matches=int(np.count_nonzero(diff==0)),max_abs_error=float(diff.max()),cycles_rtlsim=int(inst.get_nodeattr('cycles_rtlsim')))
 np.savez_compressed(p/'vectors.npz',input=pixel,expected=expected,got=got)
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
