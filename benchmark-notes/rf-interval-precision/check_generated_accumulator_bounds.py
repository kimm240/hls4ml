from pathlib import Path
import hashlib,json,re
p=Path(__file__).resolve().parent
fw=p/'project/firmware'
param=(fw/'parameters.h').read_text()
defines=(fw/'defines.h').read_text()
cpp=(fw/'rfint.cpp').read_text()
def read(name):
 return list(map(int,re.findall(r'-?\d+', (fw/'weights'/(name+'.txt')).read_text())))
def interval(ws,lo,hi,bias=0):
 l=h=bias
 for w in ws:
  xs=(0,w*lo,w*hi);l+=min(xs);h+=max(xs)
 return l,h
def signed_bits(lo,hi):
 return next(n for n in range(1,129) if -(1<<(n-1))<=lo and hi<(1<<(n-1)))
def typecheck(typedef,width):
 assert re.search(r'typedef ap_int<'+str(width)+r'> '+re.escape(typedef)+r';',defines),typedef
def config_bias(index,steps,bias):
 s=re.search(r'struct config'+str(index)+r'\s*:[^{]*\{([^}]+)\};',param).group(1)
 assert re.search(r'steps='+str(steps)+r'\b',s)
 assert re.search(r'out_bias='+str(bias)+r'\s*;',s)
for index,bias in [(20,0),(22,0),(25,0),(29,-128),(31,0),(33,0),(36,0),(40,-128),(42,0)]:
 config_bias(index,255,bias)
entries=[(48,2,-128,127,0),(49,8,0,255,1),(50,8,0,255,2),(51,8,0,255,3),(52,8,0,255,4)]
result={'scope':'Conservative intervals using generated HLS constants and types; assumes graph edges and threshold output range stated below, and modeled generated kernel indexing. Not formal verification or RTL evidence.',
 'assumptions':['input is signed INT8','threshold low is 0..255 and configured bias is 0 or -128',
 'conv 49/50/51/52 inputs each follow a zero-bias threshold and layout-only transpose',
 'dense input follows zero-bias threshold 42 and layout-only reshape',
 'individual input values are independently bounded; zero included for padding and partial sums',
 'Resource kernels use the validated output-major weight indexing'],
 'layers':{}}
for index,ch,lo,hi,order in entries:
 typecheck('conv2d_conv_'+str(order)+'_accum_t',19)
 ws=read('w'+str(index));bs=read('b'+str(index))
 assert len(ws)==8*ch*3 and bs==[0]*8
 assert 'Conv2D_Conv_'+str(order) in cpp
 vals=[interval(ws[o*ch*3:(o+1)*ch*3],lo,hi,bs[o]) for o in range(8)]
 l=min(x[0] for x in vals);h=max(x[1] for x in vals);n=signed_bits(l,h)
 assert n<=19
 result['layers']['conv'+str(index)]={'lower':l,'upper':h,'required_signed_bits':n,'configured_bits':19}
typecheck('dense_matmul_0_accum_t',25)
ws=read('w47');bias=read('b47'); assert len(ws)==1024*11 and bias==[0]*11
vals=[interval(ws[o*1024:(o+1)*1024],0,255,bias[o]) for o in range(11)]
l=min(x[0] for x in vals);h=max(x[1] for x in vals);n=signed_bits(l,h)
assert n<=25
result['layers']['dense47_before_output_bias']={'lower':l,'upper':h,'required_signed_bits':n,'configured_bits':25}
result['input_sha256']={str(f.relative_to(fw)):hashlib.sha256(f.read_bytes()).hexdigest() for f in [fw/'parameters.h',fw/'defines.h',fw/'rfint.cpp']+[fw/'weights'/(n+'.txt') for n in ('w48','w49','w50','w51','w52','w47')]}
(p/'generated_accumulator_bounds.json').write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
