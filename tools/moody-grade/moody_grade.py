"""Grade gaya 'S-Log3 fesyen salji': background teal gelap + kabur, orang terang & hangat.
usage: moody_grade.py src t0 dur out.mp4 [--still] [--blur 3.5] [--model rvm.onnx]
shot ramai / luas: --blur 0 --bg .92 --fg 1 (orang belakang jangan ikut kabur)
perlu: numpy opencv-python-headless onnxruntime ffmpeg; output tanpa audio
model: https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"""
import sys,subprocess,argparse,numpy as np,cv2,onnxruntime as ort
ap=argparse.ArgumentParser();ap.add_argument('src');ap.add_argument('t0',type=float);ap.add_argument('dur',type=float);ap.add_argument('out')
ap.add_argument('--blur',type=float,default=5);ap.add_argument('--bg',type=float,default=.72);ap.add_argument('--fg',type=float,default=1.06);ap.add_argument('--model',default='rvm_mobilenetv3_fp32.onnx');ap.add_argument('--still',action='store_true')
a=ap.parse_args();cv2.setNumThreads(1);W,H=1080,1920
hdr='b67' in subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','csv=p=0',a.src],capture_output=True,text=True).stdout
pre="scale=in_color_matrix=bt2020:out_color_matrix=bt709,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709," if hdr else ""
rd=subprocess.Popen(['ffmpeg','-v','error','-ss',str(a.t0),'-t',str(a.dur),'-i',a.src,'-vf',pre+f'fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
so=ort.SessionOptions();so.intra_op_num_threads=2
S=ort.InferenceSession(a.model,so,providers=['CPUExecutionProvider'])
rec=[np.zeros((1,1,1,1),np.float32)]*4
def matte(x):
    global rec
    s=cv2.resize(x,(W//2,H//2),interpolation=cv2.INTER_AREA).transpose(2,0,1)[None]
    f=lambda:S.run(None,dict(src=s,r1i=rec[0],r2i=rec[1],r3i=rec[2],r4i=rec[3],downsample_ratio=np.array([.6],np.float32)))
    if rec[0].size==1:
        for _ in range(4): o=f();rec=o[2:]      # panaskan memori model pada frame pertama
    o=f();rec=o[2:]
    return cv2.resize(o[1][0,0],(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)
def ss(x,e0,e1):t=((x-e0)/(e1-e0)).clip(0,1);return t*t*(3-2*t)
vig=1-.28*ss(np.hypot((np.arange(W)-W/2)/(W/2),((np.arange(H)-H*.47)/(H/2))[:,None]),.6,1.5).astype(np.float32)
cx=np.array([0,.06,.15,.3,.5,.7,.85,1]);cy=np.array([0,.022,.085,.235,.475,.69,.81,.88])   # hitam pekat, highlight digulung (~p99 180-200)
tab=np.interp(np.linspace(0,1,4096),cx,cy).astype(np.float32)
gain=None
def grade(u8):
    global gain
    x=u8.astype(np.float32)/255;m=matte(x)
    if gain is None: gain=float(np.clip(.46/np.median(x@np.float32([.2126,.7152,.0722])),.85,1.35))
    x=x*gain
    bm=(1-m)[...,None]
    if a.blur>0:                                    # blur ternormal: warna orang tak meleleh ke background
        q=cv2.resize(np.dstack([x*bm,bm]),(W//2,H//2),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),a.blur/2)
        q=cv2.resize(q,(W,H));b=q[...,:3]/np.maximum(q[...,3:],.02)
        far=ss(1-m,.5,1)*(1-ss((np.arange(H)/H)[:,None],.72,.98)*.8)       # tanah dekat kaki kekal tajam
        x=x+(b-x)*far[...,None].astype(np.float32)
    x=x.clip(0,1.2);hsv=cv2.cvtColor(x.clip(0,1),cv2.COLOR_RGB2HSV);h,s,v=cv2.split(hsv)
    g=ss(h,48,75)*(1-ss(h,165,200))*ss(s,.05,.2)     # daun
    y=ss(h,30,46)*(1-ss(h,60,80))*ss(s,.1,.3)        # lumut kuning
    n=1-ss(s,.04,.18)
    gb,yb=g*(1-m),y*(1-m)
    h2=h+gb*48+yb*14
    s2=s*(1-.52*gb-.42*yb-.12*m)
    v2=v*(1-.20*gb-.14*yb)
    x=cv2.cvtColor(cv2.merge([h2,s2.clip(0,1),v2]),cv2.COLOR_HSV2RGB)
    e=(a.bg+(a.fg-a.bg)*m)*vig
    x*=e[...,None]
    L=x@np.float32([.2126,.7152,.0722]);L2=tab[(L.clip(0,1)*4095).astype(np.int32)]
    x=x*(L2/np.maximum(L,1e-3))[...,None]*.6+tab[(x.clip(0,1)*4095).astype(np.int32)]*.4
    sh=(1-ss(L2,.05,.5))*(1-m)*ss(L2,0,.05);nb=n*(1-m)*ss(L2,.2,.6)
    x+=sh[...,None]*np.float32([-.016,.004,.010])+nb[...,None]*np.float32([-.022,-.002,.012])
    x+=(m*ss(L2,.2,.6))[...,None]*np.float32([.016,.002,-.012])
    d=L2-cv2.GaussianBlur(L2,(0,0),1.6);x+=(d*.45*m)[...,None]
    x+=np.random.normal(0,.006,(H,W,1)).astype(np.float32)
    return (x.clip(0,1)*255+.5).astype(np.uint8),m
if a.still:
    buf=None;n=0
    while True:
        r=rd.stdout.read(W*H*3)
        if len(r)<W*H*3:break
        buf=np.frombuffer(r,np.uint8).reshape(H,W,3);n+=1
        if n==6:break
    rd.kill();o,m=grade(buf);print('gain',gain)
    cv2.imwrite(a.out,np.hstack([buf,o,np.dstack([(m*255).astype(np.uint8)]*3)])[...,::-1]);sys.exit()
w=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709','-c:v','libx264','-crf','15','-preset','fast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',a.out],stdin=subprocess.PIPE)
while True:
    r=rd.stdout.read(W*H*3)
    if len(r)<W*H*3:break
    w.stdin.write(grade(np.frombuffer(r,np.uint8).reshape(H,W,3))[0].tobytes())
w.stdin.close();w.wait()
