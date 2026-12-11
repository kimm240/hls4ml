from pathlib import Path
import copy,json,os,time,traceback
p=Path(__file__).resolve().parent
record=p/"cap48_poolfix_trace_result.json"
d={"state":"running","scope":"one real image, selected HLS C-simulation intermediate layers vs FP32 ONNX Runtime; no FPGA performance claim","precision":"default fixed<24,10>, maximum fixed<48,24>"}
def save():
 q=record.with_suffix(".tmp");q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,record)
save()
try:
 import numpy as np,onnx,onnxruntime as ort,hls4ml
 pairs=[("Conv2D_Conv_0","Conv_0_out0"),("Sigmoid_0","Sigmoid_0_out0"),("Mul_0","Mul_0_out0"),("Conv2D_Conv_10","Conv_10_out0"),("Conv2D_Conv_30","Conv_30_out0"),("Conv2D_Conv_59","Conv_59_out0")]
 orig=onnx.load(str(p/"raw_heads_unique_valueinfo.onnx"))
 values={v.name:v for v in list(orig.graph.value_info)+list(orig.graph.output)}
 existing={v.name for v in orig.graph.output}
 for _,name in pairs:
  if name not in existing:
   assert name in values,name
   orig.graph.output.append(copy.deepcopy(values[name]))
 opts=ort.SessionOptions();opts.intra_op_num_threads=1;opts.inter_op_num_threads=1
 sess=ort.InferenceSession(orig.SerializeToString(),sess_options=opts,providers=["CPUExecutionProvider"])
 x=np.ascontiguousarray(np.load(p/"ort_reference_one.npz")["input"],dtype=np.float32)
 expected=dict(zip([n for _,n in pairs],sess.run([n for _,n in pairs],{"global_in":x})))
 d["phase"]="reference_ready";save()
 model=onnx.load(str(p/"raw_heads_channels_last_forkfixed.onnx"))
 cfg=hls4ml.utils.config_from_onnx_model(model,granularity="name",backend="Vitis",default_precision="fixed<24,10>",max_precision="fixed<48,24>",default_reuse_factor=4096)
 cfg["Model"]["ReuseFactor"]=4096
 hls=hls4ml.converters.convert_from_onnx_model(model,hls_config=cfg,backend="Vitis",io_type="io_stream",output_dir=str(p/"cap48_poolfix_trace_project"))
 names={layer.name:layer for layer in hls.get_layers()}
 missing=[n for n,_ in pairs if n not in names]
 assert not missing,("missing trace layer names",missing)
 for n,_ in pairs:names[n].set_attr("trace",True)
 d["phase"]="compile_and_simulate";save()
 t=time.monotonic()
 outputs,traces=hls.trace(x)
 d["compile_and_simulate_wall_seconds"]=time.monotonic()-t
 records=[]
 for layer,name in pairs:
  a=np.asarray(traces[layer])
  e=expected[name]
  assert e.ndim==4
  expected_nhwc=e.transpose(0,2,3,1)
  assert a.size==expected_nhwc.size,(layer,a.shape,expected_nhwc.shape)
  a=a.reshape(expected_nhwc.shape)
  delta=np.abs(a-expected_nhwc)
  records.append({"layer":layer,"onnx_tensor":name,"shape_nhwc":list(a.shape),"max_abs":float(delta.max()),"mean_abs":float(delta.mean()),"finite":bool(np.isfinite(a).all())})
 ref=np.load(p/"ort_reference_one.npz")
 heads=[]
 for i,actual in enumerate(outputs):
  expected_head=ref[f"head{i}"]; actual=np.asarray(actual).reshape(expected_head.shape)
  delta=np.abs(actual-expected_head)
  heads.append({"name":f"head{i}","values":int(actual.size),"max_abs":float(delta.max()),"mean_abs":float(delta.mean()),"allclose_1e-3":bool(np.allclose(actual,expected_head,rtol=1e-3,atol=1e-3))})
 d.update(state="completed",layers=records,heads=heads,all_heads_allclose=all(h["allclose_1e-3"] for h in heads))
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save()
print(json.dumps(d,indent=2),flush=True)
if d["state"]!="completed":raise SystemExit(1)
