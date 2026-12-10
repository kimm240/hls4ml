from pathlib import Path
import collections,json,xir
root=Path('/work/rf/vitis_ai')
for n in (5,20):
 out=root/('tune_calib%d_20261210'%n);path=out/'compiled_zcu104'/('rf_calib%d.xmodel'%n)
 graph=xir.Graph.deserialize(str(path));sub=[]
 for s in graph.get_root_subgraph().toposort_child_subgraph():
  dev=s.get_attr('device') if s.has_attr('device') else 'unknown';types=collections.Counter(o.get_type() for o in s.get_ops())
  sub.append({'name':s.get_name(),'device':dev,'ops':len(s.get_ops()),'op_types':dict(types)})
 counts=collections.Counter(s['device'] for s in sub)
 r={'scope':'compiled xmodel graph partitions, not runtime execution','calibration_per_stratum':n,'devices':dict(counts),'partitions':sub}
 (out/'partition_analysis.json').write_text(json.dumps(r,indent=2)+'\n')
 print(n,dict(counts),flush=True)
