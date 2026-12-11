from pathlib import Path
import json,os,re,time,subprocess,hashlib,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/scalehls_all_threshold_manual_20261211';p.mkdir(exist_ok=True)
d={'state':'waiting_for_single_frame_probe','scope':'Full RF generated native C++ counterfactual for all 26 inspected threshold-base expressions; 220 real and 32 synthetic input frames','limitations':['manual generated-code edit, not a compiler fix','native C++ not RTL or FPGA','matching inputs do not prove general equivalence','instrumented workspace and AMD HLS headers required']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save()
try:
 while Path('/proc/865662/cmdline').exists() and b'run_probe.py' in Path('/proc/865662/cmdline').read_bytes():
  time.sleep(5)
 source=root/'rf/scalehls_integer8_fc_interchange_lower_20261210'
 text=(source/'generated.cpp').read_text()
 groups=[
  [('v18','v16'),('v2072','v2071')],
  [(v,'(int)'+str(i*255)) for i,v in enumerate(['v4127','v6161','v8195','v10229','v12263','v14297','v16331','v18365'])],
  [('v20409','v20407'),('v24495','v24494'),('v28581','v28580'),('v32667','v32666')],
  [('v39419','v39417'),('v43489','v43488'),('v47559','v47558'),('v51629','v51628')],
  [(v,'(int)'+str(i*255)) for i,v in enumerate(['v55700','v57742','v59784','v61826','v63868','v65910','v67952','v69994'])]
 ]
 edits=[]
 for var,correct in sum(groups,[]):
  pat=r'int '+var+r' = [^;]+;'
  found=re.findall(pat,text)
  assert len(found)==1 and ('? '+correct+' :') in found[0],(var,found)
  text,n=re.subn(pat,'int '+var+' = '+correct+';',text)
  assert n==1
  edits.append({'variable':var,'replacement':correct,'original':found[0]})
 assert len(edits)==26
 (p/'generated.cpp').write_text(text)
 (p/'testbench.cpp').write_text((source/'rf_patched_tb.cpp').read_text())
 d.update(state='compiling',edits=edits);save()
 t=time.monotonic()
 with (p/'compile.log').open('w') as f:
  rc=subprocess.run(['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'generated.cpp'),str(p/'testbench.cpp'),'-o',str(p/'generated')],stdout=f,stderr=subprocess.STDOUT).returncode
 d.update(compile_wall_seconds=time.monotonic()-t,compile_exit=rc)
 if rc:raise RuntimeError('compile failed')
 d['state']='running';save()
 cases=[('real220',root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt',root/'rf/direct_integer8_finn_matched_20261210/native_220_outputs.txt',220),('synthetic32',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/inputs.txt',root/'rf/hls4ml_integer8_finn_matched_20261210/synthetic_edge_32/qonnx_reference.txt',32)]
 for name,inp,ref,n in cases:
  t=time.monotonic()
  with inp.open('rb') as i,(p/(name+'_out.txt')).open('wb') as o,(p/(name+'_stderr.txt')).open('wb') as e:
   rc=subprocess.run([str(p/'generated')],stdin=i,stdout=o,stderr=e).returncode
  if rc:raise RuntimeError(name+' exit '+str(rc))
  a=[int(x) for x in (p/(name+'_out.txt')).read_text().split()]
  b=[int(x) for x in ref.read_text().split()]
  assert len(a)==len(b)==n*11,(name,len(a),len(b))
  delta=[abs(x-y) for x,y in zip(a,b)]
  d[name]={'matched':sum(x==0 for x in delta),'total':len(delta),'max_abs_error':max(delta),'wall_seconds':time.monotonic()-t,'input_sha256':hashlib.sha256(inp.read_bytes()).hexdigest()}
  save()
 d['state']='completed';save()
except Exception as e:
 d.update(state='failed',error=repr(e),traceback=traceback.format_exc());save()
