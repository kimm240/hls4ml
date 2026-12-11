from pathlib import Path
import hashlib,json,os,shutil,subprocess,time,traceback
p=Path(__file__).resolve().parent;rf=p.parent;src=rf/"scalehls_fc_interchange_multitrace_20261211";out=p/"result.json"
d={"state":"preparing","scope":"manual post-generated C++ patch of two first-convolution threshold-base expressions; one RF frame, five native array traces; no compiler fix, RTL or FPGA", "hypothesis":"even/odd channel threshold base incorrectly carried across spatial tiles", "limitations":["the two edited lines are generated-code specific, not a general compiler fix", "array mapping inferred from allocation and last writes", "single sample cannot establish correctness"]}
def save():
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
save()
try:
 s=(src/"generated_trace.cpp").read_text();a="int v18 = ((v12 * 16) == 0) ? v16 : v17;";b="int v2072 = ((v12 * 16) == 0) ? v2071 : v18;";assert s.count(a)==1 and s.count(b)==1;s=s.replace(a,"int v18 = v16;").replace(b,"int v2072 = v2071;");(p/"generated_trace.cpp").write_text(s)
 for n in ("generated_tb.cpp","input.txt","reference_trace.txt","reference_out.txt"):shutil.copy2(src/n,p/n)
 d["input_sha256"]=hashlib.sha256((p/"input.txt").read_bytes()).hexdigest();d["state"]="compiling";save();t=time.monotonic()
 cmd=["g++","-O0","-Wno-unknown-pragmas","-I","/tools/Xilinx/Vitis/2024.2/include",str(p/"generated_trace.cpp"),str(p/"generated_tb.cpp"),"-o",str(p/"generated")]
 with (p/"compile.log").open("w") as f:rc=subprocess.run(cmd,cwd=p,stdout=f,stderr=subprocess.STDOUT).returncode
 d.update(compile_exit=rc,compile_wall_seconds=time.monotonic()-t);save()
 if rc:raise RuntimeError("compile exit "+str(rc))
 d["state"]="running";save()
 with (p/"input.txt").open("rb") as i,(p/"generated_out.txt").open("wb") as o,(p/"generated_trace.txt").open("wb") as e:rc=subprocess.run([str(p/"generated")],stdin=i,stdout=o,stderr=e,cwd=p).returncode
 if rc:raise RuntimeError("generated run exit "+str(rc))
 def read(label):
  x={}
  for line in (p/(label+"_trace.txt")).read_text().splitlines():
   if line.startswith("TRACE "):
    _,name,c,j,v=line.split();x[(name,int(c),int(j))]=int(v)
  assert len(x)==5120;return x
 a=read("reference");b=read("generated");layers={}
 for name in ("head","a","b","r1","r2"):
  keys=[k for k in a if k[0]==name];assert len(keys)==1024;diff=[(k,a[k],b[k]) for k in sorted(keys) if a[k]!=b[k]]
  layers[name]={"total":1024,"matched":1024-len(diff),"mismatched":len(diff),"max_abs_error":max((abs(x-y) for _,x,y in diff),default=0),"first_mismatches":[{"channel":k[1],"position":k[2],"reference":x,"generated":y} for k,x,y in diff[:5]]}
 refout=[int(x) for x in (p/"reference_out.txt").read_text().split()];got=[int(x) for x in (p/"generated_out.txt").read_text().split()];assert len(refout)==len(got)==11
 d.update(state="completed",layers=layers,output_matched=sum(x==y for x,y in zip(refout,got)),output_total=11,reference_output=refout,generated_output=got)
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save();print(json.dumps(d,indent=2));raise SystemExit(0 if d["state"]=="completed" else 1)
