from pathlib import Path
import cv2,numpy as np,onnxruntime as ort
r=Path('/home/user/ai-toolchain-benchmark-20261208');p=Path(__file__).resolve().parent
image=sorted((r/'datasets/coco128/images/train2017').glob('*.jpg'))[0]
im=cv2.imread(str(image));assert im is not None
x=cv2.resize(im,(640,640),interpolation=cv2.INTER_LINEAR)[:,:,::-1].transpose(2,0,1)[None].copy().astype(np.float32)/255
opt=ort.SessionOptions();opt.intra_op_num_threads=1;opt.inter_op_num_threads=1;opt.graph_optimization_level=ort.GraphOptimizationLevel.ORT_DISABLE_ALL
session=ort.InferenceSession(str(p/'raw_heads.onnx'),sess_options=opt,providers=['CPUExecutionProvider'])
names=['Conv_46_out0','Conv_53_out0','Conv_59_out0'];values=session.run(names,{'global_in':x})
np.savez(p/'ort_reference_one.npz',input=x,head0=values[0],head1=values[1],head2=values[2])
print('saved',image.name,[a.shape for a in values])
