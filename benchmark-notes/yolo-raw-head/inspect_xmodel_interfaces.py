from pathlib import Path
import json,collections,hashlib,traceback
import xir
base=Path('/work/yolo')
paths={'original':base/'coco128_raw_head_compiled_20261210/compiled/yolo_raw_head.xmodel'}
for name in ['last16','last32','all57']:
 paths[name]=base/('coco128_raw_head_compiled_'+name+'_20261210/compiled/yolo_raw_head.xmodel')
out=base/'coco128_raw_head_interface_audit_20261210';out.mkdir(exist_ok=False)
r={'status':'running','scope':'XIR tensor metadata inspection only; no runner or device inference','variants':{}}
def save():(out/'result.json').write_text(json.dumps(r,indent=2)+'\n')
def describe(t):
 d={'name':t.name,'dims':list(t.dims),'data_type':str(t.dtype)}
 for key in ['fix_point','bit_width','quantize_pos','round_mode']:
  if t.has_attr(key):
   v=t.get_attr(key)
   if isinstance(v,(int,float,str,bool)) or v is None:d[key]=v
   else:d[key]=str(v)
 return d
save()
try:
 for name,path in paths.items():
  if not path.exists():raise RuntimeError('missing '+str(path))
  g=xir.Graph.deserialize(str(path));root=g.get_root_subgraph();parts=[]
  for sg in root.toposort_child_subgraph():
   dev=sg.get_attr('device') if sg.has_attr('device') else 'unknown'
   parts.append({'name':sg.get_name(),'device':dev,'inputs':[describe(t) for t in sg.get_input_tensors()],'outputs':[describe(t) for t in sg.get_output_tensors()]})
  r['variants'][name]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'root_inputs':[describe(t) for t in root.get_input_tensors()],'root_outputs':[describe(t) for t in root.get_output_tensors()],'devices':dict(collections.Counter(p['device'] for p in parts)),'partitions':parts};save()
 r['status']='completed'
except Exception as e:r.update(status='failed',error=repr(e),traceback=traceback.format_exc())
save()
