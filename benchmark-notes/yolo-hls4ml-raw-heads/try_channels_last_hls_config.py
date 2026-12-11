from pathlib import Path
import hls4ml,onnx,json,time,traceback
p=Path(__file__).resolve().parent
t=time.monotonic()
d={'state':'running','scope':'YOLOv5n three raw convolution heads; hls4ml ONNX config parse, not synthesis'}
try:
 model=onnx.load(str(p/'raw_heads_channels_last.onnx'))
 cfg=hls4ml.utils.config_from_onnx_model(model,granularity='name',backend='Vitis')
 d.update(state='completed',layer_count=len(cfg['LayerName']))
except Exception as e:
 d.update(state='failed',error=repr(e),traceback=traceback.format_exc())
d['wall_seconds']=time.monotonic()-t
(p/'channels_last_hls_config_result.json').write_text(json.dumps(d,indent=2)+chr(10))
print(json.dumps(d,indent=2))
if d['state']!='completed':raise SystemExit(1)
