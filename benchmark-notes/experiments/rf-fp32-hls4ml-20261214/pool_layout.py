import os,json,time,traceback,datetime,hashlib
from pathlib import Path
import numpy as np
from onnx import helper,TensorProto
from qonnx.core.modelwrapper import ModelWrapper
from qonnx.core.onnx_exec import execute_onnx
from qonnx.custom_op.channels_last.max_pool import MaxPool_v1
import qonnx.custom_op.registry as registry
p=Path(__file__).parent;t=time.monotonic()
d={"state":"starting","start_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"experimental AveragePool channels-last wrapper around an NCHW reshape","limits":["local in-process AveragePool evaluator, not upstream QONNX support","CPU numerical validation only","no FPGA or hls4ml result yet"]}
def save():
 q=p/"pool_layout.tmp";q.write_text(json.dumps(d,indent=2)+chr(10));os.replace(q,p/"pool_layout.json")
class AveragePool_v11(MaxPool_v1):
 _channelsLast_node_types=["AveragePool"]
 def get_nodeattr_types(self):
  return {"kernel_shape":("ints",True,[]),"strides":("ints",False,[1,1]),"pads":("ints",False,[0,0,0,0]),"ceil_mode":("i",False,0),"count_include_pad":("i",False,0)}
save()
try:
 registry._OP_REGISTRY.setdefault("qonnx.custom_op.channels_last",{})["AveragePool"]={11:AveragePool_v11}
 m=ModelWrapper(str(p/"rf_squarepool_channels_last.onnx"));nodes=list(m.graph.node)
 inds=[i for i,n in enumerate(nodes) if n.op_type=="AveragePool" and n.domain==""]
 assert len(inds)==1;i=inds[0];pool=nodes[i]
 oldin=pool.input[0];oldout=pool.output[0]
 assert m.get_tensor_shape(oldin)==[1,8,8,16] and m.get_tensor_shape(oldout)==[1,8,1,2]
 nin="rf_avgpool_nhwc_in";nout="rf_avgpool_nhwc_out"
 before=helper.make_node("Transpose",[oldin],[nin],name="rf_avgpool_to_nhwc",perm=[0,2,3,1])
 after=helper.make_node("Transpose",[nout],[oldout],name="rf_avgpool_to_nchw",perm=[0,3,1,2])
 pool.input[0]=nin;pool.output[0]=nout;pool.domain="qonnx.custom_op.channels_last"
 nodes=nodes[:i]+[before,pool,after]+nodes[i+1:]
 m.graph.ClearField("node");m.graph.node.extend(nodes)
 m.graph.value_info.append(helper.make_tensor_value_info(nin,TensorProto.FLOAT,[1,8,16,8]))
 m.graph.value_info.append(helper.make_tensor_value_info(nout,TensorProto.FLOAT,[1,1,2,8]))
 dest=p/"rf_squarepool_channels_last_pool.onnx";m.save(str(dest));d["onnx_sha256"]=hashlib.sha256(dest.read_bytes()).hexdigest()
 x=np.load("/home/user/ai-toolchain-benchmark-20261208/rf/heldout220.npz")["x"].astype(np.float32)[:,:,None,:].transpose(0,2,3,1).copy()
 ref=np.load(p/"onnx_outputs.npy");outs=[];t0=time.monotonic()
 for j in range(len(x)):
  r=execute_onnx(m,{m.graph.input[0].name:x[j:j+1]});outs.append(np.asarray(r[m.graph.output[0].name]))
 y=np.concatenate(outs);diff=np.abs(y-ref)
 d.update(cpu_check_seconds=time.monotonic()-t0,samples=220,scores=int(y.size),exact_scores=int(np.sum(y==ref)),
 top1_agreement=int(np.sum(y.argmax(1)==ref.argmax(1))),max_abs_error=float(diff.max()),mean_abs_error=float(diff.mean()))
 np.save(p/"pool_layout_outputs.npy",y)
 d["state"]="passed" if d["top1_agreement"]==220 and d["max_abs_error"]<1e-4 else "mismatch"
except BaseException as e:d.update(state="failed",error=repr(e),traceback=traceback.format_exc())
d["wall_seconds"]=time.monotonic()-t;d["finish_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat();save()
