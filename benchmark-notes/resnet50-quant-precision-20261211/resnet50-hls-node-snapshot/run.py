from pathlib import Path
import json,time,datetime,hashlib,statistics,collections
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
src=root/'realcal_full_hls_ipgen_serial_20261211/result.json'
est=root/'realcal_full_codegen_legal_simd_20261211/estimate/report/estimate_layer_resources.json'
p=root/'realcal_hls_ip_snapshot_116plus_20261211';p.mkdir(exist_ok=True)
d=json.loads(src.read_text());e=json.loads(est.read_text())
nodes=[];metrics=['LUT','FF','DSP','BRAM_18K','URAM']
for n in d['nodes']:
 if n['status'] not in ('completed','reused_existing_ip'):continue
 v=n['report']['resources'];a=e.get(n['name'])
 assert a is not None and all(v.get(k) is not None for k in metrics)
 nodes.append({'name':n['name'],'type':n['type'],'status':n['status'],'wall_seconds':n['seconds'],'hls':{k:int(v[k]) for k in metrics},'finn_estimate':{k:a.get(k) for k in ['LUT','DSP','BRAM_18K','URAM']},'report_sha256':n['report']['report_sha256']})
counts=collections.Counter(n['type'] for n in nodes)
out={'state':'completed','scope':'Snapshot of individually synthesized HLS nodes in full FINN ResNet50; compare with earlier per-node analytical estimates','snapshot_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source_status':d['state'],'currently_synthesizing':d.get('current_node'),'expected_hls_nodes':d['expected_hls_nodes'],'successful_nodes':len(nodes),'failed_nodes':sum(n['status']=='failed' for n in d['nodes']),'node_types':dict(counts),'hls_report_resource_sums':{k:sum(n['hls'][k] for n in nodes) for k in metrics},'finn_analytical_resource_sums':{k:sum(n['finn_estimate'][k] or 0 for n in nodes) for k in ['LUT','DSP','BRAM_18K','URAM']},'hls_node_wall_seconds_sum':sum(n['wall_seconds'] for n in nodes),'hls_node_wall_seconds_median':statistics.median(n['wall_seconds'] for n in nodes),'nodes':nodes,'limits':['incomplete subset, not total model or stitched FPGA resource use','HLS per-node reports may omit separate weight streamers, FIFOs, converters and control; FINN estimates can have different accounting boundaries','standalone HLS resource reports are estimates before Vivado placement/routing, not actual board usage','per-node elapsed times on shared host with 6 GiB virtual-memory cap; no agent development time','125 HLS nodes and 75 RTL operators; model was compiled from one-image-calibrated QONNX, not the newer matched-calibration graph']}
groups={}
for n in nodes:
 g=groups.setdefault(n['type'],{'count':0,'hls_lut':0,'finn_lut':0,'hls_bram18':0,'finn_bram18':0})
 g['count']+=1;g['hls_lut']+=n['hls']['LUT'];g['finn_lut']+=n['finn_estimate']['LUT'] or 0
 g['hls_bram18']+=n['hls']['BRAM_18K'];g['finn_bram18']+=n['finn_estimate']['BRAM_18K'] or 0
out['grouped_resource_sums']=groups
out['resource_estimate_sha256']=hashlib.sha256(est.read_bytes()).hexdigest()
out['sum_node_absolute_lut_difference']=sum(abs(n['hls']['LUT']-(n['finn_estimate']['LUT'] or 0)) for n in nodes)
out['sum_node_absolute_bram_difference']=sum(abs(n['hls']['BRAM_18K']-(n['finn_estimate']['BRAM_18K'] or 0)) for n in nodes)
(p/'result.json').write_text(json.dumps(out,indent=2)+'\n')
