from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,time,traceback
p=Path(__file__).resolve().parent;rf=p.parent;src=rf/"scalehls_integer8_fc_interchange_lower_20261210";ref=rf/"scalehls_integer8_fc_interchange_20261210";out=p/"result.json"
d={"state":"preparing","scope":"one identical RF integer input; trace 8x128 activations immediately before FC in ScaleHLS-generated C++ versus source reference; native CPU only; not RTL/FPGA", "limitations":["single frame locates a mismatch but cannot establish general correctness", "instrumentation is excluded from any performance claim", "reference and generated trace names are mapped by source inspection"]}
def save():
 q=out.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+"\n");os.replace(q,out)
save()
try:
 gen=(src/"generated.cpp").read_text();needle="  ap_int<32> v77351[11] =";assert gen.count(needle)==1 and "ap_int<16> v3[8][128]" in gen
 trace="  for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << \"TRACE \" << c << \" \" << j << \" \" << v3[c][j].to_int() << \"\\n\";\n"
 gen="#include <iostream>\n"+gen.replace(needle,trace+needle);(p/"generated_trace.cpp").write_text(gen)
 origin=(ref/"rf_integer8.cpp").read_text();needle="    int32_t accum[11];";assert origin.count(needle)==1
 trace="    for(int c=0;c<8;++c) for(int j=0;j<128;++j) std::cerr << \"TRACE \" << c << \" \" << j << \" \" << int(r2[c][j]) << \"\\n\";\n"
 (p/"reference_trace.cpp").write_text("#include <iostream>\n"+origin.replace(needle,trace+needle));shutil.copy2(ref/"weights.h",p/"weights.h");shutil.copy2(src/"rf_patched_tb.cpp",p/"generated_tb.cpp")
 assert (p/"reference_tb.cpp").is_file()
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
    _,c,j,v=line.split();x[(int(c),int(j))]=int(v)
  assert len(x)==1024;return x
 a=read("reference");b=read("generated");diff=[(k,a[k],b[k]) for k in sorted(a) if a[k]!=b[k]]
 d.update(state="completed",trace_total=1024,trace_matched=1024-len(diff),trace_mismatched=len(diff),max_abs_error=max((abs(x-y) for _,x,y in diff),default=0),first_mismatches=[{"channel":k[0],"position":k[1],"reference":x,"generated":y} for k,x,y in diff[:12]],reference_output=(p/"reference_out.txt").read_text().strip(),generated_output=(p/"generated_out.txt").read_text().strip())
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save();print(json.dumps(d,indent=2));raise SystemExit(0 if d["state"]=="completed" else 1)
