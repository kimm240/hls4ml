from pathlib import Path
import json,subprocess,time
p=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-reduction-private');base=p.parent/'scalehls';out=p/'shape_tests_multi';out.mkdir(exist_ok=False)
cgeist=base/'polygeist/build-benchmark/bin/cgeist';opt=p/'build-private/bin/scalehls-private-opt';trans=p/'build-private/bin/scalehls-private-translate';cfg='/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
r={'status':'running','scope':'small integer FC shapes and 20 deterministic test cases per shape; generated C++ not RTL','cases':[]};(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
for n in [2,3,11,17]:
 item={'outputs':n};r['cases'].append(item);d=out/str(n);d.mkdir()
 src=f'void fc_repro(const int x[16],const int w[{16*n}],const int b[{n}],int y[{n}]){{for(int o=0;o<{n};++o){{int s=b[o];for(int i=0;i<16;++i)s+=x[i]*w[i*{n}+o];y[o]=s;}}}}\n'
 (d/'source.c').write_text(src)
 tb=f'''#include <ap_int.h>\n#include <iostream>\nvoid fc_repro(ap_int<32>[16],ap_int<32>[{16*n}],ap_int<32>[{n}],ap_int<32>[{n}]);\nint main(){{ap_int<32>x[16],w[{16*n}],b[{n}],y[{n}];for(int t=0;t<20;t++){{for(int i=0;i<16;i++)x[i]=(i*3+t)%17-8;for(int i=0;i<{16*n};i++)w[i]=(i*7+t*3)%19-9;for(int i=0;i<{n};i++)b[i]=i*5-t;fc_repro(x,w,b,y);for(int o=0;o<{n};o++){{int z=b[o].to_int();for(int i=0;i<16;i++)z+=x[i].to_int()*w[i*{n}+o].to_int();if(y[o].to_int()!=z){{std::cerr<<"mismatch "<<t<<" "<<o<<"\\n";return 1;}}}}}}std::cout<<"PASS\\n";}}\n'''
 (d/'tb.cpp').write_text(tb)
 steps=[([str(cgeist),str(d/'source.c'),'-function=fc_repro','-S','-memref-fullrank','-raise-scf-to-affine'],d/'input.mlir'),([str(opt),str(d/'input.mlir'),f'-scalehls-dse-pipeline=top-func=fc_repro target-spec={cfg}'],d/'opt.mlir'),([str(trans),'-scalehls-emit-hlscpp',str(d/'opt.mlir')],d/'generated.cpp'),(['g++','-O1','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(d/'generated.cpp'),str(d/'tb.cpp'),'-o',str(d/'exec')],d/'compile.out'),([str(d/'exec')],d/'test.out')]
 try:
  for j,(cmd,dest) in enumerate(steps):
   with dest.open('w') as fo,(d/f'step{j}.log').open('w') as fe:
    proc=subprocess.run(cmd,cwd=d,stdout=fo,stderr=fe)
   if proc.returncode:raise RuntimeError(f'step {j} exit {proc.returncode}')
  item.update(status='passed',checked=20*n)
 except Exception as e:item.update(status='failed',error=repr(e));r['status']='failed';break
 (out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
if r['status']=='running':r['status']='passed'
(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
