from pathlib import Path
import numpy as np,json,datetime,hashlib
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
root=base/'hls4ml_coco4_fixed32_csim_20261211'
d=json.loads((root/'result.json').read_text())
rows=[]
for i,c in enumerate(d['cases']):
 if c['status']!='completed': continue
 p=root/('case_%02d'%i)/'tb_data'
 ref=np.loadtxt(p/'tb_output_predictions.dat').reshape(-1)
 got=np.loadtxt(p/'csim_results.log').reshape(-1)
 assert len(ref)==len(got)==1000 and np.isfinite(ref).all() and np.isfinite(got).all()
 a=np.argsort(ref)[::-1][:5];b=np.argsort(got)[::-1][:5]
 delta=np.abs(ref-got)
 assert int(a[0])==c['fp32_top1'] and int(b[0])==c['hls_top1']
 rows.append({'name':c['name'],'input_sha256':c['input_sha256'],'ref_file_sha256':hashlib.sha256((p/'tb_output_predictions.dat').read_bytes()).hexdigest(),'csim_file_sha256':hashlib.sha256((p/'csim_results.log').read_bytes()).hexdigest(),'ref_top5':a.tolist(),'csim_top5':b.tolist(),'top5_exact_order':bool(np.array_equal(a,b)),'top5_set_equal':set(a)==set(b),'reference_top1_minus_top2':float(ref[a[0]]-ref[a[1]]),'max_abs_error':float(delta.max()),'mean_abs_error':float(delta.mean()),'worst_output_index':int(delta.argmax())})
o={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'full-model hls4ml fixed32 CPU Csim scores versus FP32 ONNX same completed COCO inputs','cases':rows,'limits':['CPU C simulation, not RTL or FPGA','few images and no ImageNet labels, no accuracy claim','text output precision can affect numeric comparisons','fixed32 applies to 57 typedefs only','snapshot of completed cases; verify source state separately']}
out=base/'hls4ml_coco4_score_audit_20261211';out.mkdir(exist_ok=True);(out/'result.json').write_text(json.dumps(o,indent=2)+'\n');print(json.dumps(o,indent=2))
