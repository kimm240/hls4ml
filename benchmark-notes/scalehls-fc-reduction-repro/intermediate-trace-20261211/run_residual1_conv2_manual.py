from pathlib import Path
import os,re,json,time,subprocess,shutil,traceback,hashlib
base=Path('/home/user/ai-toolchain-benchmark-20261208/rf')
src=base/'scalehls_fc_residual1_manual_base_20261211'
p=base/'scalehls_fc_residual1_conv2_manual_20261211'
p.mkdir(exist_ok=True)
d={'state':'preparing','scope':'one RF frame, generated C++ manually changed at first head and both first residual convolution threshold bases; native CPU trace','limitations':['not a compiler fix','one input only','array mapping inferred','instrumented run is not FPGA latency']}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
save()
try:
 text=(src/'generated_trace.cpp').read_text()
 edits=[]
 for var,basevar in [('v20409','v20407'),('v24495','v24494'),('v28581','v28580'),('v32667','v32666')]:
  pattern=r'int '+var+r' = [^;]+;'
  found=re.findall(pattern,text)
  assert len(found)==1 and ('? '+basevar+' :') in found[0],(var,found)
  text,n=re.subn(pattern,'int '+var+' = '+basevar+';',text)
  assert n==1,(var,n)
  edits.append({'variable':var,'replacement':basevar})
 (p/'generated_trace.cpp').write_text(text)
 for name in ['generated_tb.cpp','input.txt','reference_trace.txt','reference_out.txt']:
  shutil.copy2(src/name,p/name)
 d.update(edits=edits,input_sha256=hashlib.sha256((p/'input.txt').read_bytes()).hexdigest(),state='compiling')
 save(); t=time.monotonic()
 with (p/'compile.log').open('w') as f:
  rc=subprocess.run(['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'generated_trace.cpp'),str(p/'generated_tb.cpp'),'-o',str(p/'generated')],stdout=f,stderr=subprocess.STDOUT).returncode
 d.update(compile_seconds=time.monotonic()-t,compile_exit=rc)
 if rc: raise RuntimeError('compile failed')
 d['state']='running';save()
 with (p/'input.txt').open('rb') as i,(p/'generated_out.txt').open('wb') as o,(p/'generated_trace.txt').open('wb') as e:
  rc=subprocess.run([str(p/'generated')],stdin=i,stdout=o,stderr=e).returncode
 if rc: raise RuntimeError('execution failed '+str(rc))
 def read(path):
  result={}
  for line in path.read_text().splitlines():
   if line.startswith('FTRACE '):
    _,name,c,j,v=line.split(); result[(name,int(c),int(j))]=int(v)
  assert len(result)==3072
  return result
 a=read(p/'reference_trace.txt'); b=read(p/'generated_trace.txt')
 assert a.keys()==b.keys()
 layers={}
 for name in ['head','a1','b1']:
  keys=sorted(k for k in a if k[0]==name); assert len(keys)==1024
  bad=[k for k in keys if a[k]!=b[k]]
  layers[name]={'total':1024,'matched':1024-len(bad),'mismatched':len(bad),'first_mismatches':[{'channel':k[1],'position':k[2],'reference':a[k],'generated':b[k]} for k in bad[:5]]}
 d.update(state='completed',layers=layers,reference_output=(p/'reference_out.txt').read_text(),generated_output=(p/'generated_out.txt').read_text())
except Exception as e:
 d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
