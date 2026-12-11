
from pathlib import Path
import collections,datetime,hashlib,json,os,shutil,time,traceback,xml.etree.ElementTree as ET
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.analysis.fpgadataflow.stream_compatibility import stream_compatibility
from finn.transformation.fpgadataflow.create_stitched_ip import CreateStitchedIP
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_full_stitch_attempt_20261212'
d={'state':'starting','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'stitch isolated copies of 125 HLS IPs, 75 original RTL and 305 stream adapter RTL nodes for one-image-calibrated ResNet50','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'limits':['one-image-calibrated older FINN graph, not matched W6/A7 or W6/A8 variants','default FIFO depth 2 not validated for deadlock','CPU transpose and full system interfaces outside partition','stitch step is not physical synthesis or place-and-route','analytical BRAM exceeds target capacity','10 GiB per-process virtual-memory cap may prevent Vivado elaboration','private copies protect existing artifacts from path rewrites','successful stitch would still require functional and RTL simulation']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
t=time.monotonic();save()
try:
 link=root/'realcal_link_rtl_codegen_20261211/result_model.onnx'
 synth=root/'realcal_full_hls_ipgen_serial_20261211/result_model.onnx'
 d['link_sha256']=hashlib.sha256(link.read_bytes()).hexdigest();d['synth_sha256']=hashlib.sha256(synth.read_bytes()).hexdigest()
 m=ModelWrapper(str(link));s=ModelWrapper(str(synth));by={n.name:n for n in s.graph.node}
 assert len(m.graph.node)==505 and sum(n.op_type.endswith('_hls') for n in m.graph.node)==125 and sum(n.op_type.endswith('_rtl') for n in m.graph.node)==380
 mismatch=m.analysis(stream_compatibility)['mismatches'];d['stream_mismatches']=mismatch;assert not mismatch
 ignore={'code_gen_dir_ipgen','code_gen_dir_cppsim','ipgen_path','ip_path','ip_vlnv','rtlsim_so','rtlsim_trace','cycles_rtlsim'}
 attrs=lambda n:{a.name:a.SerializeToString() for a in n.attribute if a.name not in ignore}
 checked=0
 for n in m.graph.node:
  if not n.op_type.endswith('_hls'):continue
  other=by[n.name];assert n.op_type==other.op_type and attrs(n)==attrs(other) and len(n.input)==len(other.input)
  for x,y in zip(n.input,other.input):
   a=m.get_initializer(x);b=s.get_initializer(y)
   if a is None and b is None:continue
   assert a is not None and b is not None and a.dtype==b.dtype and a.shape==b.shape and np.array_equal(a,b)
   checked+=1
 d['checked_equal_constant_pairs']=checked;assert checked==124
 d['state']='copying_ip';d['copied_nodes']=0;save()
 copies=p/'copies';copies.mkdir(exist_ok=True);d['recovered_ip_identifiers']=[]
 for n in m.graph.node:
  instance=getCustomOp(n);source=getCustomOp(by[n.name]) if n.op_type.endswith('_hls') else instance
  src=Path(source.get_nodeattr('code_gen_dir_ipgen')).resolve()
  gen=Path(source.get_nodeattr('ipgen_path')).resolve();ip=Path(source.get_nodeattr('ip_path')).resolve()
  assert src.is_dir() and gen.is_dir() and ip.is_dir()
  gen_rel=gen.relative_to(src);rel=ip.relative_to(src)
  if n.op_type.startswith('MVAU') and source.get_nodeattr('mem_mode')=='internal_decoupled':
   assert list(src.glob('*_memstream_wrapper.v')), 'missing source memory streamer wrapper: '+n.name
  if shutil.disk_usage(p).free < 40*1024**3:raise RuntimeError('less than 40 GiB disk free during copy')
  dst=copies/n.name
  if dst.exists():
   assert dst.parent==copies and dst.is_dir() and not dst.is_symlink()
   shutil.rmtree(dst)
  shutil.copytree(src,dst,symlinks=False)
  instance.set_nodeattr('ipgen_path',str(dst/gen_rel));instance.set_nodeattr('ip_path',str(dst/rel))
  instance.set_nodeattr('code_gen_dir_ipgen',str(dst))
  if n.op_type.endswith('_hls'):
   v=source.get_nodeattr('ip_vlnv')
   component=ET.parse(dst/rel/'component.xml').getroot()
   fields=[component.findtext('{*}'+key) for key in ('vendor','library','name','version')]
   assert all(fields)
   parsed=':'.join(fields)
   if v: assert v==parsed
   else: v=parsed;d['recovered_ip_identifiers'].append({'node':n.name,'from_component_xml':v})
   instance.set_nodeattr('ip_vlnv',v)
  d['copied_nodes']+=1
  if d['copied_nodes']%25==0:save()
 d['state']='ready_to_stitch';m.save(str(p/'isolated_input.onnx'));save()
 t1=time.monotonic();d['state']='vivado_stitching';save()
 m=m.transform(CreateStitchedIP(d['target'],d['clock_ns'],ip_name='resnet50_finn',run_synth=False,run_pnr=False))
 d['stitch_seconds']=time.monotonic()-t1
 d['vivado_stitch_proj']=m.get_metadata_prop('vivado_stitch_proj')
 d['wrapper_filename']=m.get_metadata_prop('wrapper_filename')
 assert d['wrapper_filename'] and Path(d['wrapper_filename']).is_file()
 m.save(str(p/'stitched_model.onnx'));d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
