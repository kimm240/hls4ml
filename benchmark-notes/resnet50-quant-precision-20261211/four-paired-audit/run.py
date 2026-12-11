from pathlib import Path
import numpy as np,json,datetime,hashlib
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
a=base/'hls4ml_coco4_fixed32_csim_20261211';b=base/'hls4ml_coco_first_fixed24_compare_20261211';c=base/'hls4ml_coco4_fixed24_additional_20261211'
r32=json.loads((a/'result.json').read_text());r24=json.loads((b/'result.json').read_text());extra=json.loads((c/'result.json').read_text())
assert r24['state']=='completed'
cases=[(0,r24,b/'tb_data')]+[(j+1,row,c/('case_%02d'%(j+1))/'tb_data') for j,row in enumerate(extra['cases']) if row['status']=='completed']
out=[]
for idx,row,path in cases:
 refdir=a/('case_%02d'%idx)/'tb_data';u=r32['cases'][idx]
 assert row['name']==u['name'] and row['input_sha256']==u['input_sha256']
 assert (path/'tb_input_features.dat').read_bytes()==(refdir/'tb_input_features.dat').read_bytes()
 assert (path/'tb_output_predictions.dat').read_bytes()==(refdir/'tb_output_predictions.dat').read_bytes()
 ref=np.loadtxt(path/'tb_output_predictions.dat').reshape(-1);v24=np.loadtxt(path/'csim_results.log').reshape(-1);v32=np.loadtxt(refdir/'csim_results.log').reshape(-1)
 assert len(ref)==len(v24)==len(v32)==1000 and all(np.isfinite(z).all() for z in [ref,v24,v32])
 item={'name':row['name'],'input_sha256':row['input_sha256'],'outputs':1000}
 for name,val in [('fp32',ref),('fixed24',v24),('fixed32',v32)]:
  item[name+'_top5']=np.argsort(val)[-5:][::-1].tolist()
  if name!='fp32':
   diff=np.abs(val-ref);item[name+'_max_abs_error']=float(diff.max());item[name+'_mean_abs_error']=float(diff.mean());item[name+'_top1_agree']=int(val.argmax())==int(ref.argmax())
 item['fixed24_output_sha256']=hashlib.sha256((path/'csim_results.log').read_bytes()).hexdigest()
 item['fixed32_output_sha256']=hashlib.sha256((refdir/'csim_results.log').read_bytes()).hexdigest()
 out.append(item)
result={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'completed fixed24 and fixed32 ResNet50 Csim cases vs FP32 on identical inputs','cases':out,'limits':['CPU C simulation not RTL or FPGA execution','few COCO images without ImageNet labels; top1 agreement is not accuracy','57 selected typedefs differ, not uniform model precision','text outputs have limited decimal precision','shared host prebuilt Csim timing is not FPGA latency']}
p=base/'hls4ml_coco_precision_four_paired_audit_20261211';p.mkdir(exist_ok=True);(p/'result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
