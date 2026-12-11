from pathlib import Path
import hashlib,json,re
p=Path(__file__).resolve().parent
fw=p/'project/firmware'
header=fw/'nnet_utils/nnet_multithreshold.h'
code=header.read_text()
for part in ('while (low<high)', 'x[c*CONFIG_T::spatial+i] >= t[tc*CONFIG_T::steps+mid]', 'low=mid+1', 'int(low)+CONFIG_T::out_bias'):
 assert part in code,part
params=(fw/'parameters.h').read_text()
pairs=[(20,'th20',8,0),(22,'th22',1,0),(25,'th25',8,0),(29,'th29',8,-128),
       (31,'th31',1,0),(33,'th33',1,0),(36,'th36',8,0),(40,'th40',8,-128),(42,'th42',1,0)]
def modeled(ts,x):
 low=0;high=len(ts)
 while low<high:
  mid=(low+high)//2
  if x>=ts[mid]: low=mid+1
  else: high=mid
 return low
result={'scope':'Models generated threshold binary search on actual constants and each integer boundary, comparing to independent count of thresholds <= input. Checks finite boundary representatives, not formal C++ or RTL proof.',
        'header_sha256':hashlib.sha256(header.read_bytes()).hexdigest(),'arrays':{}}
for config,name,channels,bias in pairs:
 pattern=r'struct config'+str(config)+r'\s*:[^{]*\{([^}]+)\};'
 m=re.search(pattern,params);assert m,config
 body=m.group(1)
 assert re.search(r'threshold_channels='+str(channels)+r'\b',body)
 assert re.search(r'steps=255\b',body)
 assert re.search(r'out_bias='+str(bias)+r'\s*;',body)
 vals=list(map(int,re.findall(r'-?\d+', (fw/'weights'/(name+'.txt')).read_text())))
 assert len(vals)==channels*255
 cases=0
 for c in range(channels):
  ts=vals[c*255:(c+1)*255]
  assert all(a<=b for a,b in zip(ts,ts[1:])),(name,c)
  xs={-2147483648,2147483647}
  for threshold in ts:xs.update((threshold-1,threshold,threshold+1))
  for x in xs:
   got=modeled(ts,x)+bias
   want=sum(x>=t for t in ts)+bias
   assert got==want,(name,c,x,got,want)
   assert bias<=got<=bias+255
   cases+=1
 result['arrays'][name]={'channels':channels,'boundary_cases':cases,'bias':bias}
result['boundary_cases_total']=sum(v['boundary_cases'] for v in result['arrays'].values())
(p/'threshold_boundaries_result.json').write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
