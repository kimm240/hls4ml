from pathlib import Path
import numpy as np
from qonnx.core.modelwrapper import ModelWrapper
from finn.util.data_packing import npy_to_rtlsim_input
p=Path(__file__).parent;finn=p.parent
m=ModelWrapper(str(finn/"realcal_full_stitch_attempt_20261212/stitched_model.onnx"))
dt=m.get_tensor_datatype(m.graph.output[0].name)
x=np.load(p/"reference.npy").reshape(1,1000,1)
words=npy_to_rtlsim_input(x,dt,32)
(p/"reference_selftest.hex").write_text("".join(f"{w:08x}"+chr(10) for w in words))
print("reference test words",len(words))
