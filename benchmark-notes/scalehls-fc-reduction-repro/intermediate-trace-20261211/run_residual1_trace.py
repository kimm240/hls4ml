from pathlib import Path
import hashlib,json,os,shutil,subprocess,time,traceback
p=Path(__file__).resolve().parent
rf=p.parent
manual=rf/'scalehls_fc_threshold_base_manual_20261211'
multi=rf/'scalehls_fc_interchange_multitrace_20261211'
out=p/'result.json'
pairs=(('head','v7','head'),('a1','v6','a'),('b1','v5','b'))
d={'state':'preparing','scope':'one RF frame; manually patched first-head threshold base; compare three arrays before first residual, native CPU only','limitations':['array mapping inferred by allocation and last-write inspection','one frame is not a proof of equivalence','manual generated-code edit is not a compiler fix','instrumented time is not FPGA performance']}
def save():
    q=out.with_suffix('.tmp')
    q.write_text(json.dumps(d,indent=2)+'\n')
    os.replace(q,out)
save()
try:
    gen=(manual/'generated_trace.cpp').read_text()
    needle='  for (int v36751 = 0; v36751 < 8; v36751 += 1) {'
    assert gen.count(needle)==1
    lines=[f'  for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << "FTRACE {name} " << c << " " << j << " " << {var}[c][j].to_int() << "\\n";\n' for name,var,_ in pairs]
    (p/'generated_trace.cpp').write_text(gen.replace(needle,''.join(lines)+needle))
    original=(multi/'reference_trace.cpp').read_text()
    needle='    residual(b, head, res1_skip_th, res1_th, r1);'
    assert original.count(needle)==1
    lines=[f'    for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << "FTRACE {name} " << c << " " << j << " " << int({var}[c][j]) << "\\n";\n' for name,_,var in pairs]
    (p/'reference_trace.cpp').write_text(original.replace(needle,''.join(lines)+needle))
    for name in ('reference_tb.cpp','weights.h','generated_tb.cpp','input.txt'):
        shutil.copy2(multi/name,p/name)
    d['input_sha256']=hashlib.sha256((p/'input.txt').read_bytes()).hexdigest()
    commands=(
      ('reference_compile',['g++','-O0',str(p/'reference_trace.cpp'),str(p/'reference_tb.cpp'),'-o',str(p/'reference')]),
      ('generated_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',str(p/'generated_trace.cpp'),str(p/'generated_tb.cpp'),'-o',str(p/'generated')]),
    )
    for label,cmd in commands:
        d['state']=label
        save()
        t=time.monotonic()
        with (p/(label+'.log')).open('w') as log:
            rc=subprocess.run(cmd,cwd=p,stdout=log,stderr=subprocess.STDOUT).returncode
        d[label+'_wall_seconds']=time.monotonic()-t
        d[label+'_exit']=rc
        save()
        if rc: raise RuntimeError(label+' exit '+str(rc))
    for label in ('reference','generated'):
        d['state']=label+'_run'
        save()
        with (p/'input.txt').open('rb') as i,(p/(label+'_out.txt')).open('wb') as o,(p/(label+'_trace.txt')).open('wb') as e:
            rc=subprocess.run([str(p/label)],stdin=i,stdout=o,stderr=e,cwd=p).returncode
        if rc: raise RuntimeError(label+' exit '+str(rc))
    def read(label):
        x={}
        for line in (p/(label+'_trace.txt')).read_text().splitlines():
            if line.startswith('FTRACE '):
                _,name,c,j,v=line.split()
                x[(name,int(c),int(j))]=int(v)
        assert len(x)==3072
        return x
    a=read('reference')
    b=read('generated')
    layers={}
    for name,var,_ in pairs:
        keys=[k for k in a if k[0]==name]
        assert len(keys)==1024
        diff=[(k,a[k],b[k]) for k in sorted(keys) if a[k]!=b[k]]
        layers[name]={'generated_array':var,'total':1024,'matched':1024-len(diff),'mismatched':len(diff),'max_abs_error':max((abs(x-y) for _,x,y in diff),default=0),'first_mismatches':[{'channel':k[1],'position':k[2],'reference':x,'generated':y} for k,x,y in diff[:5]]}
    d.update(state='completed',layers=layers)
except Exception as e:
    d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
print(json.dumps(d,indent=2))
raise SystemExit(0 if d['state']=='completed' else 1)
