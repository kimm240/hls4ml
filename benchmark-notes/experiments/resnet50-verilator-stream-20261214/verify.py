from pathlib import Path
import json,hashlib,sys,time
p=Path(__file__).parent
data=json.loads((p/"manifest.json").read_text())
if data["state"]!="passed" or data["unique_paths"]==0:raise SystemExit("invalid baseline manifest")
bad=[];t=time.monotonic()
for item in data["files"]:
 f=Path(item["path"])
 if not f.is_file():bad.append({"path":str(f),"reason":"missing"});continue
 h=hashlib.sha256()
 with f.open("rb") as inp:
  for block in iter(lambda:inp.read(1024*1024),b""):h.update(block)
 if h.hexdigest()!=item["sha256"]:bad.append({"path":str(f),"reason":"hash_changed"})
print(json.dumps({"files":len(data["files"]),"bad":bad,"seconds":time.monotonic()-t},indent=2))
sys.exit(1 if bad else 0)
