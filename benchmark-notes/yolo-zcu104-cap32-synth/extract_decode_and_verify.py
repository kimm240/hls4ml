from pathlib import Path
import hashlib,json,time,traceback
import numpy as np,onnx,onnxruntime as ort
p=Path(__file__).resolve().parent;root=p.parent.parent
result={"state":"running","scope":"one real image, CPU ONNX raw-head decode extraction vs full original ONNX output; no NMS"}
start=time.monotonic()
try:
 full=onnx.load(str(root/"yolo/clean.onnx"))
 annotations=[a.tensor_name for a in full.graph.quantization_annotation]
 del full.graph.quantization_annotation[:]
 temp=p/"decode_source_no_annotation.onnx";onnx.save(full,temp)
 names=["Conv_46_out0","Conv_53_out0","Conv_59_out0"]
 dest=p/"raw_heads_decode.onnx"
 onnx.utils.extract_model(str(temp),str(dest),names,["global_out"],check_model=True)
 opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1
 opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
 original=ort.InferenceSession(str(root/"yolo/clean.onnx"),sess_options=opt,providers=["CPUExecutionProvider"])
 dec=ort.InferenceSession(str(dest),sess_options=opt,providers=["CPUExecutionProvider"])
 ref=np.load(p/"ort_reference_one.npz")
 expected=original.run(["global_out"],{"global_in":ref["input"]})[0]
 actual=dec.run(["global_out"],{name:ref[f"head{i}"] for i,name in enumerate(names)})[0]
 diff=np.abs(expected-actual)
 exact=np.array_equal(expected,actual)
 result.update(state="completed" if exact else "mismatch",shape=list(actual.shape),values=int(actual.size),exact=exact,
               max_abs=float(diff.max()),mean_abs=float(diff.mean()),source_annotations_removed=annotations,
               decode_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
except Exception as e:result.update(state="failed",error=repr(e),traceback=traceback.format_exc())
result["wall_seconds"]=time.monotonic()-start
(p/"decode_extraction_result.json").write_text(json.dumps(result,indent=2)+chr(10))
print(json.dumps(result,indent=2))
if result["state"]!="completed":raise SystemExit(1)
