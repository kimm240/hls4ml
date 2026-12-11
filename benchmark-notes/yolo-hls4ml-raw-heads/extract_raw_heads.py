from pathlib import Path
import collections,hashlib,importlib,json,time,onnx
r=Path('/home/user/ai-toolchain-benchmark-20261208')
src=r/'yolo/clean.onnx';out=Path(__file__).resolve().parent
m=onnx.load(str(src))
annotations=[a.tensor_name for a in m.graph.quantization_annotation]
assert set(annotations)=={'Split_1_param0','Split_2_param0'},annotations
del m.graph.quantization_annotation[:]
tmp=out/'extract_temp_no_annotations.onnx'
onnx.save(m,str(tmp))
inputs=[x.name for x in m.graph.input if x.name not in {z.name for z in m.graph.initializer}]
outputs=['Conv_46_out0','Conv_53_out0','Conv_59_out0']
t=time.monotonic()
onnx.utils.extract_model(str(tmp),str(out/'raw_heads.onnx'),inputs,outputs,check_model=True)
raw=onnx.load(str(out/'raw_heads.onnx'))
used={i for n in raw.graph.node for i in n.input}
assert not(set(annotations)&used)
mod=importlib.import_module('hls4ml.converters.onnx_to_hls')
supported=set(mod.get_supported_onnx_layers())|{'Dropout','Identity'}
counts=collections.Counter(x.op_type for x in raw.graph.node)
record={'state':'completed','scope':'YOLO raw detection convolution heads; CPU decode/NMS excluded; static operator names only',
        'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'raw_sha256':hashlib.sha256((out/'raw_heads.onnx').read_bytes()).hexdigest(),
        'inputs':inputs,'outputs':outputs,'nodes':len(raw.graph.node),'unsupported_op_names':{k:v for k,v in counts.items() if k not in supported},
        'removed_annotations_for_dropped_tensors':annotations,'extract_wall_seconds':time.monotonic()-t}
ports={v.name:v for v in list(raw.graph.input)+list(raw.graph.output)}
removed=[]
for v in list(raw.graph.value_info):
 if v.name in ports:
  assert v.type==ports[v.name].type,v.name
  removed.append(v.name);raw.graph.value_info.remove(v)
assert set(removed)==set(ports)
onnx.checker.check_model(raw)
dest=out/'raw_heads_unique_valueinfo.onnx';onnx.save(raw,str(dest))
record.update(removed_duplicate_value_info=removed,unique_valueinfo_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
(out/'extract_result_reproduced.json').write_text(json.dumps(record,indent=2)+chr(10))
print(json.dumps(record,indent=2))
