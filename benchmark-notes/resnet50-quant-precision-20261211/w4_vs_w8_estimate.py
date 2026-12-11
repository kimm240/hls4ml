from pathlib import Path
import json,hashlib,datetime
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
sources={'w4a4':root/'quant4_gap_partition_estimate_20261211','w8a8':root/'quant8_coco32cal_partition_estimate_20261211'}
out={}
for name,p in sources.items():
 d=json.loads((p/'result.json').read_text());assert d['state']=='completed' and d['target']=='xczu7ev-ffvc1156-2-e' and d['clock_ns']==10
 resources=p/'build/report/estimate_layer_resources.json';performance=p/'build/report/estimate_network_performance.json'
 r=json.loads(resources.read_text());perf=json.loads(performance.read_text())
 assert 'total' in r
 total=r['total'];summed={k:sum((v.get(k,0) or 0) for n,v in r.items() if n!='total') for k in ['LUT','BRAM_18K','DSP','URAM']}
 assert all(abs(total[k]-summed[k])<1e-6 for k in summed)
 out[name]={'layers':len(r)-1,'resource_total':total,'analytical_network':perf,'resource_report_sha256':hashlib.sha256(resources.read_bytes()).hexdigest(),'performance_report_sha256':hashlib.sha256(performance.read_bytes()).hexdigest(),'partition_stages':d['stages']}
res={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'FINN analytical W4A4 vs W8A8 graph estimates, same calibration inputs and target','target':'xczu7ev-ffvc1156-2-e','clock_target_ns':10,'folding':'default, no FPS target','results':out,'limits':['analytical estimates, not HLS synthesis, connected RTL, place-and-route or measured FPGA execution','resource estimator omits some operations and may differ in accounting boundaries; compare with HLS reports carefully','no FIFOs, stream-width adapters or complete system interconnect included','FP32 agreement W4A4 0/32 and W8A8 25/32 on unlabeled COCO images, not accuracy','experimental graph rewrites may change outputs and received limited functional checks','analytical latency and throughput are model estimates, not measured time']}
p=root/'quant4_vs8_estimate_comparison_20261211';p.mkdir(exist_ok=True);(p/'result.json').write_text(json.dumps(res,indent=2)+'\n')
print(json.dumps({k:{'resources':v['resource_total'],'network':v['analytical_network']} for k,v in out.items()},indent=2))
