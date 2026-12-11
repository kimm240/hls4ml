import json, xir
base='/work/rf/vitis_ai/'
with open(base+'legacy13_conv2d_calib_range_scales_20261211/quant_info.json') as f: cfg=json.load(f)
g=xir.Graph.deserialize(base+'legacy33_vai13_calib_scales_20261211/compiled/rf_legacy33.xmodel')
pairs=[
 ('::input_0','__input_0'),
 ('/input.2','_Conv2d_head__22'),
 ('/Residual[res1]/input.3','_Residual_res1__Conv2d_conv1__33'),
 ('/Residual[res1]/Conv2d[conv2]/44','_Residual_res1__Conv2d_conv2__44'),
 ('/Residual[res1]/input.4','_Residual_res1__46'),
 ('/Residual[res2]/input.5','_Residual_res2__Conv2d_conv1__57'),
 ('/Residual[res2]/Conv2d[conv2]/68','_Residual_res2__Conv2d_conv2__68'),
 ('/Residual[res2]/71','_Residual_res2__70'),
 ('/input','_input(TransferPoolLikeOpToPool2d)'),
 ('/Linear[fc]/79','_Linear_fc__79(TransferMatMulToConv2d)'),
]
ops=list(g.get_ops()); result=[]
for cfg_suffix,op_suffix in pairs:
 entries=[(k,v) for k,v in cfg['output'].items() if k.endswith(cfg_suffix)]
 nodes=[o for o in ops if o.get_name().endswith(op_suffix)]
 assert len(entries)==len(nodes)==1,(cfg_suffix,entries,op_suffix,[o.get_name() for o in nodes])
 k,v=entries[0]; tensor=nodes[0].get_output_tensor()
 assert tensor.has_attr('fix_point'),nodes[0].get_name()
 actual=tensor.get_attr('fix_point'); expected=v[1]
 result.append({'config':k,'compiled_op':nodes[0].get_name(),'expected':expected,'actual':actual,'match':expected==actual})
 print('SCALE',expected,actual,'MATCH',expected==actual,k,nodes[0].get_name())
assert all(i['match'] for i in result),result
print('ALL_SCALES_MATCH',len(result))
with open(base+'legacy33_vai13_calib_scales_20261211/compiled/fixpoint_match.json','w') as f:json.dump(result,f,indent=2)
