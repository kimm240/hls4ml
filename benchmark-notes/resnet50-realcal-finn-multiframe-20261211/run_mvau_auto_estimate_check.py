from pathlib import Path
import json,time,datetime,statistics,hashlib
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
root=Path('/home/user/ai-toolchain-benchmark-20261208/resnet50_comparison/finn')
p=root/'realcal_mvau_auto_estimate_check_20261211';p.mkdir(exist_ok=True)
d={'state':'running','scope':'Compare original and patched MVAU LUT estimate against same 55-node partial HLS report snapshot','limits':['partial HLS pre-route reports are estimates, not physical utilization','estimator and HLS may include different memory infrastructure','not a general error bound or accuracy guarantee','not full model synthesis']}
t=time.monotonic()
try:
 snapshot=json.loads((root/'realcal_hls_ip_partial_analysis_20261211/result.json').read_text())
 m=ModelWrapper(str(root/'realcal_full_codegen_legal_simd_20261211/result_model.onnx'));byname={n.name:n for n in m.graph.node};rows=[]
 for r in snapshot['nodes']:
  if r['type']!='MVAU_hls':continue
  n=byname[r['name']];i=getCustomOp(n);before=r['finn_estimate']['LUT'];after=i.lut_estimation('xczu7ev-ffvc1156-2-e');actual=r['hls']['LUT']
  rows.append({'name':n.name,'style':i.get_nodeattr('ram_style_thresholds'),'threshold_depth':i.calc_tmem(),'no_activation':i.get_nodeattr('noActivation'),'baseline_lut_estimate':before,'patched_lut_estimate':after,'hls_report_lut':actual,'baseline_abs_error':abs(before-actual),'patched_abs_error':abs(after-actual)})
 assert rows
 d.update(state='completed',snapshot_hls_nodes=snapshot['successful_nodes'],mvau_hls_nodes=len(rows),changed_estimates=sum(r['baseline_lut_estimate']!=r['patched_lut_estimate'] for r in rows),sum_baseline_lut=sum(r['baseline_lut_estimate'] for r in rows),sum_patched_lut=sum(r['patched_lut_estimate'] for r in rows),sum_hls_lut=sum(r['hls_report_lut'] for r in rows),sum_baseline_abs_error=sum(r['baseline_abs_error'] for r in rows),sum_patched_abs_error=sum(r['patched_abs_error'] for r in rows),rows=rows)
except Exception as e:
 import traceback;d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t;d['finish_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')

