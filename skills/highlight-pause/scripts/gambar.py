"""Gambar: zoom pada point, cahaya bilik, tajuk 2 baris, subtitle, light leak, B-roll. TIADA cut-out badan.
gambar.py A B out.mp4 = frame A..B | dipanggil oleh reel.py"""
import sys,json,subprocess,cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from masa import *
cv2.setNumThreads(1)
C=cfg(); T=tl(); M=Masa(T); wd=T['words']; END=T['total']+C.get('penutup',0); N=round(END*FPS); F=font_file()
def font(s,w): f=ImageFont.truetype(F,s); f.set_variation_by_axes([w]); return f
B=[(b['n'],round(M(b['s'])*FPS),round((END if b['e']=='tamat' else M(b['e']))*FPS)) for b in C.get('broll',[])]
TT=[((t['l1'][0],M(t['l1'][1])),(t['l2'][0],M(t['l2'][1])),M(t['e']),M(t['potong']) if t.get('potong') else 0,t.get('anak_panah',0),t.get('y',[300,492])) for t in C.get('tajuk',[])]
ZM=[(M(z[0]),M(z[1]),z[2],z[3] if len(z)>3 else 1.) for z in C.get('zoom',[])]
MR=[(M(a),M(b)) for a,b in C.get('merah',[])]; LEAK=[M(x) for x in C.get('kilat',[])]; FX,FY=C.get('titik_zoom',[640,600]); SY=C.get('subtitle_y',1592)
subs=[];k=0
for g in C['subtitle'].split('|'):
    if g=='~': k+=1; continue                               # ~ = langkau satu perkataan (dah ada dalam tajuk)
    it=g.split(); ws_=wd[k:k+len(it)]
    for a,b in zip(it,ws_): assert a.strip('*?').replace('_',' ')[:3].lower()==b['w'][:3].lower(),f'subtitle tak padan words.json: {a} lawan {b}'
    subs.append(dict(it=[(a.strip('*').replace('_',' '),a.endswith('*'),b['s']) for a,b in zip(it,ws_)],s=ws_[0]['s'],e=ws_[-1]['e'])); k+=len(it)
assert k==len(wd),f'subtitle guna {k} perkataan, words.json ada {len(wd)}'
SKIP=[(t[0][1]-.02,t[2]) for t in TT]
for i,s in enumerate(subs):
    nx=subs[i+1]['s'] if i+1<len(subs) else 99
    for a,_ in SKIP:
        if a>=s['s']: nx=min(nx,a)
    s['end']=min(nx-.03,s['e']+.5)
SF=font(C.get('subtitle_saiz',66),700); tmp=ImageDraw.Draw(Image.new('L',(4,4)))
def layer(txt,f,col,sh=14,al=150):
    b=tmp.textbbox((0,0),txt,font=f); p=50; im=Image.new('L',(int(b[2]-b[0]+2*p),int(b[3]-b[1]+2*p)),0); ImageDraw.Draw(im).text((p-b[0],p-b[1]),txt,font=f,fill=255)
    m=np.asarray(im,np.float32)/255; s=np.asarray(im.filter(ImageFilter.GaussianBlur(sh)),np.float32)/255*al/255; s=np.roll(s,6,0)
    if col=='gold':
        g=np.linspace(0,1,m.shape[0])[:,None]; g=np.clip((g*m.shape[0]-p)/(m.shape[0]-2*p),0,1); c=np.where(g[...,None]<.5,np.array([1,.90,.61])+(np.array([.95,.76,.31])-np.array([1,.90,.61]))*g[...,None]*2,np.array([.95,.76,.31])+(np.array([.85,.60,.19])-np.array([.95,.76,.31]))*(g[...,None]*2-1)); c=np.broadcast_to(c,m.shape+(3,))
    else: c=np.broadcast_to(np.array(col,np.float32),m.shape+(3,))
    a=m+s*(1-m); rgb=c*m[...,None]/np.maximum(a,1e-4)[...,None]; return rgb.astype(np.float32),a.astype(np.float32),b,p
CA={}
def cached(*k):
    if k not in CA: CA[k]=layer(*k)
    return CA[k]
def paste(o,rgb,a,x,y,op=1):
    h,w=a.shape; x,y=int(round(x)),int(round(y)); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    A=(a[y0-y:y1-y,x0-x:x1-x]*op)[...,None]; o[y0:y1,x0:x1]=o[y0:y1,x0:x1]*(1-A)+rgb[y0-y:y1-y,x0-x:x1-x]*A
ez=lambda x:1-(1-min(max(x,0),1))**3
sm=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
def fit(txt,mx=190,w=930):
    s=mx
    while tmp.textlength(txt,font=font(s,900))>w: s-=4
    return s
FS={t[i][0]:font(fit(t[i][0]),900) for t in TT for i in (0,1)}
def titles(o,t):
    for a,b,e,st,ap,ty in TT:
        if not a[1]-.05<=t<e: continue
        op=1-sm((t-e+.12)/.12)
        for j,(tx,s) in enumerate((a,b)):
            q=ez((t-s+.05)/.24)
            if q<=0: continue
            rgb,al,bb,p=cached(tx,FS[tx],'gold' if j else (1.,1.,1.),18,190); z=1.16-.16*q; R,A=rgb,al
            if q<.995:
                R=cv2.resize(rgb,None,fx=z,fy=z); A=cv2.resize(al,None,fx=z,fy=z); sg=(1-q)*16
                if sg>.4: A2=cv2.GaussianBlur(A,(0,0),sg); R=cv2.GaussianBlur(R*A[...,None],(0,0),sg)/np.maximum(A2,1e-3)[...,None]; A=A2
            cy=ty[j]; dim=1
            if st and j and t>st: dim=1-.35*sm((t-st)/.25)
            paste(o,np.clip(R,0,1),A,540-A.shape[1]/2,cy-A.shape[0]/2,op*q*dim)
            if st and j and t>st:
                wid=al.shape[1]-2*p+60; x0=540-wid/2; x1=x0+wid*ez((t-st)/.22); y=int(cy)
                L=np.zeros((60,W),np.uint8); cv2.line(L,(int(x0),36),(int(x1),24),255,19,cv2.LINE_AA); paste(o,np.full((60,W,3),(.90,.16,.20),np.float32),L.astype(np.float32)/255,0,y-30,op)
        if ap:
            for side in (-1,1):
                for n in range(3):
                    ph=(t*2.2-n*.22)%1; aa=(.35+.65*max(0,1-ph*1.6))*ez((t-a[1]+.05)/.2)*op; cx=540+side*430; cy=430-n*62
                    M=np.zeros((90,120),np.float32); cv2.polylines(M,[np.array([[14,66],[60,24],[106,66]],np.int32)],False,1,13,cv2.LINE_AA); paste(o,np.full((90,120,3),(.95,.76,.31),np.float32),M,cx-60,cy-45,aa)
def subtitle(o,t):
    for s in subs:
        if s['s']-.03<=t<s['end']:
            sp=20; ww=[tmp.textlength(a,font=SF) for a,_,_ in s['it']]; tot=sum(ww)+sp*(len(ww)-1); x=540-tot/2
            asc=SF.getbbox('Ag')
            for (tx,g,st),w in zip(s['it'],ww):
                q=ez((t-st+.03)/.13)
                if q>0:
                    rgb,al,b,p=cached(tx,SF,(.97,.79,.36) if g else (1.,1.,1.),9,215); paste(o,rgb,al,x+b[0]-p,SY-asc[3]+b[1]-p+(1-q)*14,q)
                x+=w+sp
yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); yy/=H/4; xx/=W/4
def leak(o,t):
    for i,c in enumerate(LEAK):
        d=(t-c)/.24
        if abs(d)<1:
            k=(1-abs(d))**1.1; dr=1 if i%2==0 else -1; X=xx if dr>0 else 1-xx
            r=np.sqrt((X-.75+.9*(-d))**2*.8+(yy-1.15)**2*.55); a=np.clip((1.25-r+.35*k)/.45,0,1)*min(1,k*1.75)
            rim=np.exp(-((r-1.1-.35*k)/.09)**2); f=np.stack([np.full_like(r,1.),.30+.36*np.clip(1.1-r,0,1)+.1*X,.20+.12*np.clip(1-r,0,1)],-1); f[...,1]*=1-.8*rim
            a=cv2.resize(a,(W,H))[...,None]*.93; f=cv2.resize(f.astype(np.float32),(W,H)); o[:]=o*(1-a)+(f*.86+o*.25).clip(0,1)*a
Y=np.linspace(0,1,H,dtype=np.float32)[:,None]; X_=np.linspace(0,1,W,dtype=np.float32)[None]
# Lampu bilik TETAP: terang lebar di tengah, gelap beransur ke atas dan tepi
_cx,_cy=C.get('cahaya',[.54,.60]); _r=np.sqrt(((X_-_cx)/.80)**2+((Y-_cy)/.47)**2); _k=np.clip((_r-.30)/.85,0,1); LIT=(1-_k*_k*(3-2*_k))[...,None].astype(np.float32)
def face(fr,t):
    hl=0;red=0
    for q,b,e,*_ in TT: hl=max(hl,sm((t-q[1]+.2)/.3)*(1-sm((t-e+.05)/.15)))
    for a,b in MR: red=max(red,sm((t-a)/.3)*(1-sm((t-b)/.2)))
    tint=np.array([1.0,.82,.63],np.float32)*(1-red)+np.array([1.15,.45,.42],np.float32)*red
    g=(.27-.09*hl)*tint*(1-LIT)+LIT*np.array([.90,.865,.82],np.float32)
    o=np.clip(fr.astype(np.float32)/255*g,0,1); o=o*.8+.2*o*o*(3-2*o)
    titles(o,t); return o
def zlev(t):
    z=1.
    for a,b,k,p0 in ZM:
        if a-.04<=t<b:
            u=min(1,(t-a+.04)/.20)
            e=1+1.9*(u-1)**3+.9*(u-1)**2                       # hentak laju, terlajak sikit, kemudian tenang
            z=p0+(k-p0)*e+.025*max(0,t-a-.16)/max(.5,b-a)      # merangkak perlahan masa pause
    return z
def zoom(o,t):
    z=zlev(t)
    if z<=1.0005: return o
    M=np.float32([[z,0,FX*(1-z)],[0,z,FY*(1-z)]]); return cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def run(fs,emit):
    base=cv2.VideoCapture('base.mov'); br={n:cv2.VideoCapture(f'broll/{n}.mp4') for n,_,_ in B}; pb=-9;pr={}
    for f in fs:
        t=f/FPS+1e-4; b=next(((n,a) for n,a,e in B if a<=f<e),None)
        if b:
            n,a=b
            if pr.get(n)!=f-1: br[n].set(1,f-a)
            pr[n]=f; ok,i=br[n].read(); assert ok,f'B-roll {n} kurang frame (render semula)'; o=cv2.resize(i,(W,H))[:,:,::-1].astype(np.float32)/255
        else:
            if pb!=f-1: base.set(1,f)
            pb=f; ok,i=base.read(); assert ok,f'base.mov tiada frame {f} (penutup perlu B-roll)'; o=face(zoom(i[:,:,::-1].copy(),t),t).astype(np.float32)
        subtitle(o,t); leak(o,t); emit((np.clip(o,0,1)*255+.5).astype(np.uint8))
def still(ts,out='still.jpg'):
    r=[]; run([min(N-1,int(x*FPS)) for x in ts],lambda o:r.append(cv2.resize(o,(270,480),interpolation=cv2.INTER_AREA)))
    while len(r)%8: r.append(r[0]*0)
    Image.fromarray(np.vstack([np.hstack(r[i:i+8]) for i in range(0,len(r),8)])).save(out,quality=92)
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-threads','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
    run(range(a,min(b,N)),lambda o:p.stdin.write(o.tobytes())); p.stdin.close(); sys.exit(p.wait())
