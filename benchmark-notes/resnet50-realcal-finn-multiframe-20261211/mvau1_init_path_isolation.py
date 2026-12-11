from pathlib import Path
import shutil,subprocess,sys,os,json,time,datetime,hashlib
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn/realcal_mvau1_single_pixel_rtlsim_20261211')
src=root/'work/rtlsim_MVAU_hls_1_vb0r5_5t'
out=root/'init_path_isolation';out.mkdir(exist_ok=True)
dat=next(src.glob('*.dat'));cases=[]
worker='''import sys
from finn import xsi
sim=xsi.load_sim_obj(sys.argv[1],"xsim.dir/MVAU_hls_1/xsimk.so")
sim.do_reset()
print("LOADED_AND_RESET")
'''
workerpath=out/'worker.py';workerpath.write_text(worker)
for name,at_sim,cwd_sim,at_cwd in [('none_root',False,False,False),('dat_sim_cwd_root',True,False,False),('dat_sim_cwd_sim',True,True,False),('dat_cwd_root',False,False,True),('none_sim',False,True,False)]:
 t=time.monotonic();folder=out/name;sim=folder/'sim';cwd=folder/'cwd'
 if folder.exists():shutil.rmtree(folder)
 shutil.copytree(src,sim);cwd.mkdir()
 for f in sim.glob('*.dat'):f.unlink()
 if at_sim:shutil.copy2(dat,sim/dat.name)
 if at_cwd:shutil.copy2(dat,cwd/dat.name)
 actual_cwd=sim if cwd_sim else cwd
 proc=subprocess.run([sys.executable,str(workerpath),str(sim)],cwd=actual_cwd,text=True,capture_output=True,timeout=45)
 cases.append({'name':name,'dat_in_simdir':at_sim,'cwd_is_simdir':cwd_sim,'dat_in_external_cwd':at_cwd,'exit_code':proc.returncode,'success':proc.returncode==0 and 'LOADED_AND_RESET' in proc.stdout,'seconds':time.monotonic()-t,'stdout_tail':proc.stdout[-500:],'stderr_tail':proc.stderr[-900:]})
result={'state':'completed','scope':'Isolate filesystem setup required to load and reset previously compiled single MVAU XSI snapshot','source_snapshot':str(src),'dat_sha256':hashlib.sha256(dat.read_bytes()).hexdigest(),'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'cases':cases,'limits':['only simulator load and reset, no output comparison','each case executes in its own process','single snapshot, one tool version; not general FINN proof','does not isolate all process environment variables']}
(out/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
