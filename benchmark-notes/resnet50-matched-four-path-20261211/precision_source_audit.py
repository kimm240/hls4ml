from pathlib import Path
import hashlib,json,re,time,datetime
base=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison')
a=base/'hls4ml_fixed_names/generated_compact_fixed24/firmware'
b=base/'hls4ml_real_satellite_fixed32_diagnostic_20261210/firmware'
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()
def fs(p):return {str(x.relative_to(p)):x for x in p.rglob('*') if x.is_file()}
t=time.monotonic();one=fs(a);two=fs(b)
onlya=sorted(one.keys()-two.keys());onlyb=sorted(two.keys()-one.keys())
changed=[];equal=0
for k in sorted(one.keys()&two.keys()):
 if sha(one[k])!=sha(two[k]):changed.append(k)
 else:equal+=1
pattern=re.compile(r'^typedef ap_fixed<([^>]+)>\s+(\w+);\s*$',re.M)
ad=dict((name,typ) for typ,name in pattern.findall((a/'defines.h').read_text()))
bd=dict((name,typ) for typ,name in pattern.findall((b/'defines.h').read_text()))
types=[{'name':k,'fixed24':ad[k],'fixed32':bd[k]} for k in sorted(ad.keys()&bd.keys()) if ad[k]!=bd[k]]
out={'state':'completed','created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'scope':'Byte comparison of two generated firmware source trees, excluding built Csim binaries','files_equal':equal,'files_changed':changed,'only_fixed24':onlya,'only_fixed32':onlyb,'changed_typedef_count':len(types),'changed_typedefs':types,'fixed24_defines_sha256':sha(a/'defines.h'),'fixed32_defines_sha256':sha(b/'defines.h'),'wall_seconds':time.monotonic()-t,'limits':['Only firmware files compared; build environment and generated binaries may differ','Exact causal contribution of individual type changes not measured','Single-input C simulation comparison, no accuracy or FPGA latency claim']}
p=base/'hls4ml_precision_source_audit_20261211';p.mkdir(exist_ok=True);(p/'result.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='changed_typedefs'},indent=2))
