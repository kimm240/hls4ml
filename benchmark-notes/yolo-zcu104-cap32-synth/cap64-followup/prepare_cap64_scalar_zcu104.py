from pathlib import Path
import hashlib,json,shutil,time
p=Path(__file__).resolve().parent;src=p/"verified_hls_graph_cap64_lut8192_stream";out=p/"cap64_lut8192_scalar_zcu104_20261211";assert not out.exists()
t=time.monotonic();out.mkdir()
shutil.copytree(src/"firmware",out/"firmware",ignore=shutil.ignore_patterns("*.so","*.o"))
for f in ("build_lib.sh","build_prj.tcl","project.tcl","myproject_bridge.cpp","myproject_test.cpp","hls4ml_config.yml","vivado_synth.tcl"):
 shutil.copy2(src/f,out/f)
shutil.copy2(p/"hls_cap32_poolfix_zcu104_synth_20261211/firmware/nnet_utils/nnet_pooling_stream.h",out/"firmware/nnet_utils/nnet_pooling_stream.h")
tcl=(out/"project.tcl").read_text();assert "xcvu13p-flga2577-2-e" in tcl and "set clock_period 5" in tcl
tcl=tcl.replace("xcvu13p-flga2577-2-e","xczu7ev-ffvc1156-2-e").replace("set clock_period 5","set clock_period 10");(out/"project.tcl").write_text(tcl)
(out/"build_opt.tcl").write_text("array set opt { reset 0 csim 0 synth 1 cosim 0 validation 0 export 0 vsynth 0 fifo_opt 0 pnr 0 }\n")
hashes={str(f.relative_to(out)):hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(out.rglob("*")) if f.is_file()}
base=json.loads((p/"cap64_lut8192_real_image_csim_result.json").read_text());b=p/"cap64_lut8192_outputs_one.npz";assert base["state"]=="completed" and hashlib.sha256(b.read_bytes()).hexdigest()==base["outputs_sha256"]
manifest={"scope":"full YOLOv5n raw-head wider precision HLS synthesis candidate, CPU decode/NMS excluded, same model and weights; validation and synthesis pending", "part":"xczu7ev-ffvc1156-2-e","target_clock_ns":10,"precision":"default fixed<32,12>, max fixed<64,32>, sigmoid table 8192 fixed<24,2>","source_graph_sha256":hashlib.sha256((p/"raw_heads_channels_last_forkfixed.onnx").read_bytes()).hexdigest(),"baseline_output_sha256":base["outputs_sha256"],"baseline_library_sha256":base["library_sha256"],"source_files":hashes,"prepare_wall_seconds":time.monotonic()-t}
manifest["reference_archive_sha256_at_preflight"]=hashlib.sha256((p/"ort_reference_one.npz").read_bytes()).hexdigest()
(out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n");print(json.dumps({"source_files":len(hashes),"prepare_wall_seconds":manifest["prepare_wall_seconds"],"baseline_sha256":manifest["baseline_output_sha256"]}))
