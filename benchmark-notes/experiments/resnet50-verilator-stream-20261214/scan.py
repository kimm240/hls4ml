from pathlib import Path
import hashlib,json,time,os,datetime,re
p=Path(__file__).parent
obj=p.parent/"realcal_verilator5_build_probe_20261214/obj_dir"
t=time.monotonic()
items={};unknown=[];source_count=0;calls=0
for src in obj.glob("*.cpp"):
 source_count+=1
 with src.open(errors="replace") as f:
  for line in f:
   if "VL_READMEM_N(" not in line:continue
   calls+=line.count("VL_READMEM_N(")
   parts=line.split(chr(34))
   if len(parts)<3:unknown.append(str(src));continue
   name=parts[1];items[name]=items.get(name,0)+1
data=[]
for name,count in sorted(items.items()):
 file=Path(name);v={"path":name,"references":count,"absolute":file.is_absolute(),"exists":file.is_file()}
 if v["exists"]:
  h=hashlib.sha256()
  with file.open("rb") as inp:
   for chunk in iter(lambda:inp.read(1024*1024),b""):h.update(chunk)
  v.update(bytes=file.stat().st_size,sha256=h.hexdigest())
 data.append(v)
result={"state":"passed" if not unknown and all(x["absolute"] and x["exists"] for x in data) and calls else "review",
"scope":"VL_READMEM_N paths visible in generated Verilator C++; not a proof of all weights or XSim equivalence",
"source_count":source_count,"readmem_calls":calls,"unique_paths":len(data),"missing_paths":sum(not x["exists"] for x in data),
"relative_paths":sum(not x["absolute"] for x in data),"unparsed_calls":len(unknown),"files":data,
"wall_seconds":time.monotonic()-t,"finish_utc":datetime.datetime.now(datetime.timezone.utc).isoformat()}
(p/"manifest.json").write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps({k:v for k,v in result.items() if k!="files"}))
