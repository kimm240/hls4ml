from pathlib import Path
import subprocess,json
p=Path('/home/user/ai-toolchain-benchmark-20261208/engines/scalehls-readonly-global')
read=(p/'readonly.mlir').read_text()
other='''  func.func @hidden_writer(%arg0: memref<4xi32>) {
    %w = memref.get_global @table : memref<4xi32>
    %v = affine.load %arg0[0] : memref<4xi32>
    affine.store %v, %w[0] : memref<4xi32>
    return
  }
'''
(p/'hidden_store.mlir').write_text(read.rsplit('}',1)[0]+other+'}\n')
# A subview may alias writes elsewhere, so direct-load-only analysis must reject it.
escaping=read.replace('%b = affine.load %w[%i] : memref<4xi32>','%view = memref.subview %w[0] [4] [1] : memref<4xi32> to memref<4xi32, strided<[1]>>\n      %b = affine.load %view[%i] : memref<4xi32, strided<[1]>>')
(p/'escaping.mlir').write_text(escaping)
(p/'uninitialized.mlir').write_text(read.replace(' = dense<[1, 2, 3, 4]>',''))
opt=p/'build-global/bin/scalehls-global-opt';config='/home/user/ai-toolchain-benchmark-20261208/models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json'
result={}
for case in ('hidden_store','escaping','uninitialized'):
 with (p/f'{case}_opt.mlir').open('w') as fo,(p/f'{case}_opt.log').open('w') as fe:
  r=subprocess.run([str(opt),str(p/f'{case}.mlir'),f'-scalehls-dse-pipeline=top-func=global_test target-spec={config}'],cwd=p,stdout=fo,stderr=fe)
 log=(p/f'{case}_opt.log').read_text(errors='replace')
 result[case]={'exit':r.returncode,'diagnostic':log[:250],'safe_rejection':r.returncode>0 and ('global buffer' in log)}
result['status']='passed' if all(result[c]['safe_rejection'] for c in ('hidden_store','escaping','uninitialized')) else 'failed'
(p/'extra_safety_result.json').write_text(json.dumps(result,indent=2)+'\n')
