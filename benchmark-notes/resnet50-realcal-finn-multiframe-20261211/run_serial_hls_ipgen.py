from pathlib import Path
import json,os,time,traceback,datetime,hashlib,shutil,xml.etree.ElementTree as ET
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.transformation.fpgadataflow.hlssynth_ip import HLSSynthIP
from finn.util.fpgadataflow import is_hls_node
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_full_hls_ipgen_serial_20261211';p.mkdir(exist_ok=True)
d={'state':'starting','scope':'Serial HLS IP synthesis attempt for all 125 HLS nodes of generated calibrated ResNet50 FINN partition','target':'xczu7ev-ffvc1156-2-e','clock_ns':10,'start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'nodes':[],'limits':['Only 125 HLS nodes, 75 RTL templates require separate elaboration and integration','not whole-model top-level synthesis, place/route or simulation','full model exceeds analytical BRAM capacity before synthesis','no numerical correctness or FPGA latency claim','6 GiB per-process virtual memory cap may cause failures','shared host may affect wall times','waits for 12 GiB available RAM, 20 GiB free disk, and 10 GiB available swap before each HLS run','manual SIMD folding and stream width adaptation not validated']}
def save():
 tmp=p/'result.tmp';tmp.write_text(json.dumps(d,indent=2)+'\n');os.replace(tmp,p/'result.json')
def mem():
 v={}
 for line in Path('/proc/meminfo').read_text().splitlines():
  if line.startswith(('MemAvailable:','SwapFree:')):v[line.split(':')[0]]=int(line.split()[1])*1024
 return v
def report(n,code_dir):
 r=code_dir/('project_'+n)/'sol1/syn/report'/(n+'_csynth.xml')
 ip=code_dir/('project_'+n)/'sol1/impl/ip'
 if not r.is_file() or not ip.is_dir():raise FileNotFoundError('Missing HLS report or packaged IP: '+str(r))
 tree=ET.parse(r)
 def txt(k):return tree.findtext(k)
 return {'report_path':str(r),'report_sha256':hashlib.sha256(r.read_bytes()).hexdigest(),'ip_path':str(ip),'target':txt('./UserAssignments/Part'),'hls_version':txt('./ReportVersion/Version'),'target_clock_ns':txt('./UserAssignments/TargetClockPeriod'),'estimated_clock_ns':txt('./PerformanceEstimates/SummaryOfTimingAnalysis/EstimatedClockPeriod'),'latency_best_cycles':txt('./PerformanceEstimates/SummaryOfOverallLatency/Best-caseLatency'),'latency_worst_cycles':txt('./PerformanceEstimates/SummaryOfOverallLatency/Worst-caseLatency'),'pipeline_ii':txt('./PerformanceEstimates/SummaryOfOverallLatency/PipelineInitiationInterval'),'resources':{k:txt('./AreaEstimates/Resources/'+k) for k in ['BRAM_18K','DSP','FF','LUT','URAM']}}
t0=time.monotonic();save()
try:
 src=root/'realcal_full_codegen_legal_simd_20261211/result_model.onnx'
 d['input_sha256']=hashlib.sha256(src.read_bytes()).hexdigest();m=ModelWrapper(str(src))
 nodes=[n for n in m.graph.node if is_hls_node(n)];d['expected_hls_nodes']=len(nodes);assert len(nodes)==125
 runner=HLSSynthIP(d['target'],num_workers=1)
 for idx,n in enumerate(nodes):
  d.update(state='checking_resources',current_index=idx,current_node=n.name,current_type=n.op_type);save()
  inst=getCustomOp(n);code=Path(inst.get_nodeattr('code_gen_dir_ipgen'))
  ip=code/('project_'+n.name)/'sol1/impl/ip';xml=code/('project_'+n.name)/'sol1/syn/report'/(n.name+'_csynth.xml')
  if ip.is_dir() and xml.is_file():
   try:
    rep=report(n.name,code);inst.set_nodeattr('ipgen_path',str(ip.parents[2]));inst.set_nodeattr('ip_path',str(ip))
    d['nodes'].append({'index':idx,'name':n.name,'type':n.op_type,'status':'reused_existing_ip','seconds':0.0,'report':rep});save();continue
   except Exception:pass
  while True:
   v=mem();free=shutil.disk_usage(p).free
   d['available_memory_bytes']=v.get('MemAvailable',0);d['available_swap_bytes']=v.get('SwapFree',0);d['free_disk_bytes']=free
   if v.get('MemAvailable',0)>=12*1024**3 and v.get('SwapFree',0)>=10*1024**3 and free>=20*1024**3:break
   d['state']='waiting_resources';save();time.sleep(10)
  d['state']='synthesizing';save();start=time.monotonic()
  try:
   runner.applyNodeLocal(n);rep=report(n.name,code)
   assert rep['target']==d['target']
   entry={'index':idx,'name':n.name,'type':n.op_type,'status':'completed','seconds':time.monotonic()-start,'report':rep}
  except Exception as e:
   log=code/'ipgen.stderr.log'
   entry={'index':idx,'name':n.name,'type':n.op_type,'status':'failed','seconds':time.monotonic()-start,'error':repr(e),'traceback':traceback.format_exc(),'stderr_tail':log.read_text(errors='replace')[-3000:] if log.is_file() else ''}
  d['nodes'].append(entry);save()
  if (idx+1)%5==0:m.save(str(p/'checkpoint.onnx'))
 m.save(str(p/'result_model.onnx'));d['state']='completed';d['summary']={'completed':sum(x['status']=='completed' for x in d['nodes']),'reused':sum(x['status']=='reused_existing_ip' for x in d['nodes']),'failed':sum(x['status']=='failed' for x in d['nodes'])}
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['elapsed_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
