from pathlib import Path
import hashlib,json,re
p=Path(__file__).resolve().parent
fw=p/'project/firmware'
params=(fw/'parameters.h').read_text()
buffers=(fw/'nnet_utils/nnet_code_gen.h').read_text()
conv_source=(fw/'nnet_utils/nnet_conv2d_resource.h').read_text()
dense_source=(fw/'nnet_utils/nnet_dense_resource.h').read_text()
# This checker models the index updates in these exact generated headers.
for snippet in ('weights_2d[i_blk][i_rf]', 'i_in += CONFIG_T::reuse_factor', 'if (i_acc + 1 >= multscale)'):
 assert snippet in conv_source,snippet
for snippet in ('weights[w_index]', 'w_index += rufactor', 'in_index += rufactor', 'if (acc_step + 1 >= multscale)'):
 assert snippet in dense_source,snippet
def config(name):
 m=re.search(r'struct '+name+r'\s*:[^{]+\{(.*?)\n};',params,re.S)
 assert m,name
 return {key:int(val) for key,val in re.findall(r'static const unsigned (n_in|n_out|n_chan|reuse_factor) = (\d+);',m.group(1))}
def mapping(nin,nout,reuse):
 assert nin%reuse==0
 block=(nin*nout+reuse-1)//reuse
 multscale=block//nout
 seen=set()
 for ir in range(reuse):
  iin=ir;out=0;step=0
  for iblk in range(block):
   wi=iblk*reuse+ir
   assert wi==out*nin+iin,(nin,nout,reuse,wi,out,iin)
   assert (out,iin) not in seen
   seen.add((out,iin))
   iin+=reuse
   if iin>=nin: iin=ir
   if step+1>=multscale:step=0;out+=1
   else:step+=1
 assert len(seen)==nin*nout
 return len(seen)
result={'scope':'Static checker models index updates in this generated Resource kernel; validates generated fill-buffer accesses and all weight index pairs. Not formal C++ verification or full-graph equivalence.','layers':{}}
for number,channels in [(48,2),(49,8),(50,8),(51,8),(52,8)]:
 c=config('config%d'%number); cm=config('config%d_mult'%number)
 assert c['n_chan']==channels and c['reuse_factor']==cm['reuse_factor']==6
 assert cm['n_in']==channels*3 and cm['n_out']==8
 m=re.search(r'class fill_buffer_%d\s*:[^{]+\{(.*?)\n};'%number,buffers,re.S)
 assert m,number
 parts=re.findall(r'if \(partition ==\s*(\d+)\) \{([^}]+)\}',m.group(1))
 assert len(parts)==128,(number,len(parts))
 count=0
 for pos,body in parts:
  pos=int(pos)
  assigns=re.findall(r'buffer\[0\]\[(\d+)\] =\s*(?:data\[(\d+)\]|(0))\s*;',body)
  assert len(assigns)==channels*3,(number,pos,len(assigns))
  for idx,data,zero in assigns:
   idx=int(idx); kernel,channel=divmod(idx,channels);offset=pos+kernel-1
   if offset<0 or offset>=128: assert zero=='0' and not data
   else: assert data!='' and int(data)==offset*channels+channel and not zero
   count+=1
 result['layers']['conv_%d'%number]={'fill_assignments':count,'unique_weight_pairs':mapping(channels*3,8,6)}
c=config('config47')
assert c['n_in']==1024 and c['n_out']==11 and c['reuse_factor']==4
result['layers']['dense47']={'unique_weight_pairs':mapping(1024,11,4)}
result['sources_sha256']={n:hashlib.sha256((fw/n).read_bytes()).hexdigest() for n in ['parameters.h','nnet_utils/nnet_code_gen.h','nnet_utils/nnet_conv2d_resource.h','nnet_utils/nnet_dense_resource.h']}
(p/'resource_indexing_check.json').write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
