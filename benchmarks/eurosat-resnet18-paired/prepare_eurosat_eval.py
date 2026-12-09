"""Deterministic, disjoint validation calibration and test evaluation subsets."""
import hashlib,io,json,time
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from PIL import Image
import onnxruntime as ort
root=Path(__file__).resolve().parent
cfg=json.loads((root/'config.json').read_text())
pre=cfg['pretrained_cfg']
mean=np.array(pre['mean'],dtype=np.float32).reshape(3,1,1)
std=np.array(pre['std'],dtype=np.float32).reshape(3,1,1)
# Match timm's default center crop: resize shorter edge to floor(224 / crop_pct).
resize=int(224/pre['crop_pct'])
rng=np.random.default_rng(240)
stats={'seed':240,'source':'https://huggingface.co/datasets/cm93/eurosat','validation_role':'calibration','test_role':'held-out evaluation','input_size':[3,224,224],'resize_shorter':resize,'interpolation':'PIL bicubic','crop':'center 224','mean':pre['mean'],'std':pre['std'],'model_sha256':hashlib.sha256((root/'model.safetensors').read_bytes()).hexdigest(),'dataset_sha256':{}}
for split,n in [('validation',10),('test',20)]:
    path=root/f'{split}.parquet'
    stats['dataset_sha256'][split]=hashlib.sha256(path.read_bytes()).hexdigest()
    table=pq.read_table(path,columns=['image','label'])
    labels=np.array(table.column('label').to_pylist())
    rows=[]
    for category in range(10):
        candidates=np.flatnonzero(labels==category)
        if len(candidates)<n: raise ValueError(f'insufficient examples for class {category}')
        rows.extend(rng.choice(candidates,n,replace=False).tolist())
    rows=sorted(rows)
    imgs=table.column('image')
    xs=[]
    for i in rows:
        raw=imgs[i].as_py()['bytes']
        img=Image.open(io.BytesIO(raw)).convert('RGB')
        w,h=img.size
        if w<=h: nw,nh=resize,int(resize*h/w)
        else: nw,nh=int(resize*w/h),resize
        img=img.resize((nw,nh),Image.Resampling.BICUBIC)
        left=(nw-224)//2; top=(nh-224)//2
        img=img.crop((left,top,left+224,top+224))
        x=np.asarray(img,dtype=np.float32).transpose(2,0,1)/255.0
        xs.append((x-mean)/std)
    np.savez_compressed(root/f'{split}_subset.npz',x=np.stack(xs),labels=labels[rows],row_ids=np.array(rows))
    stats[split]={'count':len(rows),'per_class':n,'row_ids':rows}
    print(split,len(rows),flush=True)
opts=ort.SessionOptions(); opts.intra_op_num_threads=2; opts.inter_op_num_threads=1
session=ort.InferenceSession(str(root/'model.onnx'),sess_options=opts,providers=['CPUExecutionProvider'])
test=np.load(root/'test_subset.npz')
x=test['x']; labels=test['labels']; pred=[]; times=[]
# warm-up outside measured samples
session.run(None,{session.get_inputs()[0].name:x[:1]})
for i in range(len(x)):
    t=time.perf_counter(); y=session.run(None,{session.get_inputs()[0].name:x[i:i+1]})[0]; times.append(time.perf_counter()-t); pred.append(y[0])
logits=np.stack(pred); predicted=logits.argmax(axis=1)
stats['onnx_cpu']={'status':'complete','runtime':'onnxruntime CPU','threads':2,'examples':len(x),'correct':int((predicted==labels).sum()),'accuracy':float(np.mean(predicted==labels)),'mean_inference_ms':float(np.mean(times)*1000),'median_inference_ms':float(np.median(times)*1000),'p95_inference_ms':float(np.percentile(times,95)*1000),'scope':'model inference only; per-example wall time; excludes image preprocessing'}
np.savez_compressed(root/'test_cpu_outputs.npz',logits=logits,labels=labels,row_ids=test['row_ids'],times=np.array(times))
(root/'dataset_evaluation.json').write_text(json.dumps(stats,indent=2)+'\n')
print(json.dumps(stats['onnx_cpu'],indent=2),flush=True)
