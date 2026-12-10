from pathlib import Path
import json,re,time
root=Path(__file__).resolve().parent
fw=root/'generated/firmware'
params=(fw/'parameters.h').read_text()
configs={}
for m in re.finditer(r'struct config(\d+) : nnet::conv2d_config \{(.*?)\n\};',params,re.S):
 v=dict(re.findall(r'static const unsigned (\w+) = (\d+);',m.group(2)))
 keys=('in_height','in_width','n_chan','filt_height','filt_width','stride_height','stride_width','pad_top','pad_left','out_height','out_width','n_partitions')
 if all(k in v for k in keys):configs[int(m.group(1))]={k:int(v[k]) for k in keys}
class_re=re.compile(r'class fill_buffer_(\d+)\s*:')
part_re=re.compile(r'if \(partition ==\s*(\d+)\)')
assign_re=re.compile(r'buffer\[(\d+)\]\[(\d+)\]\s*=\s*(?:data\[(\d+)\]|(0))\s*;')
results={};current=None;part=None;start=time.monotonic()
with (fw/'nnet_utils/nnet_code_gen.h').open() as f:
 for line in f:
  cm=class_re.search(line)
  if cm:
   current=int(cm.group(1));part=None
   assert current in configs,('missing config',current)
   assert current not in results,('duplicate class',current)
   results[current]={'partitions':set(),'assignments':0,'mismatches':0,'examples':[],'seen':set()}
  if current is None:continue
  pm=part_re.search(line)
  if pm:
   part=int(pm.group(1))
   assert part not in results[current]['partitions'],(current,part)
   results[current]['partitions'].add(part)
  c=configs[current]
  for match in assign_re.finditer(line):
   pixel=int(match.group(1));index=int(match.group(2));source=match.group(3)
   assert part is not None
   kh,rem=divmod(index,c['filt_width']*c['n_chan']);kw,ch=divmod(rem,c['n_chan'])
   assert pixel==0 and 0<=kh<c['filt_height'],(current,part,pixel,index)
   key=(part,index)
   assert key not in results[current]['seen'],(current,key)
   results[current]['seen'].add(key)
   oh,ow=divmod(part,c['out_width'])
   ih=oh*c['stride_height']+kh-c['pad_top'];iw=ow*c['stride_width']+kw-c['pad_left']
   expected=(ih*c['in_width']+iw)*c['n_chan']+ch if 0<=ih<c['in_height'] and 0<=iw<c['in_width'] else None
   actual=int(source) if source is not None else None
   if actual!=expected:
    results[current]['mismatches']+=1
    if len(results[current]['examples'])<5:results[current]['examples'].append([part,index,actual,expected])
   results[current]['assignments']+=1
  if line.startswith('};') and current is not None:current=None;part=None
assert set(results)==set(configs),(set(results),set(configs))
report={}
for k,c in configs.items():
 r=results[k]; expected_parts=c['out_height']*c['out_width']
 expected_items=expected_parts*c['filt_height']*c['filt_width']*c['n_chan']
 assert c['n_partitions']==expected_parts
 assert r['partitions']==set(range(expected_parts)),k
 assert r['assignments']==expected_items,(k,r['assignments'],expected_items)
 report[str(k)]={'partitions':len(r['partitions']),'assignments':r['assignments'],'mismatches':r['mismatches'],'examples':r['examples']}
result={'scope':'exhaustive input-buffer mapping comparison of generated 2D convolution buffers, not numeric/RTL equivalence','configs':report,'total_assignments':sum(v['assignments'] for v in report.values()),'total_mismatches':sum(v['mismatches'] for v in report.values()),'elapsed_seconds':time.monotonic()-start}
(root/'compact_codegen_mapping_check.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
if result['total_mismatches']:raise SystemExit(1)
