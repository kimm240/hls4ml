from pathlib import Path
import collections,json,xir
root=Path('/work/rf/vitis_ai')
for name in ('no_cle','no_bias_corr','neither'):
 out=root/('tune_transform_'+name+'_20261210');exit_path=out/'compile_zcu104_exit.txt'
 if not exit_path.exists() or int(exit_path.read_text())!=0:
  (out/'partition_analysis.json').write_text(json.dumps({'status':'compile_failed_or_incomplete'},indent=2)+'\n');continue
 path=out/'compiled_zcu104'/('rf_'+name+'.xmodel');graph=xir.Graph.deserialize(str(path));sub=[]
 for s in graph.get_root_subgraph().toposort_child_subgraph():
  dev=s.get_attr('device') if s.has_attr('device') else 'unknown';types=collections.Counter(o.get_type() for o in s.get_ops())
  sub.append({'name':s.get_name(),'device':dev,'ops':len(s.get_ops()),'op_types':dict(types)})
 counts=collections.Counter(s['device'] for s in sub)
 (out/'partition_analysis.json').write_text(json.dumps({'status':'completed','scope':'compiled xmodel partitions, not execution','devices':dict(counts),'partitions':sub},indent=2)+'\n')
 print(name,dict(counts),flush=True)
