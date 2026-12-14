from pathlib import Path
import json,shlex,hashlib,time
p=Path(__file__).parent;b=p.parent;t=time.monotonic()
project=b/"realcal_full_stitched_rtlsim_20261212/work/rtlsim_resnet50_finn_wrapper_24axje22/rtlsim.prj"
v=json.loads((b/"realcal_verilator_memory_manifest2_20261214/manifest.json").read_text())
veri={x["path"] for x in v["files"]}
xs=set();dynamic=[];missing_source=[];files=0
for line in project.read_text().splitlines():
 parts=shlex.split(line)
 if len(parts)<3:continue
 source=Path(parts[2])
 if not source.is_file():missing_source.append(str(source));continue
 files+=1
 with source.open(errors="replace") as f:
  for row in f:
   for name in ("$readmemh(","$readmemb("):
    if name not in row:continue
    frag=row.split(name,1)[1].split(chr(34))
    if len(frag)>=3 and frag[0].strip()=="":xs.add(frag[1])
    else:dynamic.append({"source":str(source),"kind":"dynamic_or_multiline"})
common=veri&xs
only_v=sorted(veri-xs);only_x=sorted(xs-veri)
out={"scope":"literal readmem paths in listed XSim project sources versus generated Verilator literal paths; XSim source list contains potentially uninstantiated modules; dynamic and parameter paths not resolved; no proof of loaded bytes",
 "xsim_source_files":files,"missing_xsim_sources":missing_source,"xsim_literal_unique":len(xs),
 "verilator_literal_unique":len(veri),"common_literal_paths":len(common),"verilator_only_paths":only_v,
 "xsim_only_paths":only_x,"dynamic_or_multiline_count":len(dynamic),
 "dynamic_or_multiline_sample":dynamic[:20],"elapsed_seconds":time.monotonic()-t}
(p/"result.json").write_text(json.dumps(out,indent=2)+chr(10))
print(json.dumps({k:(len(v) if k.endswith("_paths") and isinstance(v,list) else v) for k,v in out.items() if k not in ["dynamic_or_multiline_sample"]},indent=2))
