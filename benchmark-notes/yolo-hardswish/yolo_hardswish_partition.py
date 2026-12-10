import collections,json,xir
from pathlib import Path
root=Path('/work/yolo/vitis_ai_hardswish_zero_20261210')
graph=xir.Graph.deserialize(str(root/'compiled/yolo_expanded.xmodel'))
subgraphs=[]
for sg in graph.get_root_subgraph().toposort_child_subgraph():
 dev=sg.get_attr('device') if sg.has_attr('device') else 'unknown'
 types=collections.Counter(x.get_type() for x in sg.get_ops())
 subgraphs.append({'device':dev,'name':sg.get_name(),'op_types':dict(types)})
counts=collections.Counter(x['device'] for x in subgraphs)
ops={dev:dict(sum((collections.Counter(x['op_types']) for x in subgraphs if x['device']==dev),collections.Counter())) for dev in counts}
r={'status':'completed','scope':'compiler partition analysis only; no DPU execution or model accuracy','devices':dict(counts),'ops_by_device':ops,'subgraphs':len(subgraphs),'partitions':subgraphs}
(root/'partition_analysis.json').write_text(json.dumps(r,indent=2)+'\n')
print(json.dumps({'devices':dict(counts),'ops_by_device':ops},indent=2))
