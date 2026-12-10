from pathlib import Path
import os
root=Path(__file__).resolve().parent.parent
out=Path(__file__).resolve().parent
fw=root/'generated/firmware'
code=(fw/'nnet_utils/nnet_code_gen.h').read_text()
boundary='template<class data_T, typename CONFIG_T>\nclass fill_buffer_99'
assert code.count(boundary)==1
(out/'nnet_first_codegen.h').write_text(code.split(boundary)[0]+'\n} // namespace nnet\n#endif\n')
params=(fw/'parameters.h').read_text().replace('#include "nnet_utils/nnet_code_gen.h"','#include "nnet_first_codegen.h"')
for idx in list(range(99,110))+[97]:
 for prefix in ('w','b'):
  params=params.replace(f'#include "weights/{prefix}{idx}.h"\n','')
boundary='// Relu_0\n'
assert params.count(boundary)==1
(out/'parameters_min.h').write_text(params.split(boundary)[0]+'\n#endif\n')
test=(root/'first_layer_diag/test.cpp').read_text().replace('#include "parameters.h"','#include "parameters_min.h"')
(out/'test.cpp').write_text(test)
for source,name in (('../first_layer_diag/input_nchw.f32','input_nchw.f32'),('../first_layer_diag/expected_nhwc.f32','expected_nhwc.f32'),('../generated/firmware/weights','weights')):
 target=out/name
 if not target.exists():os.symlink(source,target)
