from pathlib import Path
import datetime,hashlib,json
f=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
out=f/'quant_activation_best_finn_20261211'
sources={'w6a8':f/'quant6mixedpc_auto_estimate_20261211/build/report','w6a7':out/'estimate/build/report'}
d={'state':'running','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'FINN default folding analytical W6A8 vs W6A7 estimates','target':'xczu7ev-ffvc1156-2-e','clock_target_ns':10,'limitations':['analytical only, no actual RTL or device measurement','input transpose/system interconnect omitted','accuracy screen used same 32 unlabeled evaluation images','different activation quantization changes model output'],'variants':{}}
for name,dir in sources.items():
 raw=(dir/'estimate_layer_resources.json').read_bytes();res=json.loads(raw);nr=(dir/'estimate_network_performance.json').read_bytes();net=json.loads(nr)
 groups={}
 for k,v in res.items():
  if k=='total':continue
  prefix=k.split('_')[0];groups[prefix]=groups.get(prefix,0)+(v.get('BRAM_18K') or 0)
 assert sum(groups.values())==res['total']['BRAM_18K']
 d['variants'][name]={'resources':res['total'],'bram18_by_family':groups,'critical_path_cycles':net['critical_path_cycles'],'resource_sha256':hashlib.sha256(raw).hexdigest(),'network_sha256':hashlib.sha256(nr).hexdigest()}
a=d['variants']['w6a8']['resources']['BRAM_18K'];b=d['variants']['w6a7']['resources']['BRAM_18K']
d['bram18_delta']=b-a;d['bram18_reduction_percent']=100*(a-b)/a;d['state']='completed'
(out/'compare_a8.json').write_text(json.dumps(d,indent=2)+'\n')
print(json.dumps(d,indent=2))
