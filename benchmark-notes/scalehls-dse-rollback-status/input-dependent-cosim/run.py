from pathlib import Path
import json,time,os,subprocess,traceback,hashlib
root=Path('/home/user/ai-toolchain-benchmark-20261208');rf=root/'rf'
p=rf/'scalehls_dse_input_dependent_cosim_20261211';p.mkdir(exist_ok=True)
source=rf/'scalehls_mutating_prefix_semantics_20261211/input.mlir'
eng=root/'engines/scalehls-dse-rollback-typed-20261211/build/bin'
cfg=root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
d={'state':'preparing','scope':'Input-dependent mutable prefix loop, experimental DSE rollback, 3 different inputs; xc7z020clg400-1 40ns C/RTL cosimulation','limitations':['small constructed kernel, not full RF model','HLS resource estimates and RTL sim only; no board or routed timing','three chosen transactions are not exhaustive','concurrent workload affects wall time'],'stages':{}}
def save():
 q=p/'result.tmp';q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,p/'result.json')
def run(name,cmd,via_shell=False):
 d['state']=name;save();t=time.monotonic()
 with (p/(name+'.log')).open('w') as f:
  if via_shell:r=subprocess.run(['bash','-c','source /tools/Xilinx/Vitis/2024.2/settings64.sh && '+cmd],cwd=p,stdout=f,stderr=subprocess.STDOUT)
  else:r=subprocess.run([str(x) for x in cmd],cwd=p,stdout=f,stderr=subprocess.STDOUT)
 d['stages'][name]={'exit_code':r.returncode,'wall_seconds':time.monotonic()-t};save()
 if r.returncode:raise RuntimeError(name+' exit '+str(r.returncode))
save()
try:
 tb="""#include <ap_int.h>
#include <iostream>
void prefix(ap_int<32> out[8][128]);
int main(){
 int wrong=0;
 for(int t=0;t<3;t++){
  ap_int<32> out[8][128];
  for(int c=0;c<8;c++) for(int j=0;j<128;j++) out[c][j]=(t-1)*300+100*c+j;
  prefix(out);
  for(int c=0;c<8;c++) for(int j=0;j<128;j++){
   int want=2*((t-1)*300+100*c)+j,got=out[c][j].to_int();
   if(got!=want){if(wrong<4)std::cout<<t<<","<<c<<","<<j<<" expected="<<want<<" got="<<got<<"\\n";wrong++;}
  }
 }
 std::cout<<"mismatches="<<wrong<<"/3072\\n";return wrong!=0;
}
"""
 (p/'tb.cpp').write_text(tb)
 run('dse',[eng/'scalehls-status-opt',source,f'-scalehls-dse-pipeline=top-func=prefix target-spec={cfg}','-o',p/'dse.mlir'])
 d['fallback_seen']='skipping DSE after unsafe loop; restored original function' in (p/'dse.log').read_text(errors='replace')
 if not d['fallback_seen']:raise RuntimeError('DSE rollback was not exercised')
 run('translate',[eng/'scalehls-status-translate','--scalehls-emit-hlscpp',p/'dse.mlir','-o',p/'design.cpp'])
 d['design_sha256']=hashlib.sha256((p/'design.cpp').read_bytes()).hexdigest()
 run('native_compile',['g++','-O0','-Wno-unknown-pragmas','-I','/tools/Xilinx/Vitis/2024.2/include',p/'design.cpp',p/'tb.cpp','-o',p/'native'])
 run('native_run',[p/'native'])
 if 'mismatches=0/3072' not in (p/'native_run.log').read_text():raise RuntimeError('native mismatches')
 (p/'hls_config.cfg').write_text('''part=xc7z020clg400-1
[hls]
clock=40ns
flow_target=vivado
syn.file=design.cpp
syn.top=prefix
tb.file=tb.cpp
''')
 run('csim','vitis-run --mode hls --config hls_config.cfg --work_dir prefix --csim',True)
 if 'mismatches=0/3072' not in (p/'csim.log').read_text(errors='replace'):raise RuntimeError('csim output mismatch')
 run('csynth','v++ --compile --mode hls --config hls_config.cfg --work_dir prefix',True)
 if not (p/'prefix/hls/syn').is_dir():raise RuntimeError('csynth prerequisite missing')
 vals={}
 for line in (p/'hls_config.cfg').read_text().splitlines():
  if '=' in line:
   k,v=line.split('=',1);vals[k.strip()]=v.strip()
 if not vals.get('cosim.argv') and vals.get('csim.argv'):
  with (p/'hls_config.cfg').open('a') as f:f.write('cosim.argv='+vals['csim.argv']+'\n')
 run('cosim','vitis-run --mode hls --config hls_config.cfg --work_dir prefix --cosim',True)
 reports=list((p/'prefix/hls').rglob('*cosim.rpt'));log=(p/'cosim.log').read_text(errors='replace')
 d['cosim_reports']=[str(x.relative_to(p)) for x in reports]
 d['cosim_pass']=any('Pass' in x.read_text(errors='replace') for x in reports) and 'mismatches=0/3072' in log
 d['state']='passed' if d['cosim_pass'] else 'needs_report_review'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
