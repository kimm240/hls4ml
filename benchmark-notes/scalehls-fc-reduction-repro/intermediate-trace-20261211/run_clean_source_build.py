from pathlib import Path
import json,subprocess,time,os,tarfile,hashlib,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
engine=root/'engines/scalehls-reduction-private'
p=root/'engines/scalehls-provenance-clean-20261211'
record=root/'timing/scalehls_provenance_clean_build_20261211.json'
patch=root/'rf/scalehls_stable_read_fc_freshcompile_20261211/compiler_worktree.patch'
d={'state':'preparing','scope':'Clean isolated source archive + recorded worktree patch; build current experimental ScaleHLS opt and translator in memory-capped container','limits':'3 GiB container memory and swap total, two CPUs, one build job','limitations':['compiled compiler still needs full RF equivalence recheck','patch bundles several experimental changes']}
def save():
 q=record.with_suffix('.tmp');q.write_text(json.dumps(d,indent=2)+'\n');os.replace(q,record)
save()
try:
 assert not p.exists()
 p.mkdir()
 head=subprocess.check_output(['git','-C',str(engine),'rev-parse','HEAD'],text=True).strip()
 d.update(base_commit=head,patch_sha256=hashlib.sha256(patch.read_bytes()).hexdigest())
 archive=subprocess.Popen(['git','-C',str(engine),'archive','HEAD'],stdout=subprocess.PIPE)
 unpack=subprocess.run(['tar','-x','-C',str(p)],stdin=archive.stdout)
 archive.stdout.close();rc=archive.wait()
 if rc or unpack.returncode:raise RuntimeError('archive failed')
 subprocess.run(['git','apply','--check',str(patch)],cwd=p,check=True)
 subprocess.run(['git','apply',str(patch)],cwd=p,check=True)
 for rel,old,new in [('tools/scalehls-opt/CMakeLists.txt','scalehls-opt','scalehls-prov-opt'),('tools/scalehls-translate/CMakeLists.txt','scalehls-translate','scalehls-prov-translate')]:
  f=p/rel;s=f.read_text();s=s.replace(old+'.cpp','__SOURCE__').replace(old,new).replace('__SOURCE__',old+'.cpp');f.write_text(s)
 build='set -eu; cmake -G Ninja -S /work/scalehls-provenance-clean-20261211 -B /work/scalehls-provenance-clean-20261211/build -DMLIR_DIR=/work/scalehls/build-benchmark/lib/cmake/mlir -DLLVM_DIR=/work/scalehls/build-benchmark/lib/cmake/llvm -DCMAKE_BUILD_TYPE=Release -DLLVM_ENABLE_ASSERTIONS=ON -DLLVM_USE_LINKER=lld -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++; ninja -C /work/scalehls-provenance-clean-20261211/build -j1 scalehls-prov-opt scalehls-prov-translate'
 cmd=['sudo','-n','docker','run','--rm','--name','scalehls-provenance-clean-20261211','--user','1000:1000','--memory','3g','--memory-swap','3g','--cpus','2','-v',str(root/'engines')+':/work','-w','/work/scalehls-provenance-clean-20261211','scalehls-bench:local','bash','-c',build]
 d.update(state='building',start_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()));save();t=time.monotonic()
 with (p/'build.log').open('w') as f:
  r=subprocess.run(cmd,text=True,stdout=f,stderr=subprocess.STDOUT)
 d.update(build_wall_seconds=time.monotonic()-t,exit_code=r.returncode)
 if r.returncode:raise RuntimeError('container build failed')
 for label,name in [('optimizer','scalehls-prov-opt'),('translator','scalehls-prov-translate')]:
  f=p/'build/bin'/name; d[label+'_sha256']=hashlib.sha256(f.read_bytes()).hexdigest()
 d['state']='completed'
except Exception as e:d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
save()
