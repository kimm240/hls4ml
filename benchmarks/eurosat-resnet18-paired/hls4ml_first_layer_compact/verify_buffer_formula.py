import json,re
from pathlib import Path
p=Path(__file__).resolve().parent
partition_re=re.compile(r'if \(partition ==\s*(\d+)\)')
assignment_re=re.compile(r'buffer\[0\]\[(\d+)\]\s*=\s*(?:data\[(\d+)\]|(0))\s*;')
count=0; cases=0; bad=[]; current=None; seen={}
with (p/'nnet_first_codegen.h').open() as f:
 for line in f:
  pm=partition_re.search(line)
  if pm:
   current=int(pm.group(1));cases+=1
   assert current not in seen
   seen[current]=set()
  for match in assignment_re.finditer(line):
   idx=int(match.group(1)); source=match.group(2)
   assert idx not in seen[current]
   seen[current].add(idx)
   kh,rem=divmod(idx,7*3);kw,ch=divmod(rem,3)
   oh,ow=divmod(current,112)
   ih=2*oh+kh-3;iw=2*ow+kw-3
   expected=(ih*224+iw)*3+ch if 0<=ih<224 and 0<=iw<224 else None
   actual=int(source) if source is not None else None
   if actual!=expected and len(bad)<10:bad.append([current,idx,actual,expected])
   count+=1
assert cases==112*112 and count==112*112*7*7*3,(cases,count)
assert set(seen)==set(range(112*112)) and all(v==set(range(147)) for v in seen.values())
r={'scope':'static equivalence of first-layer buffer index assignments only; not arithmetic or full model',
   'partitions':cases,'assignments':count,'mismatches_first10':bad,'match':not bad}
(p/'buffer_formula_check.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps(r,indent=2))
if bad:raise SystemExit(1)
