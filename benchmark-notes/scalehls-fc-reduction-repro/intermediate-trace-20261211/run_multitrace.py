from pathlib import Path
import hashlib,json,os,shutil,subprocess,time,traceback
p=Path(__file__).resolve().parent;rf=p.parent;src=rf/"scalehls_integer8_fc_interchange_lower_20261210";ref=rf/"scalehls_integer8_fc_interchange_20261210";out=p/"result.json"
pairs=(("head","v7"),("a","v6"),("b","v5"),("r1","v4"),("r2","v3"))
d={"state":"preparing","scope":"one RF frame; compare five 8x128 arrays immediately before FC in generated native C++ and original source; names mapped by allocation and last-write inspection, not formal provenance", "limitations":["single input does not establish general correctness", "a and b reflect their final reused values, not first residual block", "instrumentation timings are not FPGA performance"]}
def save():
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
save()
try:
 gen=(src/"generated.cpp").read_text();needle="  ap_int<32> v77351[11] =";assert gen.count(needle)==1
 for _,v in pairs:assert "ap_int<16> "+v+"[8][128]" in gen
 lines=["  for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << \"TRACE "+name+" \" << c << \" \" << j << \" \" << "+var+"[c][j].to_int() << \"\\n\";\n" for name,var in pairs]
 (p/"generated_trace.cpp").write_text("#include <iostream>\n"+gen.replace(needle,"".join(lines)+needle))
 origin=(ref/"rf_integer8.cpp").read_text();needle="    int32_t accum[11];";assert origin.count(needle)==1
 lines=["    for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << \"TRACE "+name+" \" << c << \" \" << j << \" \" << int("+name+"[c][j]) << \"\\n\";\n" for name,_ in pairs]
 (p/"reference_trace.cpp").write_text("#include <iostream>\n"+origin.replace(needle,"".join(lines)+needle));shutil.copy2(ref/"weights.h",p/"weights.h");shutil.copy2(src/"rf_patched_tb.cpp",p/"generated_tb.cpp")
 line=(rf/"direct_integer8_finn_matched_20261210/native_220_inputs.txt").read_text().splitlines()[0];assert len(line.split())==256;(p/"input.txt").write_text(line+"\n");d["input_sha256"]=hashlib.sha256((p/"input.txt").read_bytes()).hexdigest()
 for label,cmd in (("reference_compile",["g++","-O0",str(p/"reference_trace.cpp"),str(p/"reference_tb.cpp"),"-o",str(p/"reference")]),("generated_compile",["g++","-O0","-Wno-unknown-pragmas","-I","/tools/Xilinx/Vitis/2024.2/include",str(p/"generated_trace.cpp"),str(p/"generated_tb.cpp"),"-o",str(p/"generated")])):
  d["state"]=label;save();t=time.monotonic()
  with (p/(label+".log")).open("w") as log:rc=subprocess.run(cmd,cwd=p,stdout=log,stderr=subprocess.STDOUT).returncode
  d[label+"_wall_seconds"]=time.monotonic()-t;d[label+"_exit"]=rc;save()
  if rc:raise RuntimeError(label+" exit "+str(rc))
 for label in ("reference","generated"):
  d["state"]=label+"_run";save()
  with (p/"input.txt").open("rb") as i,(p/(label+"_out.txt")).open("wb") as o,(p/(label+"_trace.txt")).open("wb") as e:rc=subprocess.run([str(p/label)],stdin=i,stdout=o,stderr=e,cwd=p).returncode
  if rc:raise RuntimeError(label+" exit "+str(rc))
 def read(label):
  x={}
  for line in (p/(label+"_trace.txt")).read_text().splitlines():
   if line.startswith("TRACE "):
    _,name,c,j,v=line.split();x[(name,int(c),int(j))]=int(v)
  assert len(x)==5120;return x
 a=read("reference");b=read("generated");layers={}
 for name,var in pairs:
  keys=[k for k in a if k[0]==name];assert len(keys)==1024;diff=[(k,a[k],b[k]) for k in sorted(keys) if a[k]!=b[k]]
  layers[name]={"generated_array":var,"total":1024,"matched":1024-len(diff),"mismatched":len(diff),"max_abs_error":max((abs(x-y) for _,x,y in diff),default=0),"first_mismatches":[{"channel":k[1],"position":k[2],"reference":x,"generated":y} for k,x,y in diff[:5]]}
 d.update(state="completed",layers=layers,reference_output=(p/"reference_out.txt").read_text().strip(),generated_output=(p/"generated_out.txt").read_text().strip())
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save();print(json.dumps(d,indent=2));raise SystemExit(0 if d["state"]=="completed" else 1)
