from pathlib import Path
import hashlib,json,os,time,traceback
p=Path(__file__).resolve().parent
record=p/"verified_hls_write_cap64_poolfix_result.json"
t=time.monotonic()
d={"state":"running","scope":"whole YOLOv5n backbone and three raw heads; hls4ml model graph construction and HLS source write; CPU postprocess excluded; no compilation, synthesis, accuracy or performance claim","io_type":"io_stream","reuse_factor_requested":4096,"default_precision":"fixed<32,12>","maximum_precision":"fixed<64,32>"}
def save():
 tmp=record.with_suffix(".tmp")
 tmp.write_text(json.dumps(d,indent=2)+chr(10))
 os.replace(tmp,record)
save()
try:
 import onnx,hls4ml
 graphfile=p/"raw_heads_channels_last_forkfixed.onnx"
 d["graph_sha256"]=hashlib.sha256(graphfile.read_bytes()).hexdigest()
 model=onnx.load(str(graphfile))
 cfg=hls4ml.utils.config_from_onnx_model(model,granularity="name",backend="Vitis",default_precision="fixed<32,12>",max_precision="fixed<64,32>",default_reuse_factor=4096)
 cfg["Model"]["ReuseFactor"]=4096
 out=p/"verified_hls_graph_cap64_poolfix_stream"
 graph=hls4ml.converters.convert_from_onnx_model(model,hls_config=cfg,backend="Vitis",io_type="io_stream",output_dir=str(out))
 codegen_start=time.monotonic();graph.write();codegen_wall=time.monotonic()-codegen_start
 d.update(state="completed",layer_count=len(graph.get_layers()),inputs=list(graph.inputs),outputs=list(graph.outputs),output_dir=str(out),source_write_wall_seconds=codegen_wall)
except Exception as e:
 d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t
save()
print(json.dumps(d,indent=2))
if d["state"]!="completed":raise SystemExit(1)
