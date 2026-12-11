from pathlib import Path
import onnx,hls4ml,json,time
from onnx import helper,TensorProto
root=Path("/home/user/ai-toolchain-benchmark-20261208");out=root/"yolo/input_writer_integration_20261211";assert not out.exists();t=time.monotonic()
x=helper.make_tensor_value_info("x",TensorProto.FLOAT,[1,4]);y=helper.make_tensor_value_info("y",TensorProto.FLOAT,[1,4]);model=helper.make_model(helper.make_graph([helper.make_node("Relu",["x"],["y"],name="relu")],"input_precision",[x],[y]),opset_imports=[helper.make_opsetid("",13)]);model.ir_version=8
onnx.checker.check_model(model)
cfg=hls4ml.utils.config_from_onnx_model(model,granularity="name",backend="Vitis",default_precision="fixed<64,32>",max_precision="fixed<64,32>")
graph=hls4ml.converters.convert_from_onnx_model(model,hls_config=cfg,backend="Vitis",io_type="io_stream",output_dir=str(out),part="xczu7ev-ffvc1156-2-e",clock_period=10)
graph.write();f=out/"myproject_test.cpp";s=f.read_text();assert "std::vector<double> in;" in s and "nnet::copy_data<double," in s
s=s.replace("#include <fstream>","#include <fstream>\n#include <iomanip>").replace("std::ofstream fout(RESULTS_LOG);","std::ofstream fout(RESULTS_LOG);\n    fout << std::setprecision(17);");f.write_text(s)
(out/"tb_data").mkdir(exist_ok=True);values="1.0000000002328306 1.0000000002328306 1.0000000002328306 1.0000000002328306\n"
for name in ("tb_input_features.dat","tb_output_predictions.dat"):(out/"tb_data"/name).write_text(values)
(out/"build_opt.tcl").write_text("array set opt { reset 0 csim 1 synth 1 cosim 1 validation 1 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n")
(out/"generation_result.json").write_text(json.dumps({"state":"completed","scope":"Vitis hls4ml writer generated ReLU model; input template and writer double patch; output precision independently patched for regression observation; no full-model result", "hls4ml_source":hls4ml.__file__,"wall_seconds":time.monotonic()-t},indent=2)+"\n");print("GENERATED",out)
