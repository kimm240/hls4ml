import json, xml.etree.ElementTree as ET
from pathlib import Path
import onnx
from onnx import helper
root=Path('/home/user/ai-toolchain-benchmark-20261208')
rows={}
for mode in ('legal','lowpe'):
 base=root/f'finn_build_eurosat_perchannel_{mode}'
 model=onnx.load(root/f'models/eurosat_resnet18/finn_perchannel/pool_continued_{mode}/intermediate_models/step_apply_folding_config.onnx')
 nodes={n.name:n for n in model.graph.node}
 for i in range(4,9):
  name=f'MVAU_hls_{i}'
  paths=list(base.glob(f'code_gen_ipgen_{name}_*/project_{name}/sol1/syn/report/{name}_csynth.xml'))
  if len(paths)!=1: raise RuntimeError((name,mode,len(paths)))
  e=ET.parse(paths[0]).getroot()
  a={x.name:helper.get_attribute_value(x) for x in nodes[name].attribute}
  row={'PE':a['PE'],'SIMD':a['SIMD'],'MH':a['MH'],'MW':a['MW'],'inputs':list(nodes[name].input)[:2],
       'LUT':int(e.findtext('.//AreaEstimates/Resources/LUT')),'FF':int(e.findtext('.//AreaEstimates/Resources/FF')),
       'DSP':int(e.findtext('.//AreaEstimates/Resources/DSP')),'BRAM_18K':int(e.findtext('.//AreaEstimates/Resources/BRAM_18K'))}
  rows.setdefault(name,{})[mode]=row
for name,pair in rows.items():
 assert pair['legal']['inputs']==pair['lowpe']['inputs']
 assert all(pair['legal'][x]==pair['lowpe'][x] for x in ('SIMD','MH','MW'))
result={'scope':'five partial FINN per-IP HLS estimates only; no integrated implementation','target':'xczu7ev-ffvc1156-2-e',
        'rows':rows,'lowpe_5_ip_bram18_estimate_sum':sum(x['lowpe']['BRAM_18K'] for x in rows.values()),
        'target_bram18_count':624,'disclaimer':'Sum of separate HLS estimates is a risk indicator, not integrated placed resource utilization.'}
Path(__file__).with_name('result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
