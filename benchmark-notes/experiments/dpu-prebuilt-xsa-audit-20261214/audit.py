#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,sys,xml.etree.ElementTree as ET,zipfile
p=Path(sys.argv[1])
with zipfile.ZipFile(p) as z:
 meta=json.loads(z.read('xsa.json')); root=ET.fromstring(z.read('top.hwh'))
 modules=[m for m in root.iter('MODULE') if m.get('MODTYPE','').lower()=='dpuczdx8g']
 if len(modules)!=1: raise ValueError(f'expected one DPU IP module, got {len(modules)}')
 m=modules[0]; params={x.get('NAME'):x.get('VALUE') for x in m.find('PARAMETERS')}
 names=['VER_DPU_NUM','VER_TARGET','ARCH_PP','ARCH_ICP','ARCH_OCP','RAM_DEPTH_MEAN','RAM_DEPTH_BIAS','RAM_DEPTH_WGT','RAM_DEPTH_IMG','LOAD_AUGM','CONV_LEAKYRELU','CONV_RELU6','POOL_AVERAGE','ELEW_MULT_EN','DNNDK_PRINT']
 result={'xsa_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'part':meta['devices'][0]['part']['name'],'generated_version':meta['generatedVersion'],'has_bitstream':any(f['type']=='FULL_BIT' and f['name'] in z.namelist() for f in meta['files']),'module':m.attrib,'parameters':{n:params.get(n) for n in names},'scope':'archive metadata only; no board execution, actual fingerprint match, compiler compatibility or timing proof'}
 print(json.dumps(result,indent=2))
