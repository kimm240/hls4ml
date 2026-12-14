from pathlib import Path
import os,json,time,datetime,traceback,hashlib
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.custom_op.registry import getCustomOp
from finn.core.rtlsim_exec import prep_rtlsim_io_dict
from finn.util.data_packing import rtlsim_output_to_npy
p=Path(__file__).parent; root=p.parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"limits":["one input","input transpose on CPU","packing test is not RTL simulation","X/Z and surrogate equivalence not established"]}
def save():
 temp=p/"result.tmp";temp.write_text(json.dumps(d,indent=2)+"\n");os.replace(temp,p/"result.json")
save()
try:
 m=ModelWrapper(str(root/"realcal_full_stitch_attempt_20261212/stitched_model.onnx"))
 x=np.load(root/"fork_rewrite_multiframe_20261211/inputs.npz")["x"][0:1].copy()
 xx=x.transpose(0,2,3,1).copy()
 key=m.graph.input[0].name
 assert tuple(xx.shape)==tuple(m.get_tensor_shape(key))
 io,interfaces,nout,oinfo,batch=prep_rtlsim_io_dict(m,{key:xx})
 assert len(io["inputs"])==1 and len(io["outputs"])==1
 iname,words=next(iter(io["inputs"].items()))
 oname=next(iter(io["outputs"]))
 print("nout",repr(nout),"type",type(nout),"words",len(words),flush=True)
 assert len(words)>0 and len(words)<10000000
 nout=int(nout)
 node=getCustomOp(m.find_consumer(key))
 fold=tuple(node.get_folded_input_shape());iw=node.get_instream_width();idt=m.get_tensor_datatype(key)
 assert iw<=32 and oinfo[0][0]<=32
 recovered=rtlsim_output_to_npy(words,None,idt,fold,iw,idt.bitwidth()).reshape(xx.shape)
 assert np.array_equal(recovered,xx)
 (p/"input_words.hex").write_text("".join(f"{word:08x}\n" for word in words))
 expected=np.load(root/"realcal_full_stitched_rtlsim_reuse_20261214/expected.npy")
 np.save(p/"reference.npy",expected)
 ow,odt,ofold,oshape=oinfo[0]
 d.update(state="passed",input_name=key,input_port=iname,input_shape=list(xx.shape),input_folded_shape=list(fold),
 input_dtype=str(idt),input_stream_width=iw,input_words=len(words),input_roundtrip_equal=True,
 output_port=oname,output_dtype=str(odt),output_folded_shape=list(ofold),output_shape=list(oshape),
 output_stream_width=ow,output_words=nout,reference_scores=int(expected.size),
 input_tensor_sha256=hashlib.sha256(x.tobytes()).hexdigest(),input_words_sha256=hashlib.sha256((p/"input_words.hex").read_bytes()).hexdigest())
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
