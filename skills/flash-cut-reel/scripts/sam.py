import numpy as np,cv2,onnxruntime as ort
import os
M=os.environ.get('SAM_DIR','.')
o=ort.SessionOptions(); o.intra_op_num_threads=2; o.enable_cpu_mem_arena=False; o.enable_mem_pattern=False  # arena makan ~4 GB setiap proses
_e=ort.InferenceSession(os.path.join(M,'vision_encoder.onnx'),o); _d=ort.InferenceSession(os.path.join(M,'prompt_encoder_mask_decoder.onnx'),o)
def embed(im):  # BGR
    h,w=im.shape[:2]; s=1024/max(h,w); r=cv2.resize(im,(round(w*s),round(h*s)))[:,:,::-1].astype(np.float32)
    r=(r-[123.675,116.28,103.53])/[58.395,57.12,57.375]; p=np.zeros((1024,1024,3),np.float32); p[:r.shape[0],:r.shape[1]]=r
    out=_e.run(None,{_e.get_inputs()[0].name:p.transpose(2,0,1)[None]}); return out,(h,w,s,r.shape[:2])
def mask(E,pts,lab=None,pick=None):
    out,(h,w,s,rs)=E; pts=np.array(pts,np.float32)*s; lab=np.array(lab if lab is not None else [1]*len(pts),np.int64)
    f=dict(zip([x.name for x in _e.get_outputs()],out)); f['input_points']=pts[None,None]; f['input_labels']=lab[None,None]
    f={i.name:f[i.name] for i in _d.get_inputs()}
    iou,m=_d.run(None,f); k=int(iou[0,0].argmax()) if pick is None else pick
    m=cv2.resize(m[0,0,k],(1024,1024),interpolation=cv2.INTER_CUBIC)[:rs[0],:rs[1]]
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC),iou[0,0]
if __name__=='__main__': print([ (i.name,i.shape,i.type) for i in _d.get_inputs()],[x.name for x in _d.get_outputs()])
