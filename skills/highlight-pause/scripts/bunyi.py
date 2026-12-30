"""Muzik (tegang -> ceria pada `jatuh`) + SFX, semua dijana kod: bebas hak cipta."""
import subprocess,wave,numpy as np
from masa import *
C=cfg(); T=tl(); MS=Masa(T); END=T['total']+C.get('penutup',0); n=int(END*SR); rng=np.random.default_rng(7); Z=C.get('muzik',{})
def t_(d): return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); g=np.ones_like(f)
    if lo: g*=1/(1+(lo/np.maximum(f,1))**4)
    if hi: g*=1/(1+(f/hi)**4)
    return np.fft.irfft(X*g,len(x))
def add(b,x,t,g=1,pan=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,b.shape[0]-i)]; b[i:i+len(x),0]+=x*g*(1-max(0,pan)); b[i:i+len(x),1]+=x*g*(1+min(0,pan))
hz=lambda m:440*2**((m-69)/12)
def rev(b,d=2.2,mix=.25):
    L=int(d*SR); o=b.copy()
    for c in (0,1):
        ir=filt(rng.normal(size=L)*np.exp(-np.arange(L)/SR*5/d),250,5000); ir/=np.sqrt((ir**2).sum()); N=len(b)+L; o[:,c]+=mix*np.fft.irfft(np.fft.rfft(b[:,c],N)*np.fft.rfft(ir,N),N)[:len(b)]
    return o
def pad(notes,d,br=900):
    t=t_(d); x=0
    for m in notes:
        for det in (-.06,.05): f=hz(m+det); x=x+sum(np.sin(2*np.pi*f*k*t+rng.uniform(0,6))/k**1.4 for k in range(1,7))
    e=np.minimum(1,t/.5)*np.minimum(1,(d-t)/.6); return filt(x,90,br)*e/len(notes)/2
def pluck(m,d=1.1,br=6):
    t=t_(d); f=hz(m); return (np.sin(2*np.pi*f*t+1.6*np.exp(-t*9)*np.sin(2*np.pi*2*f*t))+.25*np.sin(4*np.pi*f*t)*np.exp(-t*4))*np.exp(-t*br*.7)*np.minimum(1,t/.004)
def bass(m,d): t=t_(d); f=hz(m); x=np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.12*np.sin(6*np.pi*f*t); return np.tanh(x*1.3)*np.minimum(1,t/.008)*np.minimum(1,(d-t)/.05)*np.exp(-t*1.8)
def kick(): t=t_(.32); return np.sin(2*np.pi*(48*t+ (95/28)*(1-np.exp(-t*28))))*np.exp(-t*10)
def hat(d=.05): t=t_(d); return filt(rng.normal(size=len(t)),7000)*np.exp(-t*90)
def snap(): t=t_(.18); return filt(rng.normal(size=len(t)),1200,6000)*(np.exp(-t*32)+.5*np.exp(-np.abs(t-.012)*400))
M=np.zeros((n,2)); BP=60/Z.get('bpm',92); R=MS(Z.get('jatuh','akhir'))   # jatuh = saat mood bertukar ceria
A=[(45,[57,60,64]),(41,[57,60,65]),(38,[57,62,65]),(40,[56,59,64])]; Bc=[(41,[57,60,65,69]),(43,[55,59,62,67]),(45,[57,60,64,69]),(36,[55,60,64,67])]
bar=4*BP; k=0; t0=R-bar*np.ceil(R/bar)
while t0+k*bar<END:
    t=t0+k*bar; hope=t>=R-.01; r,ch=(Bc[round((t-R)/bar)%4] if hope else A[k%4])
    add(M,pad(ch,bar+.5,1500 if hope else 700),t,.20 if hope else .22,-.15); add(M,pad([c+12 for c in ch[:2]],bar+.5,1300),t,.07,.25)
    for b in range(4):
        tb=t+b*BP
        if hope:
            if b in(0,2): add(M,kick(),tb,.50)
            if b in(1,3): add(M,snap(),tb,.12,.1)
            if b==1: add(M,kick(),tb+BP*.5,.32)
        elif b==0 or (b==2 and tb>5.7): add(M,kick(),tb,.42)
        for e in range(2):
            q=tb+e*BP/2; add(M,bass(r if e==0 or not hope else r+12,BP/2*.9),q,.26 if hope else .24); add(M,hat(),q+BP/4*(e==1)*.5,.05 if hope else .035,.3 if e else -.3)
            c=ch[(b*2+e)%len(ch)]+12; add(M,pluck(c,1.2,4 if hope else 7),q,.12 if hope else (.065 if e==0 else .04),.35 if e else -.35)
    k+=1
M=rev(M,1.8,.22)
def lubang(x):                                              # kosongkan jalur sebutan dalam muzik supaya suara duduk di depan
    X=np.fft.rfft(x); f=np.maximum(np.fft.rfftfreq(len(x),1/SR),1); return np.fft.irfft(X*10**(-7*np.exp(-(np.log2(f/1500)/1.6)**2)/20),len(x))
M=np.stack([lubang(M[:,c]) for c in (0,1)],1)
# muzik RATA: dram dan pad ditekan perlahan supaya aras tak berombak; pause cuma lembut (maks -2.5 dB, landai 0.4 s)
def licin(x,d): k=max(3,int(d*200)); h=np.hanning(k+2)[1:-1]; h/=h.sum(); y=np.convolve(np.pad(x[::240],(k,k),'edge'),h,'same')[k:-k]; return np.interp(np.arange(len(x)),np.arange(len(y))*240,y)
tt=np.arange(n)/SR; e=np.sqrt(licin((M**2).mean(1),.5)+1e-9); r0=np.median(e); M*=((r0/np.maximum(e,r0*.2))**.75)[:,None]
au=np.zeros(n)
for q in T['segs']:
    if q['mute'] and q['music']<1: au[int(q['s']*SR):int(q['e']*SR)]=min(2.5,3*(1-q['music']))
au=10**(-licin(au,.7)/20)*np.clip(tt/.4,0,1)*np.clip((END-tt)/1.5,0,1); M*=au[:,None]
# ---- SFX
S=np.zeros((n,2))
def whoosh(d=.55,lo=300,hi=5000,pk=.5):
    t=t_(d); x=rng.normal(size=len(t)); a=filt(x,lo,hi*.35); b=filt(x,hi*.35,hi); u=t/d; e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6); y=(a*(1-u)+b*u*1.3)*e; return y/np.abs(y).max()
def boom(d=1.7,f=44): t=t_(d); x=np.sin(2*np.pi*(f*t+(70/22)*(1-np.exp(-t*22))))*np.exp(-t*2.9)+.35*filt(rng.normal(size=len(t)),60,900)*np.exp(-t*16); return np.tanh(x*1.5)/1.1
def riser(d): t=t_(d); u=t/d; x=filt(rng.normal(size=len(t)),500,7000)*u**2.4*.35; ph=2*np.pi*np.cumsum(180*2**(u*2.2))/SR; y=x/np.abs(x).max()+.35*np.sin(ph)*u**2; return y*np.minimum(1,(d-t)/.02)/1.3
def beat1(): t=t_(.24); return np.sin(2*np.pi*(52*t+1.1*(1-np.exp(-t*40))))*np.exp(-t*17)
def pop(f=520): t=t_(.09); return np.sin(2*np.pi*(f*t+f*1.6*t*t*4))*np.exp(-t*48)
def down(d=.8): t=t_(d); f=620*np.exp(-t*2.9)+55; x=np.sin(2*np.pi*np.cumsum(f)/SR); return (x+.3*np.sign(x)*.4)*np.minimum(1,t/.02)*np.clip((d-t)/.25,0,1)
def shim(d=1.9):
    x=np.zeros(int(d*SR))
    for i,m in enumerate([84,88,91,96,100,103,108]): y=pluck(m,1.2,5); a=int(i*.05*SR); x[a:a+len(y)]+=y[:len(x)-a]*.5
    return x
def swipe(): t=t_(.24); x=filt(rng.normal(size=len(t)),1800,9000)*np.sin(np.pi*t/.24)**1.5; return x/np.abs(x).max()
def glug(): 
    x=np.zeros(int(1.45*SR))
    for i in range(9): t=t_(.10); f=230+18*i+rng.uniform(-25,25); y=np.sin(2*np.pi*(f*t+f*3.2*t*t))*np.exp(-t*34); a=int((i*.15+rng.uniform(0,.03))*SR); x[a:a+len(y)]+=y
    return filt(x,150,2500)
def heart(until,t):
    for j in range(40):
        for o,g in ((0,1.),(.13,.68)):
            if t+j*.42+o<until: yield t+j*.42+o,g
tj=C.get('tajuk',[]); tl2=[MS(t['l2'][1]) for t in tj]
if C.get('sfx_auto',True):
    for c in C.get('kilat',[]): add(S,whoosh(.8,250,3500,.5),MS(c)-.40,.20)
    for t,l2 in zip(tj,tl2):
        add(S,whoosh(.45,400,4000,.55),MS(t['l1'][1])-.25,.07); add(S,boom(),l2,t.get('hentak',.52)*.6)
        if t.get('potong'): add(S,swipe(),MS(t['potong']),.34); add(S,boom(1.9,38),MS(t['potong'])+.07,.55)
    for z in C.get('zoom',[]):
        c=MS(z[0])
        if min([abs(c-x) for x in tl2] or [9])>.15: add(S,whoosh(.45,300,3000,.55),c-.25,.05)
FN=dict(whoosh=whoosh,boom=boom,riser=riser,pop=pop,down=down,shim=shim,swipe=swipe,glug=glug)
for q in C.get('sfx',[]):                                  # [nama, masa, kuat, argumen...]
    k,t,g,*a=q; t=MS(t)
    if k=='heart':
        for x,h in heart(MS(a[0]),t): add(S,beat1(),x,g*h)
    else: add(S,FN[k](*a),t,g)
S=rev(S,1.3,.22); S=np.stack([filt(S[:,c],35,7500) for c in (0,1)],1)
e=np.sqrt(licin((S**2).mean(1),.12)+1e-12); top=10**(Z.get('sfx_had',-23)/20)/.62; S*=np.minimum(1,(top/np.maximum(e,1e-9))**.8)[:,None]   # siling SFX: tiada yang melonjak
b=subprocess.run(['ffmpeg','-v','error','-i','base.mov','-vn','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout; V=np.frombuffer(b,np.float32).reshape(-1,2).astype(float); V=np.vstack([V,np.zeros((max(0,n-len(V)),2))])[:n]
env=np.sqrt(licin((V**2).mean(1),.05)+1e-12); on=(env>.02)[::240]; q=np.flatnonzero(on)
for a_,b_ in zip(q[:-1],q[1:]):                             # ducking SEKALI sepanjang orang bercakap (jeda < 2.5 s tak naikkan muzik)
    if b_-a_<500: on[a_:b_]=True
duck=10**(-Z.get('duck',5)*licin(np.repeat(on.astype(float),240)[:n] if len(on)*240>=n else np.resize(np.repeat(on.astype(float),240),n),.9)/20)
rms=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
M*=10**((Z.get('aras',-29)-rms(M))/20); M*=duck[:,None]; S*=(.62*duck**(Z.get('sfx_duck',8)/Z.get('duck',5)))[:,None]   # SFX pun di bawah suara
print('suara',round(rms(V[env>.02]),1),'muzik bawah suara',round(rms(M[env>.02]),1),'sfx',round(rms(S),1))
def save(x,f):
    o=wave.open(f,'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes()); o.close()
if Z.get('mati'): M*=0
mix=V+M+S; [save(x,f) for x,f in ((V,'s_suara.wav'),(M,'s_muzik.wav'),(S,'s_sfx.wav'))]; pk=np.abs(mix).max(); print('puncak',pk); save(mix/max(1,pk/.98),'mix.wav')
