from pathlib import Path
import json,subprocess,time
import numpy as np
root=Path('/home/user/ai-toolchain-benchmark-20261208');ref=root/'rf/scalehls_integer8_full_probe_20261210';gen=root/'rf/scalehls_integer8_private_v2_lower_20261210';out=root/'rf/scalehls_private_v2_head_trace_20261210';out.mkdir(exist_ok=False)
status=out/'result.json';r={'status':'preparing','scope':'first-layer intermediate on one RF dataset input; source instrumentation, not RTL'};status.write_text(json.dumps(r,indent=2)+'\n');t=time.monotonic()
try:
 (out/'weights.h').symlink_to(ref/'weights.h')
 reference=(ref/'rf_integer8.cpp').read_text();anchor='    conv<2>(inp, head, head_w, head_th, 0);'
 if reference.count(anchor)!=1:raise ValueError('reference head anchor changed')
 dump='''\n    {std::ofstream file("head_reference.txt");for(int c=0;c<8;c++)for(int i=0;i<128;i++)file<<int(head[c][i])<<"\\n";}'''
 (out/'reference.cpp').write_text('#include <fstream>\n'+reference.replace(anchor,anchor+dump))
 generated=(gen/'generated.cpp').read_text();anchor2='  ap_int<8> v8229[192]'
 if generated.count(anchor2)!=1:raise ValueError('generated first-layer boundary changed')
 dump2='''  {std::ofstream file("head_generated.txt");for(int c=0;c<8;c++)for(int i=0;i<128;i++)file<<v6[c][i].to_int()<<"\\n";}\n'''
 (out/'generated_trace.cpp').write_text('#include <fstream>\n'+generated.replace(anchor2,dump2+anchor2))
 (out/'reference_tb.cpp').write_text('''#include <cstdint>\n#include <iostream>\nextern "C" void rf_integer8(const int8_t[256],int32_t[11]);\nint main(){int8_t x[256];int32_t y[11];int v;for(int i=0;i<256;i++){if(!(std::cin>>v))return 1;x[i]=v;}rf_integer8(x,y);for(auto z:y)std::cout<<z<<" ";std::cout<<"\\n";}\n''')
 (out/'generated_tb.cpp').write_text('''#include <ap_int.h>\n#include <iostream>\nvoid rf_integer8(ap_int<8>[256],ap_int<32>[11]);\nint main(){ap_int<8>x[256];ap_int<32>y[11];int v;for(int i=0;i<256;i++){if(!(std::cin>>v))return 1;x[i]=v;}rf_integer8(x,y);for(auto z:y)std::cout<<z.to_int()<<" ";std::cout<<"\\n";}\n''')
 with (root/'rf/direct_integer8_finn_matched_20261210/native_220_inputs.txt').open() as f:(out/'input.txt').write_text(f.readline())
 r.update(status='compiling_reference',setup_seconds=time.monotonic()-t);status.write_text(json.dumps(r,indent=2)+'\n')
 for name,cmd in [('reference',['g++','-O1',str(out/'reference.cpp'),str(out/'reference_tb.cpp'),'-o',str(out/'reference')]),('generated',['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(out/'generated_trace.cpp'),str(out/'generated_tb.cpp'),'-o',str(out/'generated')])]:
  r['status']='compiling_'+name;status.write_text(json.dumps(r,indent=2)+'\n');start=time.monotonic()
  with (out/(name+'_compile.log')).open('w') as log:p=subprocess.run(cmd,cwd=out,stdout=log,stderr=subprocess.STDOUT)
  r[name+'_compile_seconds']=time.monotonic()-start
  if p.returncode:raise RuntimeError(name+' compile failed')
  r['status']='running_'+name;status.write_text(json.dumps(r,indent=2)+'\n')
  with (out/'input.txt').open('r') as fi,(out/(name+'_output.log')).open('w') as fo:p=subprocess.run([str(out/name)],cwd=out,stdin=fi,stdout=fo,stderr=subprocess.STDOUT)
  if p.returncode:raise RuntimeError(name+' execution failed')
 a=np.loadtxt(out/'head_reference.txt',dtype=np.int64);b=np.loadtxt(out/'head_generated.txt',dtype=np.int64)
 if len(a)!=1024 or len(b)!=1024:raise ValueError('unexpected head tensor size')
 d=np.abs(a-b);idx=np.flatnonzero(d)
 r.update(status='completed',matching_values=int((d==0).sum()),total_values=int(d.size),max_abs_error=int(d.max()),first_mismatches=[{'index':int(i),'reference':int(a[i]),'generated':int(b[i])} for i in idx[:10]],total_seconds=time.monotonic()-t)
except Exception as e:r.update(status='failed',error=repr(e),total_seconds=time.monotonic()-t)
status.write_text(json.dumps(r,indent=2)+'\n')
