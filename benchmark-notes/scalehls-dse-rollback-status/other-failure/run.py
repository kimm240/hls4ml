from pathlib import Path
import json,subprocess,time,traceback
root=Path('/home/user/ai-toolchain-benchmark-20261208')
p=root/'rf/scalehls_status_other_failure_20261211';p.mkdir(exist_ok=True)
cfg=json.loads((root/'models/eurosat_resnet18/direct_firstconv/scalehls/dse_config.json').read_text());cfg['dsp']=0;cfg['resource_constr']=True
(p/'zero_dsp.json').write_text(json.dumps(cfg,indent=2)+'\n')
(p/'input.mlir').write_text("""module {
  func.func @compute(%x: memref<16xf32>, %y: memref<16xf32>, %z: memref<16xf32>) attributes {scalehls.experimental_unsafe_band} {
    affine.for %i = 0 to 16 {
      %a = affine.load %x[%i] : memref<16xf32>
      %b = affine.load %y[%i] : memref<16xf32>
      %v = arith.mulf %a, %b : f32
      affine.store %v, %z[%i] : memref<16xf32>
    }
    return
  }
}
""")
opt=root/'engines/scalehls-dse-rollback-typed-20261211/build/bin/scalehls-status-opt'
d={'scope':'Zero DSP constraint with float multiply and preexisting experimental marker; check non-unsafe failure is not mistaken for fallback','limitations':['small constructed test','does not cover all error classes','no RTL'],'state':'running'}
t=time.monotonic()
with (p/'log.txt').open('w') as f:r=subprocess.run([str(opt),str(p/'input.mlir'),f'-scalehls-dse-pipeline=top-func=compute target-spec={p/"zero_dsp.json"}','-o',str(p/'output.mlir')],cwd=p,stdout=f,stderr=subprocess.STDOUT)
log=(p/'log.txt').read_text(errors='replace')
d.update(state='completed',exit_code=r.returncode,wall_seconds=time.monotonic()-t,fallback_seen='skipping DSE after unsafe loop; restored original function' in log,log_excerpt=log[:1800])
(p/'result.json').write_text(json.dumps(d,indent=2)+'\n')
