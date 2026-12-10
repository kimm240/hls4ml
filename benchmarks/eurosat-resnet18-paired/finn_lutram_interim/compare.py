import json, xml.etree.ElementTree as E
from pathlib import Path
root=Path('/home/user/ai-toolchain-benchmark-20261208')
rows={}
for i in (7,8):
 name=f'MVAU_hls_{i}'
 rows[name]={}
 for mode in ('lowpe','lowpe_lutram'):
  base=root/f'finn_build_eurosat_perchannel_{mode}'
  ps=list(base.glob(f'code_gen_ipgen_{name}_*/project_{name}/sol1/syn/report/{name}_csynth.xml'))
  if len(ps)!=1:raise RuntimeError((mode,name,len(ps)))
  e=E.parse(ps[0]).getroot()
  rows[name][mode]={k:int(e.findtext('.//AreaEstimates/Resources/'+k)) for k in ('LUT','FF','BRAM_18K','DSP')}
r={'scope':'two matched standalone HLS IP estimates; not a complete model or placement','target':'xczu7ev-ffvc1156-2-e','rows':rows,
   'lutram_two_ip_lut_sum':sum(x['lowpe_lutram']['LUT'] for x in rows.values()),
   'device_lut_count':230400}
Path(__file__).with_name('result.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
