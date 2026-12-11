from pathlib import Path
import json,os,time,traceback,hashlib,datetime,subprocess,collections
import numpy as np
import torch
from torchvision.models import resnet50
from pytorch_nndct.apis import torch_quantizer
root=Path('/work/resnet50_comparison/vitis_ai_realcal32_20261211');root.mkdir(exist_ok=True)
d={'state':'starting','scope':'Vitis AI 3.5 ResNet50 real-image calibration and host fake-quant on held-out images, ZCU104 xmodel compile','start_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'calibration':[],'evaluation':[],'limits':['host fake-quant uses PyTorch and is not compiled DPU runtime','32 held-out COCO128 train images lack ImageNet labels, no accuracy claim','32 different COCO128 images for calibration; shared dataset domain','direct 224x224 resize, not standard ImageNet evaluation','8-bit Vitis quantization differs from FINN and fixed-point hls4ml','no FPGA, RTL latency, placement or board claim','container capped 4 GiB RAM and 2 CPUs']}
def save():
 q=root/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(str(q),str(root/'result.json'))
t0=time.monotonic();save()
try:
 meta=json.loads((root/'inputs.json').read_text());assert meta['state']=='completed'
 x=np.load(root/'inputs.npz')['x'];assert x.shape==(64,3,224,224)
 for idx in range(64):assert hashlib.sha256(x[idx:idx+1].tobytes()).hexdigest()==meta['cases'][idx]['input_sha256']
 weight=Path('/checkpoints/resnet50-11ad3fa6.pth');d['weights_sha256']=hashlib.sha256(weight.read_bytes()).hexdigest()
 torch.set_num_threads(1)
 weights=torch.load(str(weight),map_location='cpu')
 model=resnet50(pretrained=False).eval();model.load_state_dict(weights)
 refmodel=resnet50(pretrained=False).eval();refmodel.load_state_dict(weights)
 work=root/'quant';work.mkdir(exist_ok=True)
 d['state']='calibration_setup';save();t=time.monotonic()
 q=torch_quantizer('calib',model,(torch.from_numpy(x[32:33]),),output_dir=str(work),device=torch.device('cpu'));qm=q.quant_model
 d['calibration_setup_seconds']=time.monotonic()-t
 with torch.no_grad():
  for j in range(32,64):
   d.update(state='calibrating',current=meta['cases'][j]['name']);save();t=time.monotonic();y=qm(torch.from_numpy(x[j:j+1]))
   assert torch.isfinite(y).all()
   d['calibration'].append({'name':meta['cases'][j]['name'],'input_sha256':meta['cases'][j]['input_sha256'],'seconds':time.monotonic()-t});save()
 t=time.monotonic();q.export_quant_config();d['export_config_seconds']=time.monotonic()-t
 d['state']='test_setup';save();t=time.monotonic()
 q=torch_quantizer('test',model,(torch.from_numpy(x[0:1]),),output_dir=str(work),device=torch.device('cpu'));qm=q.quant_model;d['test_setup_seconds']=time.monotonic()-t
 with torch.no_grad():
  for j in range(32):
   d.update(state='evaluating',current=meta['cases'][j]['name']);save();xx=torch.from_numpy(x[j:j+1])
   t=time.monotonic();ref=refmodel(xx).cpu().numpy();refsec=time.monotonic()-t
   t=time.monotonic();out=qm(xx).cpu().numpy();qsec=time.monotonic()-t
   assert ref.size==out.size==1000 and np.isfinite(ref).all() and np.isfinite(out).all()
   top=int(ref.argmax());assert top==meta['cases'][j]['fp32_top1']
   delta=np.abs(ref-out);d['evaluation'].append({'name':meta['cases'][j]['name'],'input_sha256':meta['cases'][j]['input_sha256'],'fp32_top1':top,'fakequant_top1':int(out.argmax()),'same_top1':top==int(out.argmax()),'max_abs_error':float(delta.max()),'mean_abs_error':float(delta.mean()),'fp32_seconds':refsec,'fakequant_seconds':qsec});save()
 d['summary']={'evaluated':len(d['evaluation']),'fp32_top1_agreement':sum(z['same_top1'] for z in d['evaluation']),'max_abs_error':max(z['max_abs_error'] for z in d['evaluation'])}
 d['state']='exporting_xmodel';save();t=time.monotonic();q.export_xmodel(output_dir=str(work),deploy_check=False);d['xmodel_export_seconds']=time.monotonic()-t
 xmodel=work/'ResNet_int.xmodel';assert xmodel.is_file();d['xmodel_sha256']=hashlib.sha256(xmodel.read_bytes()).hexdigest()
 output=root/'compiled';output.mkdir(exist_ok=True)
 arch='/opt/vitis_ai/compiler/arch/DPUCZDX8G/ZCU104/arch.json'
 cmd=['vai_c_xir','-x',str(xmodel),'-a',arch,'-o',str(output),'-n','resnet50_realcal32']
 d['state']='compiling';save();t=time.monotonic();proc=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,universal_newlines=True);(root/'compile.log').write_text(proc.stdout)
 d['compiler']={'returncode':proc.returncode,'seconds':time.monotonic()-t,'arch':arch,'command':cmd}
 if proc.returncode:raise RuntimeError('vai_c_xir failed; see compile.log')
 compiled=output/'resnet50_realcal32.xmodel';assert compiled.is_file();d['compiler']['compiled_sha256']=hashlib.sha256(compiled.read_bytes()).hexdigest()
 import xir
 graph=xir.Graph.deserialize(str(compiled));parts=[]
 for sg in graph.get_root_subgraph().toposort_child_subgraph():
  parts.append({'name':sg.get_name(),'device':sg.get_attr('device') if sg.has_attr('device') else 'unknown','ops':len(sg.get_ops())})
 d['compiler']['partitions']=parts;d['compiler']['devices']=dict(collections.Counter(z['device'] for z in parts));d['state']='completed'
except BaseException as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t0;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
