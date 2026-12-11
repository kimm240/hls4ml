from pathlib import Path
import re,shutil,json,hashlib
root=Path('/home/user/ai-toolchain-benchmark-20261208/rf');src=root/'hls4ml_rf_resource6b_zynq_20261210';dst=root/'hls4ml_rf_static_transpose_20261211'
if dst.exists():raise SystemExit('refusing overwrite')
dst.mkdir();shutil.copytree(src/'project',dst/'project',ignore=shutil.ignore_patterns('rfint_prj','vitis_hls.log','csim_results.log'))
for name in ('prepare_csim.py','check_csim.py','run_csim.sh'):shutil.copy2(src/name,dst/name)
f=dst/'project/firmware/rfint.cpp';s=f.read_text();p=(dst/'project/firmware/parameters.h').read_text()
pattern=r'nnet::transpose<\s*(\w+)\s*,\s*(\w+)\s*,\s*(config\d+)\s*>\((\w+),\s*(\w+)\);'
found=list(re.finditer(pattern,s));assert len(found)==9,len(found)
functions=[];mapping=[]
for match in found:
 inp,out,cfg,_,_=match.groups()
 def get(suffix):
  m=re.search(r'unsigned\s+'+cfg+'_'+suffix+r'\[\d+\]\s*=\s*\{([^}]+)\}',p)
  if not m:raise ValueError((cfg,suffix))
  return [int(x.strip()) for x in m.group(1).split(',')]
 shape=get('to_shape');strides=get('perm_strides');n=1
 for x in shape:n*=x
 indices=[]
 for i in range(n):
  j=i;idx=0
  for size,stride in zip(shape[::-1],strides[::-1]):idx+=(j%size)*stride;j//=size
  indices.append(idx)
 if sorted(indices)!=list(range(n)):raise ValueError((cfg,'not a permutation'))
 body='\n'.join(f'    out[{i}] = in[{j}];' for i,j in enumerate(indices))
 functions.append(f'static void static_transpose_{cfg}(const {inp} in[{n}], {out} out[{n}]) {{\n    #pragma HLS INLINE\n{body}\n}}\n')
 mapping.append({'config':cfg,'shape':shape,'strides':strides,'elements':n,'index_sha256':hashlib.sha256(','.join(map(str,indices)).encode()).hexdigest()})
s=pattern and re.sub(pattern,lambda m:f'static_transpose_{m.group(3)}({m.group(4)}, {m.group(5)});',s)
s=s.replace('\n\nvoid rfint(', '\n\n'+'\n'.join(functions)+'\nvoid rfint(',1)
f.write_text(s);(dst/'mapping.json').write_text(json.dumps(mapping,indent=2)+'\n')
print('GENERATED_STATIC_TRANSPOSES',len(mapping),sum(x['elements'] for x in mapping))
