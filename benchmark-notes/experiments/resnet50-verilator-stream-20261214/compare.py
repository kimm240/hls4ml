from pathlib import Path
import sys,json,hashlib,numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from finn.util.data_packing import rtlsim_output_to_npy
p=Path(__file__).parent;finn=p.parent
if len(sys.argv)!=3:raise SystemExit("usage: compare.py OUTPUT_HEX RESULT_JSON")
meta=json.loads((p/"result.json").read_text())
if meta["state"]!="passed":raise SystemExit("input preparation has not passed")
m=ModelWrapper(str(finn/"realcal_full_stitch_attempt_20261212/stitched_model.onnx"))
out=Path(sys.argv[1]);nums=[int(x,16) for x in out.read_text().split()]
if len(nums)!=meta["output_words"]:raise ValueError(f"expected {meta['output_words']} words, got {len(nums)}")
dtype=m.get_tensor_datatype(m.graph.output[0].name)
actual=rtlsim_output_to_npy(nums,None,dtype,tuple(meta["output_folded_shape"]),meta["output_stream_width"],dtype.bitwidth()).reshape(meta["output_shape"])
expected=np.load(p/"reference.npy")
if not np.isfinite(actual).all():raise ValueError("nonfinite actual scores")
diff=np.abs(actual-expected)
d={"state":"passed" if np.array_equal(actual,expected) else "mismatch",
"scope":"one input; output versus CPU QONNX reference; no equivalence or physical timing claim",
"scores":int(actual.size),"exact_matches":int(np.sum(actual==expected)),
"max_abs_error":float(diff.max()),"actual_top1":int(actual.argmax()),"reference_top1":int(expected.argmax()),
"output_words_sha256":hashlib.sha256(out.read_bytes()).hexdigest()}
np.save(Path(sys.argv[2]).with_suffix(".npy"),actual)
Path(sys.argv[2]).write_text(json.dumps(d,indent=2)+chr(10))
print(json.dumps(d,indent=2))
