from pathlib import Path
import hashlib,json,re
r=Path(__file__).resolve().parent.parent
src=r/'scalehls_integer8_full_probe_20261210/weights.h'
a={name:list(map(int,re.findall(r'-?\d+',values)))
   for ty,name,sz,values in re.findall(r'static const (int8_t|int32_t) (\w+)\[(\d+)\] = \{([^}]*)\};',src.read_text())}
w=Path(__file__).resolve().parent/'project/firmware/weights'
pairs=[('head_w','w48'),('res1_c1_w','w49'),('res1_c2_w','w50'),('res2_c1_w','w51'),('res2_c2_w','w52'),('fc_weight','w47'),
       ('head_th','th20'),('res1_skip_th','th22'),('res1_c1_th','th25'),('res1_c2_th','th29'),('res1_th','th31'),
       ('res2_skip_th','th33'),('res2_c1_th','th36'),('res2_c2_th','th40'),('res2_th','th42'),('fc_bias','b46')]
result={'scope':'Compare reference constants with generated hls4ml arrays under explicit layout transformations; kernel semantics and graph equivalence not proven',
        'reference_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'pairs':{}}
for ref,hls in pairs:
    b=list(map(int,re.findall(r'-?\d+',(w/(hls+'.txt')).read_text())))
    result['pairs'][ref]={'hls':hls,'n':len(b),'ordered_equal':a[ref]==b,'multiset_equal':sorted(a[ref])==sorted(b)}
for ref,hls,channels in [('head_w','w48',2),('res1_c1_w','w49',8),('res1_c2_w','w50',8),
                         ('res2_c1_w','w51',8),('res2_c2_w','w52',8)]:
    expected=[a[ref][(o*channels+c)*3+k] for o in range(8) for k in range(3) for c in range(channels)]
    actual=list(map(int,re.findall(r'-?\d+',(w/(hls+'.txt')).read_text())))
    result['pairs'][ref]['layout_transform']='reference [out,channel,kernel] -> [out,kernel,channel]'
    result['pairs'][ref]['after_transform_equal']=expected==actual
expected=[a['fc_weight'][i*11+o] for o in range(11) for i in range(1024)]
actual=list(map(int,re.findall(r'-?\d+',(w/'w47.txt').read_text())))
result['pairs']['fc_weight']['layout_transform']='reference [input,output] -> [output,input]'
result['pairs']['fc_weight']['after_transform_equal']=expected==actual
assert all(result['pairs'][name]['after_transform_equal'] for name,_ in pairs[:6])
out=Path(__file__).resolve().parent/'reference_constants_comparison.json'
out.write_text(json.dumps(result,indent=2)+chr(10))
assert all(x['multiset_equal'] for x in result['pairs'].values())
assert all(result['pairs'][name]['ordered_equal'] for name,_ in pairs[6:])
print(json.dumps(result,indent=2))
