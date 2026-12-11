from pathlib import Path
import ctypes,hashlib,json,os,time,traceback
p=Path(__file__).resolve().parent
record=p/"cap64_lut8192_real_image_csim_result.json"
d={"state":"running","scope":"one real image; generated full YOLOv5n backbone and three raw heads in host HLS C simulation; CPU decode/NMS excluded; not FPGA performance","precision":"max fixed<64,32>, default fixed<32,12>, sigmoid table 8192 fixed<24,2>","rtol":1e-3,"atol":1e-3}
def save():
 tmp=record.with_suffix(".tmp");tmp.write_text(json.dumps(d,indent=2)+chr(10));os.replace(tmp,record)
save()
try:
 import numpy as np
 ref=np.load(p/"ort_reference_one.npz")
 x=np.ascontiguousarray(ref["input"],dtype=np.float32)
 shapes=[tuple(ref[f"head{i}"].shape) for i in range(3)]
 outputs=[np.zeros(shape,dtype=np.float32) for shape in shapes]
 libs=list((p/"verified_hls_graph_cap64_lut8192_stream"/"firmware").glob("myproject-*.so"))
 assert len(libs)==1,libs
 lib=ctypes.CDLL(str(libs[0]))
 ptr=ctypes.POINTER(ctypes.c_float)
 func=lib.myproject_float
 func.argtypes=[ptr,ptr,ptr,ptr];func.restype=None
 d["library_sha256"]=hashlib.sha256(libs[0].read_bytes()).hexdigest()
 d["input_shape"]=list(x.shape)
 save()
 t=time.monotonic()
 func(x.ctypes.data_as(ptr),*[a.ctypes.data_as(ptr) for a in outputs])
 d["execution_wall_seconds"]=time.monotonic()-t
 output_file=p/"cap64_lut8192_outputs_one.npz"
 np.savez(output_file,head0=outputs[0],head1=outputs[1],head2=outputs[2])
 d["outputs_file"]=str(output_file)
 d["outputs_sha256"]=hashlib.sha256(output_file.read_bytes()).hexdigest()
 heads=[]
 for i,a in enumerate(outputs):
  expected=ref[f"head{i}"]
  finite=bool(np.isfinite(a).all())
  delta=np.abs(a-expected)
  heads.append({"name":f"head{i}","shape":list(a.shape),"values":int(a.size),"finite":finite,
                "max_abs":float(delta.max()),"mean_abs":float(delta.mean()),
                "allclose_1e-3":bool(np.allclose(a,expected,rtol=1e-3,atol=1e-3))})
 d.update(state="completed",heads=heads,all_heads_allclose=all(h["allclose_1e-3"] for h in heads))
except Exception as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
save()
print(json.dumps(d,indent=2),flush=True)
if d["state"]!="completed":raise SystemExit(1)
