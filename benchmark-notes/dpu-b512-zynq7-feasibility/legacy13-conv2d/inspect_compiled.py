import xir
p='/work/rf/vitis_ai/legacy33_vai13_conv2d_20261211/compiled/rf_legacy33.xmodel'
g=xir.Graph.deserialize(p)
for s in g.get_root_subgraph().toposort_child_subgraph():
 print('SUBGRAPH',s.get_name(),'DEVICE',s.get_attr('device') if s.has_attr('device') else 'UNSPECIFIED','OPS',len(s.get_ops()))
 for op in s.get_ops(): print(' ',op.get_type(),op.get_name())
